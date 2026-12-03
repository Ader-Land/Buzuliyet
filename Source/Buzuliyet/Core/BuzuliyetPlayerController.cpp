#include "Core/BuzuliyetPlayerController.h"

#include "Cinematics/BuzCinematicDirector.h"
#include "Core/BuzuliyetGameState.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Weather/BuzWeatherActor.h"
#include "Save/BuzSaveSubsystem.h"
#include "Blueprint/UserWidget.h"
#include "Survival/BuzVitalsComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "UI/BuzHudWidget.h"
#include "UI/BuzInventoryScreenWidget.h"
#include "UI/BuzMenuWidget.h"
#include "UI/BuzNoteWidget.h"
#include "UI/BuzUIStyle.h"
#include "InputAction.h"
#include "Framework/Application/SlateApplication.h"

void ABuzuliyetPlayerController::BeginPlay()
{
	Super::BeginPlay();

	if (IsLocalController())
	{
		// The main menu leaves the viewport in UI-only mode with focus on its (now destroyed) widget; without this the
		// keyboard never reaches the game after "Yeni oyun"/"Devam".
		SetInputMode(FInputModeGameOnly());
		SetShowMouseCursor(false);
		FSlateApplication::Get().SetAllUserFocusToGameViewport();
	}

	if (IsLocalController() && HudWidgetClass)
	{
		Hud = CreateWidget<UBuzHudWidget>(this, HudWidgetClass);
		if (Hud)
		{
			Hud->AddToViewport();
		}
	}
}

void ABuzuliyetPlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();

	if (UEnhancedInputComponent* EnhancedInput = Cast<UEnhancedInputComponent>(InputComponent))
	{
		if (InventoryAction)
		{
			EnhancedInput->BindAction(InventoryAction, ETriggerEvent::Started, this, &ABuzuliyetPlayerController::ToggleInventory);
		}
		if (!PauseAction)
		{
			PauseAction = LoadObject<UInputAction>(nullptr, TEXT("/Game/Buzuliyet/Core/Input/IA_Pause.IA_Pause"), nullptr, LOAD_NoWarn);
		}
		if (PauseAction)
		{
			EnhancedInput->BindAction(PauseAction, ETriggerEvent::Started, this, &ABuzuliyetPlayerController::HandlePausePressed);
		}
	}
}

void ABuzuliyetPlayerController::ToggleInventory()
{
	if (!InventoryWidgetClass)
	{
		return;
	}

	if (!bInventoryOpen)
	{
		if (ABuzCinematicDirector::IsCinematicActive(this))
		{
			return;
		}
		InventoryScreen = CreateWidget<UBuzInventoryScreenWidget>(this, InventoryWidgetClass);
		if (!InventoryScreen)
		{
			return;
		}
		InventoryScreen->AddToViewport(10);
		bInventoryOpen = true;
		SetShowMouseCursor(true);
		SetIgnoreLookInput(true);
		FInputModeGameAndUI Mode;
		Mode.SetHideCursorDuringCapture(false);
		// the screen takes the keyboard (arrows select, E uses, Esc closes); Tab still reaches the game to close it
		Mode.SetWidgetToFocus(InventoryScreen->TakeWidget());
		SetInputMode(Mode);
	}
	else
	{
		if (InventoryScreen)
		{
			InventoryScreen->RemoveFromParent();
			InventoryScreen = nullptr;
		}
		bInventoryOpen = false;
		SetShowMouseCursor(false);
		SetIgnoreLookInput(false);
		SetInputMode(FInputModeGameOnly());
	}
}

