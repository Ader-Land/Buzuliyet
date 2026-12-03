#include "Narration/BuzNarrationComponent.h"

#include "Audio/BuzAudioLibrary.h"

#include "Buzuliyet.h"
#include "Components/AudioComponent.h"
#include "Core/BuzStoryFlags.h"
#include "Core/BuzuliyetGameState.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"
#include "Engine/DataTable.h"
#include "Camera/PlayerCameraManager.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "UI/BuzText.h"

UBuzNarrationComponent::UBuzNarrationComponent()
{
	PrimaryComponentTick.bCanEverTick = true;

	// GDD "Ilk 10 dakika": radio wakes Araz, the first thought is "where is everyone?", then the rest of broadcast 1.
	WakeSequence = { TEXT("Radio_B1_1"), TEXT("Wake_WhereIsEveryone"), TEXT("Radio_B1_2"), TEXT("Radio_B1_3") };
	ColdLine = TEXT("Cold_Feeling");
	StormWarningLine = TEXT("Radio_B4_1");
	ExitLine = TEXT("Radio_B6_1");
}

bool UBuzNarrationComponent::IsCarryingRadio() const
{
	const AActor* Owner = GetOwner();
	const UBuzInventoryComponent* Inventory = Owner ? Owner->FindComponentByClass<UBuzInventoryComponent>() : nullptr;
	return Inventory && RadioItem && Inventory->CountOf(RadioItem) > 0;
}

void UBuzNarrationComponent::ToggleRadio()
{
	if (!IsCarryingRadio())
	{
		return;
	}
	if (!bRadioOn)
	{
		bRadioOn = true;
		UBuzAudioLibrary::PlayCue2D(this, TEXT("radio_on"));
		return;
	}
	bRadioOn = false;
	UBuzAudioLibrary::PlayCue2D(this, TEXT("radio_off"));

	// switching off cuts the broadcast: the rest of its lines are dropped, the one on air ends now
	if (VoiceLines)
	{
		Queue.RemoveAll([this](const FQueued& Item)
		{
			const FBuzVoiceLineRow* Row = VoiceLines->FindRow<FBuzVoiceLineRow>(Item.Id, TEXT("Narration"));
			return Row && Row->Kind == EBuzVoiceKind::Radio;
		});
	}
	if (bSpeaking && CurrentKind == EBuzVoiceKind::Radio)
	{
		if (VoiceAudio)
		{
			VoiceAudio->Stop();
			VoiceAudio = nullptr;
		}
		LineRemaining = 0.f;
		PendingGap = 0.f;
	}
}

void UBuzNarrationComponent::HandleStoryFlag(FName Flag)
{
	if (Flag == BuzStory::ExitOpen())
	{
		bRadioOn = true;
		QueueLine(ExitLine, true);
	}
}

void UBuzNarrationComponent::BeginPlay()
{
	Super::BeginPlay();

	// Assets are looked up by path so the component also works before they exist (no startup error).
	if (!VoiceLines)
	{
		VoiceLines = LoadObject<UDataTable>(nullptr, TEXT("/Game/Buzuliyet/Narration/DT_VoiceLines.DT_VoiceLines"), nullptr, LOAD_NoWarn);
	}
	if (!RadioStaticSound)
	{
		RadioStaticSound = LoadObject<USoundBase>(nullptr, TEXT("/Game/Buzuliyet/Audio/SW_RadioStatic.SW_RadioStatic"), nullptr, LOAD_NoWarn);
	}
	if (!RadioItem)
	{
		RadioItem = LoadObject<UBuzItemDefinition>(nullptr, TEXT("/Game/Buzuliyet/Survival/Items/DA_Item_Radio.DA_Item_Radio"), nullptr, LOAD_NoWarn);
	}
	if (!VoiceLines)
	{
		UE_LOG(LogBuzuliyet, Warning, TEXT("Narration: DT_VoiceLines not found, no lines will play."));
	}

	// Waking up: the world fades in from black like opening eyes (only on a fresh start, before the wake-up has played).
	if (WakeFadeSeconds > 0.f && WakeSequence.Num() > 0 && !Played.Contains(WakeSequence[0]))
	{
		if (APlayerCameraManager* Camera = UGameplayStatics::GetPlayerCameraManager(this, 0))
		{
			Camera->StartCameraFade(1.f, 0.f, WakeFadeSeconds, FLinearColor::Black, false, true);
		}
	}
}

