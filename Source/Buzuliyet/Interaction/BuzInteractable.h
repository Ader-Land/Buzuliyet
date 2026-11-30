#pragma once

#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "Interaction/BuzArmsTypes.h"
#include "BuzInteractable.generated.h"

UINTERFACE(BlueprintType, MinimalAPI)
class UBuzInteractable : public UInterface
{
	GENERATED_BODY()
};

/** Implemented by anything the player can look at and press E on. */
class BUZULIYET_API IBuzInteractable
{
	GENERATED_BODY()

public:
	/** False hides the prompt and blocks interaction (e.g. a stove with no fuel to add). */
	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Interaction")
	bool CanInteract(AActor* Interactor) const;
	virtual bool CanInteract_Implementation(AActor* Interactor) const { return true; }

	/** Short action label shown near the crosshair (not tutorial text). */
	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Interaction")
	FText GetInteractionLabel(AActor* Interactor) const;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const { return FText::GetEmpty(); }

	/** Seconds the key must be held; 0 means instant. */
	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Interaction")
	float GetHoldDuration(AActor* Interactor) const;
	virtual float GetHoldDuration_Implementation(AActor* Interactor) const { return 0.f; }

	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Interaction")
	void Interact(AActor* Interactor);
	virtual void Interact_Implementation(AActor* Interactor) {}

	/**
	 * What the first-person hands do for the main interaction, asked just before it starts (at the start of a hold, or right
	 * before an instant Interact), so it reflects the state the action begins from.
	 */
	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Interaction")
	FBuzArmsRequest GetArmsRequest(AActor* Interactor) const;
	virtual FBuzArmsRequest GetArmsRequest_Implementation(AActor* Interactor) const { return FBuzArmsRequest(); }

	/** Optional second action on a separate key (instant). */
	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Interaction")
	bool CanSecondaryInteract(AActor* Interactor) const;
	virtual bool CanSecondaryInteract_Implementation(AActor* Interactor) const { return false; }

	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Interaction")
	FText GetSecondaryLabel(AActor* Interactor) const;
	virtual FText GetSecondaryLabel_Implementation(AActor* Interactor) const { return FText::GetEmpty(); }

	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Interaction")
	void SecondaryInteract(AActor* Interactor);
	virtual void SecondaryInteract_Implementation(AActor* Interactor) {}
};