void ABuzuliyetPlayerController::OpenNote(FName TitleKey, FName BodyKey)
{
	if (Note || bPauseOpen)
	{
		return;
	}
	if (bInventoryOpen)
	{
		ToggleInventory();
	}
	UClass* NoteClass = UBuzUIStyle::Get()->NoteClass.LoadSynchronous();
	Note = NoteClass ? CreateWidget<UBuzNoteWidget>(this, NoteClass) : nullptr;
	if (!Note)
	{
		return;
	}
	Note->AddToViewport(20);
	Note->SetNote(TitleKey, BodyKey);
	Note->OnClosed.AddUniqueDynamic(this, &ABuzuliyetPlayerController::HandleNoteClosed);
	SetIgnoreMoveInput(true);
	SetIgnoreLookInput(true);
	FInputModeUIOnly Mode;
	Mode.SetWidgetToFocus(Note->TakeWidget());
	SetInputMode(Mode);
}

void ABuzuliyetPlayerController::HandleNoteClosed()
{
	Note = nullptr;
	SetIgnoreMoveInput(false);
	SetIgnoreLookInput(false);
	SetInputMode(FInputModeGameOnly());
	FSlateApplication::Get().SetAllUserFocusToGameViewport();
}

void ABuzuliyetPlayerController::HandlePausePressed()
{
	if (Note)
	{
		Note->Close();
		return;
	}
	if (bInventoryOpen)
	{
		ToggleInventory();
		return;
	}
	SetPauseMenuOpen(!bPauseOpen);
}

void ABuzuliyetPlayerController::SetPauseMenuOpen(bool bOpen)
{
	if (bOpen == bPauseOpen)
	{
		return;
	}
	if (bOpen)
	{
		UClass* MenuClass = UBuzUIStyle::Get()->PauseMenuClass.LoadSynchronous();
		PauseMenu = MenuClass ? CreateWidget<UBuzMenuWidget>(this, MenuClass) : nullptr;
		if (!PauseMenu)
		{
			return;
		}
		PauseMenu->AddToViewport(50);
		bPauseOpen = true;
		SetPause(true);
		SetShowMouseCursor(true);
		FInputModeUIOnly Mode;
		Mode.SetWidgetToFocus(PauseMenu->TakeWidget());
		SetInputMode(Mode);
	}
	else
	{
		if (PauseMenu)
		{
			PauseMenu->RemoveFromParent();
			PauseMenu = nullptr;
		}
		bPauseOpen = false;
		SetPause(false);
		SetShowMouseCursor(false);
		SetInputMode(FInputModeGameOnly());
	}
}

UBuzVitalsComponent* ABuzuliyetPlayerController::GetVitals() const
{
	return GetPawn() ? GetPawn()->FindComponentByClass<UBuzVitalsComponent>() : nullptr;
}

void ABuzuliyetPlayerController::BuzDebug()
{
	if (UBuzVitalsComponent* Vitals = GetVitals())
	{
		Vitals->bShowDebug = !Vitals->bShowDebug;
	}
}

void ABuzuliyetPlayerController::BuzClothing(float Protection01)
{
	if (UBuzVitalsComponent* Vitals = GetVitals())
	{
		Vitals->SetClothingProtection(Protection01);
	}
}

void ABuzuliyetPlayerController::BuzTime(float Hour)
{
	if (ABuzuliyetGameState* GameState = GetWorld()->GetGameState<ABuzuliyetGameState>())
	{
		GameState->SetGameTime(Hour);
	}
}

void ABuzuliyetPlayerController::BuzTimeSpeed(float Scale)
{
	if (ABuzuliyetGameState* GameState = GetWorld()->GetGameState<ABuzuliyetGameState>())
	{
		GameState->SetTimeScale(Scale);
	}
}

void ABuzuliyetPlayerController::BuzStorm(float Intensity01)
{
	if (ABuzuliyetGameState* GameState = GetWorld()->GetGameState<ABuzuliyetGameState>())
	{
		GameState->SetStormOverride(Intensity01);
	}
}

void ABuzuliyetPlayerController::BuzStormNow()
{
	if (ABuzuliyetGameState* GameState = GetWorld()->GetGameState<ABuzuliyetGameState>())
	{
		GameState->ForceStormStart();
	}
}

void ABuzuliyetPlayerController::BuzStormEnd()
{
	if (ABuzuliyetGameState* GameState = GetWorld()->GetGameState<ABuzuliyetGameState>())
	{
		GameState->ForceStormEnd();
	}
}

