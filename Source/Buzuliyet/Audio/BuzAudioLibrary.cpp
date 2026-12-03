#include "Audio/BuzAudioLibrary.h"

#include "Buzuliyet.h"
#include "Components/AudioComponent.h"
#include "Core/BuzGameUserSettings.h"
#include "Core/BuzuliyetGameState.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"
#include "Survival/BuzVitalsComponent.h"

namespace
{
	// the faders of persistent loops start here, never at 0 (see StartLoop)
	constexpr float LoopStartLevel = 0.0001f;
}


const UBuzAudioSettings* UBuzAudioSettings::Get()
{
	static TWeakObjectPtr<const UBuzAudioSettings> Cached;
	if (!Cached.IsValid())
	{
		const UBuzAudioSettings* Loaded = LoadObject<UBuzAudioSettings>(nullptr, TEXT("/Game/Buzuliyet/Audio/DA_AudioSettings.DA_AudioSettings"), nullptr, LOAD_NoWarn);
		Cached = Loaded ? Loaded : GetDefault<UBuzAudioSettings>();
	}
	return Cached.Get();
}

float UBuzAudioLibrary::GetCategoryVolume(EBuzAudioCategory Category)
{
	const UBuzAudioSettings* Settings = UBuzAudioSettings::Get();
	const UBuzGameUserSettings* User = UBuzGameUserSettings::Get();
	float Base = 1.f;
	float Slider = 1.f;
	switch (Category)
	{
	case EBuzAudioCategory::Ambience: Base = Settings->AmbienceLevel; Slider = User ? User->EffectsVolume : 1.f; break;
	case EBuzAudioCategory::Effects: Base = Settings->EffectsLevel; Slider = User ? User->EffectsVolume : 1.f; break;
	case EBuzAudioCategory::Voice: Base = Settings->VoiceLevel; Slider = User ? User->VoiceVolume : 1.f; break;
	case EBuzAudioCategory::Radio: Base = Settings->RadioLevel; Slider = User ? User->VoiceVolume : 1.f; break;
	case EBuzAudioCategory::Music: Base = Settings->MusicLevel; Slider = User ? User->MusicVolume : 1.f; break;
	}
	return FMath::Max(Base * Slider, 0.f);
}

float UBuzAudioLibrary::GetStormIntensity(const UObject* WorldContext)
{
	const UWorld* World = WorldContext ? WorldContext->GetWorld() : nullptr;
	const ABuzuliyetGameState* State = World ? World->GetGameState<ABuzuliyetGameState>() : nullptr;
	return State ? FMath::Clamp(State->StormIntensity, 0.f, 1.f) : 0.f;
}

bool UBuzAudioLibrary::IsListenerIndoors(const UObject* WorldContext)
{
	const APawn* Pawn = UGameplayStatics::GetPlayerPawn(WorldContext, 0);
	const UBuzVitalsComponent* Vitals = Pawn ? Pawn->FindComponentByClass<UBuzVitalsComponent>() : nullptr;
	return Vitals && Vitals->IsIndoors();
}

const FBuzSoundCue* UBuzAudioLibrary::FindCue(FName CueName)
{
	return UBuzAudioSettings::Get()->Cues.Find(CueName);
}

USoundBase* UBuzAudioLibrary::PickSound(const FBuzSoundCue& Cue)
{
	if (Cue.Variations.Num() > 0)
	{
		return Cue.Variations[FMath::RandRange(0, Cue.Variations.Num() - 1)];
	}
	return Cue.Sound;
}

float UBuzAudioLibrary::ComputeVolume(const UObject* WorldContext, const FBuzSoundCue& Cue, float VolumeScale)
{
	float Volume = Cue.Volume * VolumeScale * GetCategoryVolume(Cue.Category);
	if (Cue.bMuffledByStorm)
	{
		Volume *= FMath::Lerp(1.f, UBuzAudioSettings::Get()->StormMuffleMultiplier, GetStormIntensity(WorldContext));
	}
	return Volume;
}