void UBuzNarrationComponent::SetWakeHeld(bool bHeld)
{
	if (bHeld == bWakeHeld)
	{
		return;
	}
	bWakeHeld = bHeld;
	if (!bHeld && !bWakeQueued)
	{
		WakeTimer = 0.f;
		AwakeSeconds = 0.f;
		if (WakeFadeSeconds > 0.f)
		{
			if (APlayerCameraManager* Camera = UGameplayStatics::GetPlayerCameraManager(this, 0))
			{
				Camera->StartCameraFade(1.f, 0.f, WakeFadeSeconds, FLinearColor::Black, false, true);
			}
		}
	}
}

void UBuzNarrationComponent::SetPlayedLines(const TArray<FName>& Lines)
{
	Played.Empty();
	Played.Append(Lines);
	ClearAll();
}

void UBuzNarrationComponent::QueueLine(FName LineId, bool bOnce)
{
	if (LineId.IsNone() || (bOnce && Played.Contains(LineId)))
	{
		return;
	}
	Queue.Add({ LineId, bOnce });
}

void UBuzNarrationComponent::QueueLines(const TArray<FName>& LineIds, bool bOnce)
{
	for (const FName& Id : LineIds)
	{
		QueueLine(Id, bOnce);
	}
}

void UBuzNarrationComponent::ClearAll()
{
	Queue.Empty();
	bSpeaking = false;
	LineRemaining = 0.f;
	GapRemaining = 0.f;
	CurrentText = FText::GetEmpty();
	if (StaticLoop)
	{
		StaticLoop->Stop();
		StaticLoop = nullptr;
	}
	if (VoiceAudio)
	{
		VoiceAudio->Stop();
		VoiceAudio = nullptr;
	}
}

FText UBuzNarrationComponent::GetSubtitle() const
{
	return bSpeaking ? CurrentText : FText::GetEmpty();
}

float UBuzNarrationComponent::StaticVolumeNow(EBuzVoiceKind Kind) const
{
	// a recording hisses quieter than the radio; the storm makes the crackle grow
	const float Base = RadioStaticVolume * (Kind == EBuzVoiceKind::Recording ? 0.4f : 1.f);
	const float Storm = UBuzAudioLibrary::GetStormIntensity(this);
	return Base * UBuzAudioLibrary::GetCategoryVolume(EBuzAudioCategory::Radio) * FMath::Lerp(1.f, UBuzAudioSettings::Get()->StormStaticMultiplier, Storm);
}

float UBuzNarrationComponent::VoiceVolumeNow(EBuzVoiceKind Kind) const
{
	if (Kind == EBuzVoiceKind::Radio)
	{
		// the storm swallows the radio voice (GDD: about 60% quieter at full storm)
		return UBuzAudioLibrary::GetCategoryVolume(EBuzAudioCategory::Radio) * FMath::Lerp(1.f, UBuzAudioSettings::Get()->StormRadioMultiplier, UBuzAudioLibrary::GetStormIntensity(this));
	}
	return UBuzAudioLibrary::GetCategoryVolume(EBuzAudioCategory::Voice);
}

void UBuzNarrationComponent::StartNext()
{
	while (Queue.Num() > 0)
	{
		const FQueued Next = Queue[0];
		Queue.RemoveAt(0);
		if (Next.bOnce && Played.Contains(Next.Id))
		{
			continue;
		}

		const FBuzVoiceLineRow* Row = VoiceLines ? VoiceLines->FindRow<FBuzVoiceLineRow>(Next.Id, TEXT("Narration")) : nullptr;
		if (!Row)
		{
			UE_LOG(LogBuzuliyet, Warning, TEXT("Narration: no voice line row '%s'."), *Next.Id.ToString());
			continue;
		}

		FText Text = BuzText::Get(*Row->TextKey.ToString());
		CurrentKind = Row->Kind;
		CurrentSpeaker = Row->Speaker;
		if (Row->Kind == EBuzVoiceKind::Radio)
		{
			Text = BuzText::Format(TEXT("Subtitle_Radio"), Text);
			// a broadcast switches the radio on by itself, whatever the player did before
			bRadioOn = true;
		}
		float Seconds = Row->Seconds;
		if (Row->Kind == EBuzVoiceKind::Radio || Row->Kind == EBuzVoiceKind::Recording)
		{
			// a recording gets the same hiss, quieter (until the real room tone arrives with the recordings)
			if (RadioStaticSound && !StaticLoop)
			{
				StaticLoop = UGameplayStatics::SpawnSound2D(this, RadioStaticSound, StaticVolumeNow(Row->Kind), 1.f, 0.f, nullptr, false, false);
			}
		}
		if (USoundBase* Voice = Row->Sound.LoadSynchronous())
		{
			VoiceAudio = UGameplayStatics::SpawnSound2D(this, Voice, VoiceVolumeNow(Row->Kind));
			if (VoiceAudio && Row->Kind == EBuzVoiceKind::Radio)
			{
				// the thin telephone tone of the hand radio
				VoiceAudio->SetLowPassFilterEnabled(true);
				VoiceAudio->SetLowPassFilterFrequency(UBuzAudioSettings::Get()->RadioLowPassHz);
			}
			// a real clip decides how long the line stays up (the table's seconds are only the placeholder timing)
			const float ClipSeconds = Voice->GetDuration();
			if (ClipSeconds > 0.1f && ClipSeconds < 600.f)
			{
				Seconds = ClipSeconds + 0.15f;
			}
		}

		CurrentLine = Next.Id;
		CurrentText = Text;
		LineRemaining = Seconds;
		PendingGap = Row->GapAfter;
		bSpeaking = true;
		Played.Add(Next.Id);
		OnLineStarted.Broadcast(Next.Id);
		return;
	}
}

