#include "Survival/BuzSleepComponent.h"

#include "Buzuliyet.h"
#include "Camera/PlayerCameraManager.h"
#include "Core/BuzuliyetGameState.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Survival/BuzFireSource.h"
#include "Survival/BuzSurvivalSettings.h"
#include "Survival/BuzVitalsComponent.h"
#include "TimerManager.h"

void UBuzSleepComponent::Initialize(UBuzSurvivalSettings* InSettings)
{
	Settings = InSettings ? InSettings : NewObject<UBuzSurvivalSettings>(this);
}

bool UBuzSleepComponent::CanSleep() const
{
	const UBuzVitalsComponent* Vitals = GetOwner() ? GetOwner()->FindComponentByClass<UBuzVitalsComponent>() : nullptr;
	return Vitals && !bSleeping && !Vitals->IsDead() && Vitals->IsNearFire();
}

bool UBuzSleepComponent::TrySleep()
{
	APawn* Pawn = Cast<APawn>(GetOwner());
	if (!Pawn || bSleeping || !Settings)
	{
		return false;
	}
	if (!CanSleep())
	{
		UE_LOG(LogBuzuliyet, Log, TEXT("Sleep refused: not warmed by a fire."));
		OnSleepDenied.Broadcast();
		return false;
	}

	bSleeping = true;
	if (ABuzuliyetGameState* GameState = GetWorld()->GetGameState<ABuzuliyetGameState>())
	{
		GameState->SetWeatherPaused(true);
	}
	if (UBuzVitalsComponent* Vitals = Pawn->FindComponentByClass<UBuzVitalsComponent>())
	{
		Vitals->bSimulationPaused = true;
	}

	if (APlayerController* PC = Cast<APlayerController>(Pawn->GetController()))
	{
		Pawn->DisableInput(PC);
		if (PC->PlayerCameraManager)
		{
			PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, 2.f, FLinearColor::Black, false, true);
		}
	}

	GetWorld()->GetTimerManager().SetTimer(WakeTimer, this, &UBuzSleepComponent::FinishSleep, FMath::Max(0.1f, Settings->SleepBlackoutSeconds), false);
	return true;
}

void UBuzSleepComponent::FinishSleep()
{
	APawn* Pawn = Cast<APawn>(GetOwner());
	if (!Pawn || !Settings)
	{
		bSleeping = false;
		return;
	}

	UBuzVitalsComponent* Vitals = Pawn->FindComponentByClass<UBuzVitalsComponent>();
	if (Vitals)
	{
		Vitals->SetMeter(EBuzMeter::Fatigue, 100.f);
		Vitals->AddToMeter(EBuzMeter::Hunger, -Settings->SleepHungerCost);
		Vitals->AddToMeter(EBuzMeter::Thirst, -Settings->SleepThirstCost);
	}

	// Warming fires burn through some fuel while the player sleeps.
	for (TActorIterator<ABuzFireSource> It(GetWorld()); It; ++It)
	{
		if (It->IsBurning() && FVector::Dist(It->GetActorLocation(), Pawn->GetActorLocation()) <= It->HeatRadius)
		{
			It->SetFuelSeconds(It->GetFuelSeconds() - Settings->SleepFuelCostSeconds);
		}
	}

	if (ABuzuliyetGameState* GameState = GetWorld()->GetGameState<ABuzuliyetGameState>())
	{
		GameState->AdvanceGameTime(Settings->SleepGameHours);
		GameState->SetWeatherPaused(false);
	}

	if (APlayerController* PC = Cast<APlayerController>(Pawn->GetController()))
	{
		Pawn->EnableInput(PC);
		if (PC->PlayerCameraManager)
		{
			PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 3.f, FLinearColor::Black, false, false);
		}
	}

	if (Vitals)
	{
		Vitals->bSimulationPaused = false;
	}
	bSleeping = false;
	OnSlept.Broadcast();
}