void ABuzuliyetPlayerController::BuzWeather()
{
	for (TActorIterator<ABuzWeatherActor> It(GetWorld()); It; ++It)
	{
		It->ToggleDebug();
	}
}

void ABuzuliyetPlayerController::BuzMeter(const FString& MeterName, float Value)
{
	UBuzVitalsComponent* Vitals = GetVitals();
	if (!Vitals)
	{
		return;
	}
	if (MeterName.Equals(TEXT("Heat"), ESearchCase::IgnoreCase)) { Vitals->SetMeter(EBuzMeter::Heat, Value); }
	else if (MeterName.Equals(TEXT("Hunger"), ESearchCase::IgnoreCase)) { Vitals->SetMeter(EBuzMeter::Hunger, Value); }
	else if (MeterName.Equals(TEXT("Thirst"), ESearchCase::IgnoreCase)) { Vitals->SetMeter(EBuzMeter::Thirst, Value); }
	else if (MeterName.Equals(TEXT("Fatigue"), ESearchCase::IgnoreCase)) { Vitals->SetMeter(EBuzMeter::Fatigue, Value); }
}

void ABuzuliyetPlayerController::BuzSimSpeed(float Speed)
{
	if (UBuzVitalsComponent* Vitals = GetVitals())
	{
		Vitals->SimulationSpeed = FMath::Max(0.f, Speed);
	}
}

void ABuzuliyetPlayerController::BuzSave()
{
	if (UBuzSaveSubsystem* Save = GetGameInstance()->GetSubsystem<UBuzSaveSubsystem>())
	{
		Save->SaveGame();
	}
}

void ABuzuliyetPlayerController::BuzLoad()
{
	if (UBuzSaveSubsystem* Save = GetGameInstance()->GetSubsystem<UBuzSaveSubsystem>())
	{
		Save->LoadGame();
	}
}

void ABuzuliyetPlayerController::BuzCinematic(const FString& Id)
{
	if (ABuzCinematicDirector* Director = ABuzCinematicDirector::Find(this))
	{
		Director->PlayCinematic(FName(*Id));
	}
}

void ABuzuliyetPlayerController::BuzLook(float Sunny01, float Hour)
{
	if (ABuzWeatherActor* Weather = ABuzWeatherActor::Find(this))
	{
		Weather->SunnyBlend = FMath::Clamp(Sunny01, 0.f, 1.f);
		Weather->PresentationHour = Hour;
	}
}

void ABuzuliyetPlayerController::BuzCinematicStop()
{
	if (ABuzCinematicDirector* Director = ABuzCinematicDirector::Find(this))
	{
		Director->AbortActive();
	}
}

void ABuzuliyetPlayerController::BuzFlag(const FString& FlagName)
{
	if (ABuzuliyetGameState* GameState = GetWorld()->GetGameState<ABuzuliyetGameState>())
	{
		if (!FlagName.IsEmpty())
		{
			GameState->SetStoryFlag(FName(*FlagName));
		}
		FString List;
		for (const FName Flag : GameState->GetStoryFlagList())
		{
			List += Flag.ToString() + TEXT(" ");
		}
		if (GEngine)
		{
			GEngine->AddOnScreenDebugMessage(9201, 5.f, FColor::Yellow, FString::Printf(TEXT("Story flags: %s"), List.IsEmpty() ? TEXT("(none)") : *List));
		}
	}
}

void ABuzuliyetPlayerController::BuzFire(int32 bOn)
{
	UBuzVitalsComponent* Vitals = GetVitals();
	if (!Vitals)
	{
		return;
	}
	if (bOn && FakeFireOverlaps == 0)
	{
		Vitals->AddFireOverlap();
		FakeFireOverlaps = 1;
	}
	else if (!bOn && FakeFireOverlaps == 1)
	{
		Vitals->RemoveFireOverlap();
		FakeFireOverlaps = 0;
	}
}
