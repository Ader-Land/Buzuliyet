#include "Cinematics/BuzCinematicDirector.h"

#include "Audio/BuzAmbienceComponent.h"
#include "Audio/BuzAudioLibrary.h"
#include "Audio/BuzMusicComponent.h"
#include "Buzuliyet.h"
#include "Camera/PlayerCameraManager.h"
#include "Cinematics/BuzCinematicDefinition.h"
#include "Core/BuzGameInstance.h"
#include "Core/BuzuliyetCharacter.h"
#include "Core/BuzuliyetGameState.h"
#include "Core/BuzuliyetPlayerController.h"
#include "EngineUtils.h"
#include "Interaction/BuzInteractionComponent.h"
#include "Kismet/GameplayStatics.h"
#include "LevelSequence.h"
#include "LevelSequenceActor.h"
#include "LevelSequencePlayer.h"
#include "Narration/BuzNarrationComponent.h"
#include "Save/BuzSaveSubsystem.h"
#include "Survival/BuzVitalsComponent.h"
#include "UI/BuzCreditsWidget.h"
#include "UI/BuzFactsWidget.h"
#include "UI/BuzUIStyle.h"
#include "Weather/BuzWeatherActor.h"

ABuzCinematicDirector::ABuzCinematicDirector()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;
}

ABuzCinematicDirector* ABuzCinematicDirector::Find(const UObject* WorldContext)
{
	UWorld* World = WorldContext ? WorldContext->GetWorld() : nullptr;
	if (!World)
	{
		return nullptr;
	}
	for (TActorIterator<ABuzCinematicDirector> It(World); It; ++It)
	{
		return *It;
	}
	return nullptr;
}

bool ABuzCinematicDirector::IsCinematicActive(const UObject* WorldContext)
{
	const ABuzCinematicDirector* Director = Find(WorldContext);
	return Director && Director->IsPlaying();
}

FName ABuzCinematicDirector::GetActiveId() const
{
	return Active ? Active->Id : NAME_None;
}

float ABuzCinematicDirector::GetActiveTime() const
{
	return (Active && Player) ? static_cast<float>(Player->GetCurrentTime().AsSeconds()) : 0.f;
}

bool ABuzCinematicDirector::PlayCinematic(FName Id)
{
	if (Active)
	{
		UE_LOG(LogBuzuliyet, Warning, TEXT("Cinematic '%s' refused: '%s' is playing."), *Id.ToString(), *Active->Id.ToString());
		return false;
	}
	const TObjectPtr<UBuzCinematicDefinition>* Found = Cinematics.FindByPredicate([Id](const TObjectPtr<UBuzCinematicDefinition>& Def) { return Def && Def->Id == Id; });
	UBuzCinematicDefinition* Def = Found ? Found->Get() : nullptr;
	ULevelSequence* Sequence = Def ? Def->Sequence.LoadSynchronous() : nullptr;
	if (!Sequence)
	{
		UE_LOG(LogBuzuliyet, Warning, TEXT("Cinematic '%s' not found or has no sequence."), *Id.ToString());
		return false;
	}

	FMovieSceneSequencePlaybackSettings Settings;
	Settings.bDisableMovementInput = true;
	Settings.bDisableLookAtInput = true;
	Settings.bHidePlayer = true;
	// (the HUD is a widget and hides itself; pausing the world pauses the sequence, so Esc never skips it)
	Settings.bPauseAtEnd = false;
	ALevelSequenceActor* OutActor = nullptr;
	Player = ULevelSequencePlayer::CreateLevelSequencePlayer(this, Sequence, Settings, OutActor);
	SequenceActor = OutActor;
	if (!Player)
	{
		return false;
	}

	Active = Def;
	CueOrder.Reset();
	for (int32 i = 0; i < Def->Cues.Num(); ++i)
	{
		CueOrder.Add(i);
	}
	CueOrder.StableSort([Def](int32 A, int32 B) { return Def->Cues[A].Time < Def->Cues[B].Time; });
	NextCue = 0;

	EnterCinematicState(true);
	Player->OnFinished.AddUniqueDynamic(this, &ABuzCinematicDirector::HandleSequenceFinished);
	Player->Play();
	SetActorTickEnabled(true);
	UE_LOG(LogBuzuliyet, Log, TEXT("Cinematic '%s' started (%.1f s)."), *Id.ToString(), Player->GetDuration().AsSeconds());
	OnCinematicStarted.Broadcast(Id);
	return true;
}

