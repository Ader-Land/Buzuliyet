#include "Core/BuzuliyetPlayerController.h"

#include "Core/BuzuliyetGameState.h"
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

void ABuzuliyetPlayerController::BeginPlay()
{
	Super::BeginPlay();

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