void UBuzNarrationComponent::FinishCurrent()
{
	const FName Finished = CurrentLine;
	bSpeaking = false;
	CurrentText = FText::GetEmpty();
	GapRemaining = PendingGap;

	// Keep the static running only when another radio line follows right away.
	bool bRadioNext = false;
	if (Queue.Num() > 0 && VoiceLines)
	{
		if (const FBuzVoiceLineRow* NextRow = VoiceLines->FindRow<FBuzVoiceLineRow>(Queue[0].Id, TEXT("Narration")))
		{
			bRadioNext = NextRow->Kind == EBuzVoiceKind::Radio || NextRow->Kind == EBuzVoiceKind::Recording;
		}
	}
	if (StaticLoop && !bRadioNext)
	{
		StaticLoop->FadeOut(0.5f, 0.f);
		StaticLoop = nullptr;
	}
	OnLineFinished.Broadcast(Finished);
}

void UBuzNarrationComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	// broadcasts 4 and 6 hang on the world state; the game state may appear after BeginPlay, so the hooks are made here
	if (ABuzuliyetGameState* State = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr)
	{
		if (!bStoryBound)
		{
			bStoryBound = true;
			State->OnStoryFlagSet.AddUniqueDynamic(this, &UBuzNarrationComponent::HandleStoryFlag);
			if (State->HasStoryFlag(BuzStory::ExitOpen()))
			{
				HandleStoryFlag(BuzStory::ExitOpen());
			}
		}
		// the first storm warning (about 30 s ahead) brings the evacuation call
		if (!bStormLineQueued && !StormWarningLine.IsNone() && State->StormWarning01 > 0.02f)
		{
			bStormLineQueued = true;
			bRadioOn = true;
			QueueLine(StormWarningLine, true);
		}
	}

	if (bWakeHeld)
	{
		// (the opening cinematic is on; nothing of the wake-up starts before it ends)
	}
	else if (!bWakeQueued)
	{
		WakeTimer += DeltaTime;
		if (WakeTimer >= WakeDelaySeconds)
		{
			bWakeQueued = true;
			QueueLines(WakeSequence, true);
		}
	}
	else if (!bColdQueued && !ColdLine.IsNone())
	{
		AwakeSeconds += DeltaTime;
		if (AwakeSeconds >= ColdLineAfterSeconds)
		{
			bColdQueued = true;
			QueueLine(ColdLine, true);
		}
	}

	// the mix follows the weather while a line plays
	if (bSpeaking)
	{
		if (StaticLoop)
		{
			StaticLoop->SetVolumeMultiplier(StaticVolumeNow(CurrentKind));
		}
		if (VoiceAudio)
		{
			VoiceAudio->SetVolumeMultiplier(VoiceVolumeNow(CurrentKind));
		}
	}

	if (bSpeaking)
	{
		LineRemaining -= DeltaTime;
		if (LineRemaining <= 0.f)
		{
			FinishCurrent();
		}
	}
	else if (GapRemaining > 0.f)
	{
		GapRemaining -= DeltaTime;
	}
	else if (Queue.Num() > 0)
	{
		StartNext();
	}
}
