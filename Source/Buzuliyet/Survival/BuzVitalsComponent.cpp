#include "Survival/BuzVitalsComponent.h"

#include "Buzuliyet.h"
#include "Core/BuzuliyetGameState.h"
#include "Engine/Engine.h"
#include "Survival/BuzSurvivalSettings.h"

UBuzVitalsComponent::UBuzVitalsComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UBuzVitalsComponent::Initialize(UBuzSurvivalSettings* InSettings)
{
	Settings = InSettings;
	if (!Settings)
	{
		UE_LOG(LogBuzuliyet, Warning, TEXT("Vitals on %s has no survival settings; using built-in defaults."), *GetNameSafe(GetOwner()));
		Settings = NewObject<UBuzSurvivalSettings>(this);
	}
	// a new game starts here; loading a save overwrites the meters afterwards
	Heat = Settings->StartHeat;
}

float& UBuzVitalsComponent::MeterRef(EBuzMeter Meter)
{
	switch (Meter)
	{
	case EBuzMeter::Heat: return Heat;
	case EBuzMeter::Hunger: return Hunger;
	case EBuzMeter::Thirst: return Thirst;
	default: return Fatigue;
	}
}

float UBuzVitalsComponent::GetMeter(EBuzMeter Meter) const
{
	return const_cast<UBuzVitalsComponent*>(this)->MeterRef(Meter);
}

void UBuzVitalsComponent::SetMeter(EBuzMeter Meter, float NewValue)
{
	MeterRef(Meter) = FMath::Clamp(NewValue, 0.f, 100.f);
}

void UBuzVitalsComponent::AddToMeter(EBuzMeter Meter, float Delta)
{
	SetMeter(Meter, GetMeter(Meter) + Delta);
}

void UBuzVitalsComponent::SetClothingProtection(float Protection01)
{
	ClothingProtection = FMath::Clamp(Protection01, 0.f, 1.f);
}

void UBuzVitalsComponent::AddIndoorOverlap() { ++IndoorOverlaps; }
void UBuzVitalsComponent::RemoveIndoorOverlap() { IndoorOverlaps = FMath::Max(0, IndoorOverlaps - 1); }
void UBuzVitalsComponent::AddFireOverlap() { ++FireOverlaps; }
void UBuzVitalsComponent::RemoveFireOverlap() { FireOverlaps = FMath::Max(0, FireOverlaps - 1); }

float UBuzVitalsComponent::GetSpeedMultiplier() const
{
	if (!Settings)
	{
		return 1.f;
	}
	if (Fatigue < Settings->FatigueSlowThreshold2)
	{
		return Settings->FatigueSpeedMultiplier2;
	}
	if (Fatigue < Settings->FatigueSlowThreshold1)
	{
		return Settings->FatigueSpeedMultiplier1;
	}
	return 1.f;
}

FBuzHeatBreakdown UBuzVitalsComponent::ComputeHeatBreakdown() const
{
	FBuzHeatBreakdown B;
	if (!Settings)
	{
		return B;
	}

	const ABuzuliyetGameState* GameState = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr;
	const bool bNight = GameState && GameState->bIsNight;
	const float Storm = GameState ? FMath::Clamp(GameState->StormIntensity, 0.f, 1.f) : 0.f;

	B.bIndoors = IsIndoors();
	B.bNearFire = IsNearFire();

	if (B.bNearFire)
	{
		B.RatePerMinute = Settings->FireHeatGainPerMinute;
		return B;
	}

	B.BaseLossPerMinute = B.bIndoors ? Settings->IndoorHeatLossPerMinute : Settings->OutdoorHeatLossPerMinute;
	B.ClothingFactor = 1.f - ClothingProtection;
	B.NightFactor = bNight ? Settings->NightHeatMultiplier : 1.f;
	// Walls shelter from storms, so the storm factor only applies outdoors.
	B.StormFactor = B.bIndoors ? 1.f : FMath::Lerp(1.f, Settings->StormHeatMultiplier, Storm);
	B.StarvationFactor = (Hunger <= 0.f || Thirst <= 0.f) ? Settings->StarvationHeatMultiplier : 1.f;
	B.FatigueFactor = (Fatigue < Settings->LowFatigueThreshold) ? Settings->LowFatigueHeatMultiplier : 1.f;

	const float ConditionFactor = FMath::Min(
		B.NightFactor * B.StormFactor * B.StarvationFactor * B.FatigueFactor, Settings->MaxHeatLossMultiplier);
	B.RatePerMinute = -B.BaseLossPerMinute * B.ClothingFactor * ConditionFactor;
	return B;
}

void UBuzVitalsComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	if (!Settings)
	{
		return;
	}

	const FBuzHeatBreakdown Breakdown = ComputeHeatBreakdown();

	if (!bDead && !bSimulationPaused)
	{
		const float DeltaMinutes = DeltaTime * SimulationSpeed / 60.f;
		const ABuzuliyetGameState* GameState = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr;
		const bool bNight = GameState && GameState->bIsNight;

		Heat = FMath::Clamp(Heat + Breakdown.RatePerMinute * DeltaMinutes, 0.f, 100.f);
		Hunger = FMath::Clamp(Hunger - Settings->HungerLossPerMinute * DeltaMinutes, 0.f, 100.f);
		Thirst = FMath::Clamp(Thirst - Settings->ThirstLossPerMinute * DeltaMinutes, 0.f, 100.f);
		const float FatigueLoss = bNight ? Settings->FatigueLossPerMinuteNight : Settings->FatigueLossPerMinuteDay;
		Fatigue = FMath::Clamp(Fatigue - FatigueLoss * DeltaMinutes, 0.f, 100.f);

		if (Heat <= 0.f)
		{
			bDead = true;
			UE_LOG(LogBuzuliyet, Log, TEXT("Player died of cold."));
			OnDeath.Broadcast();
		}
	}

	if (bShowDebug)
	{
		DrawDebug(Breakdown);
	}
}

void UBuzVitalsComponent::RestoreMeters(float InHeat, float InHunger, float InThirst, float InFatigue)
{
	Heat = FMath::Clamp(InHeat, 0.f, 100.f);
	Hunger = FMath::Clamp(InHunger, 0.f, 100.f);
	Thirst = FMath::Clamp(InThirst, 0.f, 100.f);
	Fatigue = FMath::Clamp(InFatigue, 0.f, 100.f);
	bDead = Heat <= 0.f;
}

void UBuzVitalsComponent::ResetMeters()
{
	Hunger = Thirst = Fatigue = 100.f;
	Heat = Settings ? Settings->StartHeat : 100.f;
	bDead = false;
}

void UBuzVitalsComponent::DrawDebug(const FBuzHeatBreakdown& B) const
{
	if (!GEngine)
	{
		return;
	}
	GEngine->AddOnScreenDebugMessage(9100, 0.f, bDead ? FColor::Red : FColor::Cyan,
		FString::Printf(TEXT("Heat %.1f (%+.1f/min)  Hunger %.1f  Thirst %.1f  Fatigue %.1f%s"),
			Heat, B.RatePerMinute, Hunger, Thirst, Fatigue, bDead ? TEXT("  [DEAD]") : TEXT("")));
	GEngine->AddOnScreenDebugMessage(9101, 0.f, FColor::White,
		FString::Printf(TEXT("Indoors:%d  Fire:%d  Clothing:%.0f%%  Speed x%.2f  SimSpeed x%.1f"),
			B.bIndoors, B.bNearFire, ClothingProtection * 100.f, GetSpeedMultiplier(), SimulationSpeed));
	GEngine->AddOnScreenDebugMessage(9102, 0.f, FColor::White,
		FString::Printf(TEXT("Base %.1f  Clothing x%.2f  Night x%.2f  Storm x%.2f  Starve x%.2f  Fatigue x%.2f"),
			B.BaseLossPerMinute, B.ClothingFactor, B.NightFactor, B.StormFactor, B.StarvationFactor, B.FatigueFactor));
}
