#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BuzAmbienceComponent.generated.h"

class UAudioComponent;

/**
 * The player's constant soundscape (GDD "Ses ve muzik": silence-heavy; wind, creaking ice and breath come forward). It lives on the character and owns
 * a few persistent loops whose levels follow the world state, read fresh each time (the storm and wind loudness in the game state, whether the player
 * is indoors, the heat meter): wind (calm and storm, with the 30-second warning rise), falling snow, the room tone indoors, breath and shivering
 * by cold. Footsteps follow the distance walked and the floor underfoot, and ice creaks are scattered around the player outdoors now and then.
 * All sounds are cues in DA_AudioSettings; a missing cue is simply silent.
 */
UCLASS(ClassGroup = (Audio), meta = (BlueprintSpawnableComponent))
class BUZULIYET_API UBuzAmbienceComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UBuzAmbienceComponent();

	/** Set by the cinematic director: the player's own soundscape (wind, breath, steps) falls silent while a sequence carries the sound. */
	UPROPERTY(Transient, BlueprintReadWrite, Category = "Audio")
	bool bSuppressed = false;

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Debug/test: the loops' current levels and what the footsteps and creaks have done so far ("wind_calm=0.55 ... steps=12 creaks=1"). */
	UFUNCTION(BlueprintPure, Category = "Audio")
	FString GetDebugLevels() const;

	/** Distance walked between two footsteps (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Footsteps", meta = (ClampMin = "60.0"))
	float StrideCm = 175.f;

	/** Walking speed (cm/s) at which a footstep has its normal strength. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Footsteps", meta = (ClampMin = "50.0"))
	float ReferenceSpeed = 250.f;

	/** Seconds between the loops' level updates. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Ambience", meta = (ClampMin = "0.05"))
	float UpdateInterval = 0.25f;

	/** Wind level left inside a building (the cue's low-pass takes the rest). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Ambience", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float IndoorWindScale = 0.35f;

	/** Seconds between ice creaks outdoors (random in this range). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Ambience")
	FVector2D CreakInterval = FVector2D(16.f, 38.f);

	/** Heat below which breath turns heavy, and below which the player shivers. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Ambience")
	float HeavyBreathHeat = 50.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Ambience")
	float ShiverHeat = 25.f;

private:
	void UpdateLoops();
	void UpdateFootsteps(float DeltaTime);
	void UpdateCreaks(float DeltaTime, bool bIndoors);
	FName SurfaceCue(bool bIndoors) const;

	UPROPERTY(Transient) TObjectPtr<UAudioComponent> WindCalm;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> WindStorm;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Snowfall;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> RoomTone;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> BreathCalm;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> BreathHeavy;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Shiver;

	float UpdateTimer = 0.f;
	float StepAccum = 0.f;
	float CreakTimer = 0.f;
	bool bIndoorsNow = false;
	int32 StepCount = 0;
	/** Last level set per loop, in the order wind_calm, wind_storm, snowfall, room_tone, breath_calm, breath_heavy, shiver (for GetDebugLevels). */
	float Levels[7] = { 0.f, 0.f, 0.f, 0.f, 0.f, 0.f, 0.f };
	int32 CreakCount = 0;
	FName LastStepCue;
};
