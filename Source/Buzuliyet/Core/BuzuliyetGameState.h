#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameStateBase.h"
#include "BuzuliyetGameState.generated.h"

class UBuzWeatherSettings;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FBuzStoryFlagSet, FName, Flag);

/**
 * Single source of truth for world conditions read by survival, audio, visibility and lighting.
 * It owns the in-game clock and the storm schedule; every other system only reads the derived values.
 */
UCLASS()
class BUZULIYET_API ABuzuliyetGameState : public AGameStateBase
{
	GENERATED_BODY()

public:
	ABuzuliyetGameState();

	virtual void PostInitializeComponents() override;
	virtual void Tick(float DeltaSeconds) override;

	/** Timing and storm numbers; assigned on BP_BuzuliyetGameState. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "World")
	TObjectPtr<UBuzWeatherSettings> WeatherSettings;

	/** In-game clock, 0-24 hours. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "World")
	float GameTimeHours = 7.f;

	/** Derived from the clock every frame. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "World")
	bool bIsNight = false;

	/** Storm intensity, 0 (none) to 1 (full whiteout). Derived from the schedule every frame. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "World")
	float StormIntensity = 0.f;

	/** 0 to 1 while the storm warning (rising wind) runs before a storm; 0 otherwise. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "World")
	float StormWarning01 = 0.f;

	/** Moves the clock forward (used by sleep) and wraps at 24. */
	UFUNCTION(BlueprintCallable, Category = "World")
	void AdvanceGameTime(float Hours);

	/** Sets the clock to an hour of the day (0-24). */
	UFUNCTION(BlueprintCallable, Category = "World")
	void SetGameTime(float Hours);

	/** Stops the clock and the storm timer (used while the player sleeps). */
	UFUNCTION(BlueprintCallable, Category = "World")
	void SetWeatherPaused(bool bPaused) { bWeatherPaused = bPaused; }

	UFUNCTION(BlueprintPure, Category = "World")
	bool IsWeatherPaused() const { return bWeatherPaused; }

	/** Starts a storm right now (warning skipped). */
	UFUNCTION(BlueprintCallable, Category = "World")
	void ForceStormStart();

	/** Ends the current or announced storm; the next one comes a full interval later. */
	UFUNCTION(BlueprintCallable, Category = "World")
	void ForceStormEnd();

	/** Holds the storm intensity at a fixed value for testing. A negative value returns to the schedule. */
	UFUNCTION(BlueprintCallable, Category = "World")
	void SetStormOverride(float Intensity01);

	/** Multiplies the speed of the clock and the storm timer, for testing. */
	UFUNCTION(BlueprintCallable, Category = "World")
	void SetTimeScale(float Scale) { TimeScale = FMath::Max(0.f, Scale); }

	UFUNCTION(BlueprintPure, Category = "World")
	float GetTimeScale() const { return TimeScale; }

	/** Seconds until the next storm warning begins; 0 while a warning or storm is under way. */
	UFUNCTION(BlueprintPure, Category = "World")
	float GetSecondsUntilNextStorm() const;

	/** Wind loudness 0-1: rises during the warning and stays at full during a storm. */
	UFUNCTION(BlueprintPure, Category = "World")
	float GetWindLoudness01() const { return FMath::Max(StormWarning01, StormIntensity); }

	/** 1 in calm weather, lower during storms. Audio systems multiply their volume by this. */
	UFUNCTION(BlueprintPure, Category = "World")
	float GetRadioVolumeMultiplier() const;

	UFUNCTION(BlueprintPure, Category = "World")
	float GetFootstepVolumeMultiplier() const;

	/** Radio static amount 0-1; follows the storm. */
	UFUNCTION(BlueprintPure, Category = "World")
	float GetRadioStatic01() const { return StormIntensity; }

	/** Playtime seconds since the start; saved so storms resume at the same point. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "World")
	float StormClockSeconds = 0.f;

	/** Value of StormClockSeconds at which the next (or current) storm begins. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "World")
	float NextStormStartSeconds = 900.f;

	// ---- story progress (single source: doors, lights, radio and the save read these flags, nothing keeps a copy)

	/** Marks a story flag (see Core/BuzStoryFlags.h). Fires OnStoryFlagSet the first time only. */
	UFUNCTION(BlueprintCallable, Category = "Story")
	void SetStoryFlag(FName Flag);

	UFUNCTION(BlueprintPure, Category = "Story")
	bool HasStoryFlag(FName Flag) const { return StoryFlags.Contains(Flag); }

	UFUNCTION(BlueprintPure, Category = "Story")
	TArray<FName> GetStoryFlagList() const { return StoryFlags.Array(); }

	/** Replaces all flags (loading a save); every flag in the list counts as newly set so listeners catch up. */
	void ReplaceStoryFlags(const TArray<FName>& Flags);

	/** Fired when a flag is set for the first time. */
	UPROPERTY(BlueprintAssignable, Category = "Story")
	FBuzStoryFlagSet OnStoryFlagSet;

private:
	void UpdateDerivedState();

	TSet<FName> StoryFlags;

	bool bWeatherPaused = false;
	float TimeScale = 1.f;
	float StormOverride = -1.f;
};