UAudioComponent* UBuzAudioLibrary::PlayCue(const UObject* WorldContext, FName CueName, FVector Location, float VolumeScale)
{
	const FBuzSoundCue* Cue = FindCue(CueName);
	USoundBase* Sound = Cue ? PickSound(*Cue) : nullptr;
	if (!Cue || !Sound)
	{
		return nullptr;
	}
	const float Pitch = FMath::FRandRange(Cue->PitchMin, FMath::Max(Cue->PitchMax, Cue->PitchMin));
	const float Volume = ComputeVolume(WorldContext, *Cue, VolumeScale);
	// "Log LogBuzuliyet Verbose" turns the cue trace on for tests
	UE_LOG(LogBuzuliyet, Verbose, TEXT("PlayCue %s (%s) volume %.2f"), *CueName.ToString(), *Sound->GetName(), Volume);
	UAudioComponent* Played = nullptr;
	if (Cue->bSpatial)
	{
		Played = UGameplayStatics::SpawnSoundAtLocation(WorldContext, Sound, Location, FRotator::ZeroRotator, Volume, Pitch, 0.f, UBuzAudioSettings::Get()->DefaultAttenuation);
	}
	else
	{
		Played = UGameplayStatics::SpawnSound2D(WorldContext, Sound, Volume, Pitch);
	}
	if (Played && Cue->bMuffledIndoors && IsListenerIndoors(WorldContext))
	{
		Played->SetLowPassFilterEnabled(true);
		Played->SetLowPassFilterFrequency(UBuzAudioSettings::Get()->IndoorLowPassHz);
	}
	return Played;
}

UAudioComponent* UBuzAudioLibrary::PlayCue2D(const UObject* WorldContext, FName CueName, float VolumeScale)
{
	const FBuzSoundCue* Cue = FindCue(CueName);
	USoundBase* Sound = Cue ? PickSound(*Cue) : nullptr;
	if (!Cue || !Sound)
	{
		return nullptr;
	}
	const float Pitch = FMath::FRandRange(Cue->PitchMin, FMath::Max(Cue->PitchMax, Cue->PitchMin));
	const float Volume = ComputeVolume(WorldContext, *Cue, VolumeScale);
	UE_LOG(LogBuzuliyet, Verbose, TEXT("PlayCue2D %s (%s) volume %.2f"), *CueName.ToString(), *Sound->GetName(), Volume);
	return UGameplayStatics::SpawnSound2D(WorldContext, Sound, Volume, Pitch);
}

UAudioComponent* UBuzAudioLibrary::StartLoop(const UObject* WorldContext, FName CueName)
{
	const FBuzSoundCue* Cue = FindCue(CueName);
	USoundBase* Sound = Cue ? PickSound(*Cue) : nullptr;
	if (!Cue || !Sound)
	{
		return nullptr;
	}
	// persistent: kept alive when it is silent so the level can follow the weather without restarting the loop.
	// The volume multiplier must be 1: RefreshLoop only moves the fader (AdjustVolume), and the two multiply, so a loop spawned at
	// multiplier 0 stayed silent forever (every ambience loop and the music were inaudible). The fader starts almost closed instead:
	// exactly 0 counts as a user fade-out to the engine, which ends the sound's active time and no later AdjustVolume brings it back.
	UAudioComponent* Loop = UGameplayStatics::SpawnSound2D(WorldContext, Sound, 1.f, 1.f, 0.f, nullptr, true, false);
	if (Loop)
	{
		Loop->AdjustVolume(0.f, LoopStartLevel);
	}
	return Loop;
}

UAudioComponent* UBuzAudioLibrary::StartLoopAttached(const UObject* WorldContext, FName CueName, USceneComponent* Parent)
{
	const FBuzSoundCue* Cue = FindCue(CueName);
	USoundBase* Sound = Cue ? PickSound(*Cue) : nullptr;
	if (!Cue || !Sound || !Parent)
	{
		return nullptr;
	}
	// (multiplier 1, fader closed: see StartLoop)
	UAudioComponent* Loop = UGameplayStatics::SpawnSoundAttached(Sound, Parent, NAME_None, FVector::ZeroVector, EAttachLocation::KeepRelativeOffset, false,
		1.f, 1.f, 0.f, UBuzAudioSettings::Get()->DefaultAttenuation, nullptr, false);
	if (Loop)
	{
		Loop->AdjustVolume(0.f, LoopStartLevel);
	}
	return Loop;
}

float UBuzAudioLibrary::RefreshLoop(const UObject* WorldContext, UAudioComponent* Loop, FName CueName, float Scale, float FadeSeconds)
{
	const FBuzSoundCue* Cue = FindCue(CueName);
	if (!Loop || !Cue)
	{
		return 0.f;
	}
	const float Volume = FMath::Max(ComputeVolume(WorldContext, *Cue, Scale), 0.f);
	// a loop is muted, never faded to exactly 0: that is an engine fade-out which ends the sound for good (indoors the snow, out of a storm
	// the storm wind... went silent forever the first time their level reached 0)
	Loop->AdjustVolume(FadeSeconds, FMath::Max(Volume, LoopStartLevel));
	if (Cue->bMuffledIndoors)
	{
		const bool bIndoors = IsListenerIndoors(WorldContext);
		Loop->SetLowPassFilterEnabled(bIndoors);
		if (bIndoors)
		{
			Loop->SetLowPassFilterFrequency(UBuzAudioSettings::Get()->IndoorLowPassHz);
		}
	}
	return Volume;
}
