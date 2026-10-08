#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Survival/BuzSurvivalTypes.h"
#include "BuzClothingComponent.generated.h"

class UBuzItemDefinition;

DECLARE_DYNAMIC_MULTICAST_DELEGATE(FBuzOnClothingChanged);

/** Four worn-clothing slots. The summed protection feeds the heat model through the vitals component. */
UCLASS(ClassGroup = (Survival), meta = (BlueprintSpawnableComponent))
class BUZULIYET_API UBuzClothingComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UBuzClothingComponent();

	/** Moves a clothing item from an inventory slot onto the body; a previously worn item returns to the inventory. */
	UFUNCTION(BlueprintCallable, Category = "Clothing")
	bool EquipFromInventory(int32 InventorySlotIndex);

	/** Takes an item off and puts it in the inventory; fails when the inventory is full. */
	UFUNCTION(BlueprintCallable, Category = "Clothing")
	bool Unequip(EBuzClothingSlot Slot);

	UFUNCTION(BlueprintPure, Category = "Clothing")
	UBuzItemDefinition* GetWorn(EBuzClothingSlot Slot) const;

	UFUNCTION(BlueprintPure, Category = "Clothing")
	float GetTotalProtection() const;

	/** Replaces the worn items (used when loading a save); one entry per slot, null for empty. */
	void ImportWorn(const TArray<UBuzItemDefinition*>& NewWorn);

	UPROPERTY(BlueprintAssignable, Category = "Clothing")
	FBuzOnClothingChanged OnClothingChanged;

private:
	void ApplyProtection();

	UPROPERTY()
	TArray<TObjectPtr<UBuzItemDefinition>> Worn;
};
