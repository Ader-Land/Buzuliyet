#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BuzInteractionComponent.generated.h"

class UBuzSurvivalSettings;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FBuzOnFocusChanged, AActor*, NewFocus);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FBuzOnInteracted);

/**
 * Traces from the player's view each tick to find the focused IBuzInteractable and runs
 * instant or press-and-hold interactions on it.
 */
UCLASS(ClassGroup = (Interaction), meta = (BlueprintSpawnableComponent))
class BUZULIYET_API UBuzInteractionComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UBuzInteractionComponent();

	void Initialize(UBuzSurvivalSettings* InSettings);

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Called when the interact key goes down. */
	UFUNCTION(BlueprintCallable, Category = "Interaction")
	void BeginInteract();

	/** Called when the secondary interact key (F) goes down; instant. */
	UFUNCTION(BlueprintCallable, Category = "Interaction")
	void BeginSecondaryInteract();

	/** Called when the interact key is released or cancelled. */
	UFUNCTION(BlueprintCallable, Category = "Interaction")
	void EndInteract();

	UFUNCTION(BlueprintPure, Category = "Interaction")
	AActor* GetFocusedActor() const { return FocusedActor.Get(); }

	UFUNCTION(BlueprintPure, Category = "Interaction")
	FText GetFocusLabel() const;

	UFUNCTION(BlueprintPure, Category = "Interaction")
	FText GetSecondaryFocusLabel() const;

	/** 0-1 progress of the current hold interaction; 0 when idle. */
	UFUNCTION(BlueprintPure, Category = "Interaction")
	float GetHoldProgress() const { return HoldProgress; }

	UFUNCTION(BlueprintPure, Category = "Interaction")
	bool IsHolding() const { return bHolding; }

	UPROPERTY(BlueprintAssignable, Category = "Interaction")
	FBuzOnFocusChanged OnFocusChanged;

	/** Fired after any primary or secondary interaction ran (used by the hint timers). */
	UPROPERTY(BlueprintAssignable, Category = "Interaction")
	FBuzOnInteracted OnInteracted;

protected:
	UPROPERTY(Transient)
	TObjectPtr<UBuzSurvivalSettings> Settings;

private:
	void UpdateFocus();
	void SetFocus(AActor* NewFocus);
	void ResetHold();
	/** Ends a hold that did not complete (released, looked away), stopping the hands too. */
	void CancelHold();
	void ExecuteInteraction();

	TWeakObjectPtr<AActor> FocusedActor;
	bool bHolding = false;
	float HoldTime = 0.f;
	float HoldDuration = 0.f;
	float HoldProgress = 0.f;
	/** Part of the job done before this hold started (IBuzInteractable::GetHoldResumeFraction). */
	float HoldResume = 0.f;
	/** The actor the running hold belongs to (focus may already have moved on when it is cancelled). */
	TWeakObjectPtr<AActor> HoldTarget;
};
