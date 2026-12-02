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

	// Inner voice (UBuzInnerVoiceComponent): when Araz says what his body tells him
	/** Hunger, thirst and fatigue below this say their first line. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Inner Voice")
	float InnerVoiceLowMeter = 30.f;

	/** ... and below this the critical one. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Inner Voice")
	float InnerVoiceCriticalMeter = 10.f;

	/** Heat that counts as recovered after a cold spell (the "a bit better" line). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Inner Voice")
	float InnerVoiceColdRecoverHeat = 60.f;

	/** The lighter is "nearly empty" at this many charges or fewer. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Inner Voice")
	int32 InnerVoiceLighterLowCharges = 3;

	/** Seconds the storm-warning thought waits so it follows broadcast 4 instead of talking over it. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Inner Voice")
	float InnerVoiceStormLineDelay = 8.f;

	// Threshold feedback
	/** Hunger/thirst below this value starts the desaturation effect. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Feedback")
	float StarveFeedbackThreshold = 25.f;

	/** Fatigue below this value starts the darkened-edges effect. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Feedback")
	float FatigueFeedbackThreshold = 40.f;

	// Strength of the screen effects at their worst (level 1). Kept mild on purpose: the player must still see the way
	// (playtest 2026-11-25: the old values blinded the screen).
	/** Vignette with no effect active (the engine default). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Feedback", meta = (ClampMin = "0.0"))
	float BaseVignette = 0.4f;

	/** Vignette added at full cold. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Feedback", meta = (ClampMin = "0.0"))
	float ColdVignette = 0.3f;

	/** Vignette added at zero fatigue. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Feedback", meta = (ClampMin = "0.0"))
	float FatigueVignette = 0.3f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Feedback", meta = (ClampMin = "0.0"))
	float MaxVignette = 1.0f;

	/** Colour removed at full cold / at zero hunger or thirst (0-1). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Feedback", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float ColdDesaturation = 0.2f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Feedback", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float StarveDesaturation = 0.25f;

	/** Saturation never drops below this, whatever stacks up. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Feedback", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float MinSaturation = 0.6f;

	/** Red taken out of the image at full cold (a cold blue cast); green loses 40 % of this. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Feedback", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float ColdBlueTint = 0.08f;

	/** Shiver amplitude in degrees when it starts and at full cold. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Feedback", meta = (ClampMin = "0.0"))
	float ShiverMinDegrees = 0.04f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Feedback", meta = (ClampMin = "0.0"))
	float ShiverMaxDegrees = 0.25f;

	/** Base shiver frequency (Hz); the three axes run slightly apart so it never looks mechanical. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Feedback", meta = (ClampMin = "0.1"))
	float ShiverFrequency = 7.f;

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

	/** Heat at the start of a new game (GDD: 85; Araz wakes in a cold house, so the meter has already begun to fall). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Heat", meta = (ClampMin = "1.0", ClampMax = "100.0"))
	float StartHeat = 85.f;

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
