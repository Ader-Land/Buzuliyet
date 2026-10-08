#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "BuzSurvivalSettings.generated.h"

/**
 * Tunable survival numbers. Defaults mirror the GDD "Sayisal baslangic degerleri" table.
 * Edit the DA_SurvivalSettings asset, never hard-code these values elsewhere.
 */
UCLASS(BlueprintType)
class BUZULIYET_API UBuzSurvivalSettings : public UDataAsset
{
	GENERATED_BODY()

public:
	// Movement
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Movement")
	float BaseWalkSpeed = 250.f;

	// Interaction and inventory
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Interaction")
	float InteractionRange = 220.f;

	/** GDD: 10-12 slots, every item takes one slot; tuned in the prototype. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Inventory", meta = (ClampMin = "1"))
	int32 InventorySlotCount = 10;

	// Sleep (GDD: about 6-8 game hours, 20-30 s blackout, hunger/thirst -10, one stove firewood)
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sleep")
	float SleepBlackoutSeconds = 25.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sleep")
	float SleepGameHours = 7.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sleep")
	float SleepHungerCost = 10.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sleep")
	float SleepThirstCost = 10.f;

	/** Fuel burned by warming fires during one sleep (GDD: one firewood). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sleep")
	float SleepFuelCostSeconds = 180.f;

	// Hints (GDD: vague hint after 90 s without goal-directed interaction, clearer after 3 min)
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Hints")
	float HintDelay1Seconds = 90.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Hints")
	float HintDelay2Seconds = 180.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Hints")
	float HintDisplaySeconds = 8.f;

	// Threshold feedback
	/** Hunger/thirst below this value starts the desaturation effect. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Feedback")
	float StarveFeedbackThreshold = 25.f;

	/** Fatigue below this value starts the darkened-edges effect. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Feedback")
	float FatigueFeedbackThreshold = 40.f;

	// Death
	/** Seconds between the screen going dark and the last save being restored. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Death")
	float DeathRespawnDelaySeconds = 3.f;

	// Heat (units per minute, meters range 0-100)
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Heat")
	float OutdoorHeatLossPerMinute = 25.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Heat")
	float IndoorHeatLossPerMinute = 1.5f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Heat")
	float NightHeatMultiplier = 1.5f;

	/** Applied outdoors only, scaled by storm intensity (0-1). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Heat")
	float StormHeatMultiplier = 2.f;

	/** Applied when hunger or thirst has reached zero. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Heat")
	float StarvationHeatMultiplier = 1.5f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Heat")
	float LowFatigueThreshold = 20.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Heat")
	float LowFatigueHeatMultiplier = 1.3f;

	/** Upper bound for the product of all non-clothing heat-loss multipliers. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Heat")
	float MaxHeatLossMultiplier = 10.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Heat")
	float FireHeatGainPerMinute = 20.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Heat")
	float HeatWarningThreshold = 25.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Heat")
	float HeatCriticalThreshold = 10.f;

	// Other meters (units per minute)
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Meters")
	float HungerLossPerMinute = 1.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Meters")
	float ThirstLossPerMinute = 1.5f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Meters")
	float FatigueLossPerMinuteDay = 1.2f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Meters")
	float FatigueLossPerMinuteNight = 2.f;

	// Fatigue slowdowns
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Fatigue")
	float FatigueSlowThreshold1 = 40.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Fatigue")
	float FatigueSpeedMultiplier1 = 0.9f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Fatigue")
	float FatigueSlowThreshold2 = 20.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Fatigue")
	float FatigueSpeedMultiplier2 = 0.8f;
};
