#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BuzSleepComponent.generated.h"

class UBuzSurvivalSettings;

DECLARE_DYNAMIC_MULTICAST_DELEGATE(FBuzOnSleepEvent);

/**
 * Runs the sleep sequence: only possible while warmed by a burning fire, then a blackout in which
 * fatigue is restored, time advances and warming fires burn fuel.
 */
UCLASS(ClassGroup = (Survival), meta = (BlueprintSpawnableComponent))
class BUZULIYET_API UBuzSleepComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	void Initialize(UBuzSurvivalSettings* InSettings);

	UFUNCTION(BlueprintPure, Category = "Sleep")
	bool CanSleep() const;

	/** Starts sleeping; returns false (and fires OnSleepDenied) when the player is not warmed. */
	UFUNCTION(BlueprintCallable, Category = "Sleep")
	bool TrySleep();

	UFUNCTION(BlueprintPure, Category = "Sleep")
	bool IsSleeping() const { return bSleeping; }

	/** Fired when sleeping was refused for lack of heat (hook for the "I would freeze" inner voice). */
	UPROPERTY(BlueprintAssignable, Category = "Sleep")
	FBuzOnSleepEvent OnSleepDenied;

	/** Fired when the player wakes up (hook for the automatic save). */
	UPROPERTY(BlueprintAssignable, Category = "Sleep")
	FBuzOnSleepEvent OnSlept;

private:
	void FinishSleep();

	UPROPERTY(Transient)
	TObjectPtr<UBuzSurvivalSettings> Settings;

	bool bSleeping = false;
	FTimerHandle WakeTimer;
};