void ABuzCinematicDirector::EnterCinematicState(bool bEnter)
{
	UWorld* World = GetWorld();
	if (ABuzuliyetGameState* State = World ? World->GetGameState<ABuzuliyetGameState>() : nullptr)
	{
		State->SetWeatherPaused(bEnter);
	}
	if (!bEnter)
	{
		// a film may have keyed the sunny town or its own hour; play always returns to the frozen town and the real clock
		if (ABuzWeatherActor* Weather = ABuzWeatherActor::Find(this))
		{
			Weather->ResetPresentation();
		}
	}
	ABuzuliyetCharacter* Pawn = Cast<ABuzuliyetCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Pawn)
	{
		return;
	}
	if (UBuzVitalsComponent* Vitals = Pawn->GetVitals())
	{
		Vitals->bSimulationPaused = bEnter;
	}
	if (UBuzAmbienceComponent* Ambience = Pawn->GetAmbience())
	{
		Ambience->bSuppressed = bEnter;
	}
	if (UBuzInteractionComponent* Interaction = Pawn->GetInteraction())
	{
		Interaction->EndInteract();
	}
	if (UBuzNarrationComponent* Narration = Pawn->GetNarration())
	{
		if (bEnter)
		{
			// gameplay thoughts queued before the cut have no place in the film
			Narration->ClearAll();
		}
		if (Active && Active->bHoldsWakeUp)
		{
			Narration->SetWakeHeld(bEnter);
		}
	}
	if (ABuzuliyetPlayerController* PC = Cast<ABuzuliyetPlayerController>(Pawn->GetController()))
	{
		if (bEnter && PC->IsInventoryOpen())
		{
			PC->ToggleInventory();
		}
		PC->SetIgnoreMoveInput(bEnter);
		PC->SetIgnoreLookInput(bEnter);
		if (!bEnter)
		{
			// the camera cut track hands the view back on its own; this makes sure it lands on Araz's eyes
			PC->SetViewTarget(Pawn);
		}
	}
}

void ABuzCinematicDirector::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!Active || !Player)
	{
		SetActorTickEnabled(false);
		return;
	}
	const float Now = static_cast<float>(Player->GetCurrentTime().AsSeconds());
	while (NextCue < CueOrder.Num() && Active->Cues[CueOrder[NextCue]].Time <= Now)
	{
		FireCue(CueOrder[NextCue]);
		++NextCue;
	}
}

void ABuzCinematicDirector::FireCue(int32 Index)
{
	const FBuzCinematicCue& Cue = Active->Cues[Index];
	ABuzuliyetCharacter* Pawn = Cast<ABuzuliyetCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
	UE_LOG(LogBuzuliyet, Verbose, TEXT("Cinematic cue %.2f %d %s"), Cue.Time, static_cast<int32>(Cue.Type), *Cue.Name.ToString());
	switch (Cue.Type)
	{
	case EBuzCinematicCueType::Line:
		if (UBuzNarrationComponent* Narration = Pawn ? Pawn->GetNarration() : nullptr)
		{
			// a film line may be seen again (a replayed epilogue), so it is not marked once
			Narration->QueueLine(Cue.Name, false);
		}
		break;
	case EBuzCinematicCueType::Music:
		if (UBuzMusicComponent* Music = Pawn ? Pawn->FindComponentByClass<UBuzMusicComponent>() : nullptr)
		{
			Music->PlayMusic(Cue.Name, Cue.Value);
		}
		break;
	case EBuzCinematicCueType::StopMusic:
		if (UBuzMusicComponent* Music = Pawn ? Pawn->FindComponentByClass<UBuzMusicComponent>() : nullptr)
		{
			Music->StopMusic(Cue.Value);
		}
		break;
	case EBuzCinematicCueType::Sound:
		UBuzAudioLibrary::PlayCue2D(this, Cue.Name, Cue.Value > 0.f ? Cue.Value : 1.f);
		break;
	case EBuzCinematicCueType::Flag:
		if (ABuzuliyetGameState* State = GetWorld()->GetGameState<ABuzuliyetGameState>())
		{
			State->SetStoryFlag(Cue.Name);
		}
		break;
	case EBuzCinematicCueType::FadeOut:
	case EBuzCinematicCueType::FadeIn:
		if (APlayerCameraManager* Camera = UGameplayStatics::GetPlayerCameraManager(this, 0))
		{
			const bool bOut = Cue.Type == EBuzCinematicCueType::FadeOut;
			Camera->StartCameraFade(bOut ? 0.f : 1.f, bOut ? 1.f : 0.f, FMath::Max(0.01f, Cue.Value), FLinearColor::Black, false, bOut);
		}
		break;
	}
}

void ABuzCinematicDirector::HandleSequenceFinished()
{
	// the player is still inside its own update here; tearing it down (and maybe starting the next film) waits a tick
	TWeakObjectPtr<ABuzCinematicDirector> WeakThis(this);
	GetWorldTimerManager().SetTimerForNextTick([WeakThis]()
	{
		if (WeakThis.IsValid())
		{
			WeakThis->Finish(true);
		}
	});
}

void ABuzCinematicDirector::AbortActive()
{
	if (Active)
	{
		if (Player)
		{
			Player->OnFinished.RemoveAll(this);
			Player->Stop();
		}
		Finish(false);
	}
}

