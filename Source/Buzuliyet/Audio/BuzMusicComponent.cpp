#include "Audio/BuzMusicComponent.h"

#include "Audio/BuzAudioLibrary.h"
#include "Components/AudioComponent.h"
#include "Core/BuzStoryFlags.h"
#include "Core/BuzuliyetGameState.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Narration/BuzNarrationComponent.h"

UBuzMusicComponent::UBuzMusicComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UBuzMusicComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (Current)
	{
		Current->Stop();
		Current = nullptr;
	}
	Super::EndPlay(EndPlayReason);
}

void UBuzMusicComponent::PlayMusic(FName CueName, float FadeInSeconds)
{
	StopMusic(1.5f);
	Current = UBuzAudioLibrary::StartLoop(this, CueName);
	CurrentCue = Current ? CueName : NAME_None;
	FadeInLeft = FMath::Max(FadeInSeconds, 0.05f);
}

void UBuzMusicComponent::StopMusic(float FadeOutSeconds)
{
	if (Current)
	{
		// the component is persistent (StartLoop): fade it to nothing, then let it go
		Current->FadeOut(FMath::Max(FadeOutSeconds, 0.05f), 0.f);
		Current->bAutoDestroy = true;
		Current = nullptr;
	}
	CurrentCue = NAME_None;
	LastLevel = 0.f;
}

void UBuzMusicComponent::HandleStoryFlag(FName Flag)
{
	if (Flag == BuzStory::MessageHeard())
	{
		PlayMusic(TEXT("music_empty_house"), 4.f);
	}
	else if (Flag == BuzStory::Midpoint() && CurrentCue == TEXT("music_empty_house"))
	{
		StopMusic(MidpointFadeSeconds);
	}
	else if (Flag == BuzStory::ExitOpen())
	{
		PlayMusic(TEXT("music_final"), 3.f);
	}
}

void UBuzMusicComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	// the game state may appear after BeginPlay
	if (!bBound)
	{
		if (ABuzuliyetGameState* State = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr)
		{
			bBound = true;
			State->OnStoryFlagSet.AddUniqueDynamic(this, &UBuzMusicComponent::HandleStoryFlag);
		}
	}

	if (!Current || CurrentCue.IsNone())
	{
		return;
	}
	if (!Current->IsPlaying())
	{
		// the piece has ended by itself
		Current = nullptr;
		CurrentCue = NAME_None;
		LastLevel = 0.f;
		return;
	}
	const AActor* Owner = GetOwner();
	const UBuzNarrationComponent* Narration = Owner ? Owner->FindComponentByClass<UBuzNarrationComponent>() : nullptr;
	const bool bDuckNow = Narration && Narration->IsSpeaking();
	SinceApply += DeltaTime;
	// a new level is set only when something changed (each call restarts the fade): the start with its whole fade-in, a voice beginning or
	// ending, and now and then to follow the player's volume slider once the fade has run its course
	if (FadeInLeft > 0.f || bDuckNow != bDucked || SinceApply > FMath::Max(3.f, PendingFade))
	{
		const float Fade = FadeInLeft > 0.f ? FadeInLeft : 0.6f;
		FadeInLeft = 0.f;
		bDucked = bDuckNow;
		SinceApply = 0.f;
		PendingFade = Fade;
		LastLevel = UBuzAudioLibrary::RefreshLoop(this, Current, CurrentCue, bDucked ? DuckScale : 1.f, Fade);
	}
}

FString UBuzMusicComponent::GetDebugState() const
{
	return FString::Printf(TEXT("%s %.2f%s"), *CurrentCue.ToString(), LastLevel, bDucked ? TEXT(" ducked") : TEXT(""));
}