void ABuzCinematicDirector::Finish(bool bApplyEndEffects)
{
	if (!Active)
	{
		return;
	}
	UBuzCinematicDefinition* Done = Active;
	const bool bFacts = bApplyEndEffects && Done->bShowFactsOnFinish;

	// cues at the very end (a last fade) still fire when the final frame lands between ticks
	if (bApplyEndEffects)
	{
		while (NextCue < CueOrder.Num())
		{
			FireCue(CueOrder[NextCue]);
			++NextCue;
		}
	}

	if (!bFacts)
	{
		EnterCinematicState(false);
	}
	Active = nullptr;
	SetActorTickEnabled(false);
	if (SequenceActor)
	{
		SequenceActor->Destroy();
		SequenceActor = nullptr;
	}
	Player = nullptr;

	// a film that ended on black hands back to play with a soft fade-in (the opening leaves it to the wake-up's own slower fade)
	const bool bBackToPlay = !bApplyEndEffects || (Done->NextCinematic.IsNone() && !Done->bReturnToMainMenu);
	if (bBackToPlay && !(bApplyEndEffects && Done->bHoldsWakeUp))
	{
		APlayerCameraManager* Camera = UGameplayStatics::GetPlayerCameraManager(this, 0);
		if (Camera && Camera->FadeAmount > 0.01f)
		{
			Camera->StartCameraFade(Camera->FadeAmount, 0.f, ReturnFadeSeconds, FLinearColor::Black, false, false);
		}
	}

	UE_LOG(LogBuzuliyet, Log, TEXT("Cinematic '%s' %s."), *Done->Id.ToString(), bApplyEndEffects ? TEXT("finished") : TEXT("aborted"));
	OnCinematicFinished.Broadcast(Done->Id);
	if (!bApplyEndEffects)
	{
		return;
	}

	if (ABuzuliyetGameState* State = GetWorld()->GetGameState<ABuzuliyetGameState>())
	{
		for (const FName& Flag : Done->FlagsOnFinish)
		{
			State->SetStoryFlag(Flag);
		}
	}
	if (Done->bSaveOnFinish)
	{
		if (UBuzSaveSubsystem* Save = GetGameInstance()->GetSubsystem<UBuzSaveSubsystem>())
		{
			Save->SaveGame();
		}
	}
	if (bFacts && OpenFacts())
	{
		return;
	}
	if (!Done->NextCinematic.IsNone())
	{
		PlayCinematic(Done->NextCinematic);
	}
	else if (Done->bReturnToMainMenu || bFacts)
	{
		if (UBuzGameInstance* GI = Cast<UBuzGameInstance>(GetGameInstance()))
		{
			GI->ReturnToMainMenu();
		}
	}
}

bool ABuzCinematicDirector::OpenFacts()
{
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	UClass* FactsClass = UBuzUIStyle::Get()->FactsClass.LoadSynchronous();
	UBuzFactsWidget* Facts = (PC && FactsClass) ? CreateWidget<UBuzFactsWidget>(PC, FactsClass) : nullptr;
	if (!Facts)
	{
		UE_LOG(LogBuzuliyet, Warning, TEXT("Facts screen could not be created (DA_UIStyle.FactsClass)."));
		return false;
	}
	bFactsShowing = true;
	Facts->AddToViewport(40);
	Facts->OnClosed.AddUniqueDynamic(this, &ABuzCinematicDirector::HandleFactsClosed);
	FInputModeUIOnly Mode;
	Mode.SetWidgetToFocus(Facts->TakeWidget());
	PC->SetInputMode(Mode);
	PC->SetShowMouseCursor(true);
	return true;
}

void ABuzCinematicDirector::HandleFactsClosed()
{
	// the credits roll straight after the facts, still in the end-of-game state; the main menu comes when they end
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	UClass* CreditsClass = UBuzUIStyle::Get()->CreditsClass.LoadSynchronous();
	UBuzCreditsWidget* Credits = (PC && CreditsClass) ? CreateWidget<UBuzCreditsWidget>(PC, CreditsClass) : nullptr;
	if (!Credits)
	{
		UE_LOG(LogBuzuliyet, Warning, TEXT("Credits could not be created (DA_UIStyle.CreditsClass)."));
		HandleCreditsFinished();
		return;
	}
	Credits->bSkippable = false;
	Credits->AddToViewport(40);
	Credits->OnFinished.AddUniqueDynamic(this, &ABuzCinematicDirector::HandleCreditsFinished);
	FInputModeUIOnly Mode;
	Mode.SetWidgetToFocus(Credits->TakeWidget());
	PC->SetInputMode(Mode);
	PC->SetShowMouseCursor(false);
}

void ABuzCinematicDirector::HandleCreditsFinished()
{
	bFactsShowing = false;
	if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
	{
		PC->SetShowMouseCursor(false);
		PC->SetInputMode(FInputModeGameOnly());
	}
	if (UBuzGameInstance* GI = Cast<UBuzGameInstance>(GetGameInstance()))
	{
		GI->ReturnToMainMenu();
	}
}
