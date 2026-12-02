#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BuzInventoryComponent.generated.h"

class UBuzItemDefinition;
class UBuzSurvivalSettings;

USTRUCT(BlueprintType)
struct FBuzInventorySlot
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly)
	TObjectPtr<UBuzItemDefinition> Item = nullptr;

	UPROPERTY(BlueprintReadOnly)
	int32 Count = 0;

	/** Remaining uses for items with MaxCharges > 0. */
	UPROPERTY(BlueprintReadOnly)
	int32 Charges = 0;

	bool IsEmpty() const { return Item == nullptr || Count <= 0; }
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE(FBuzOnInventoryChanged);

/** Fixed-size slot inventory: every stack takes one slot, stack size comes from the item definition. */
UCLASS(ClassGroup = (Survival), meta = (BlueprintSpawnableComponent))
class BUZULIYET_API UBuzInventoryComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	void Initialize(UBuzSurvivalSettings* Settings);

	/** Adds as many as fit and returns the number actually added. */
	UFUNCTION(BlueprintCallable, Category = "Inventory")
	int32 AddItem(UBuzItemDefinition* Item, int32 Count);

	UFUNCTION(BlueprintPure, Category = "Inventory")
	bool CanFit(const UBuzItemDefinition* Item, int32 Count) const;

	/** Removes up to Count from one slot and returns the number removed. */
	UFUNCTION(BlueprintCallable, Category = "Inventory")
	int32 RemoveFromSlot(int32 SlotIndex, int32 Count);

	/** Removes up to Count of an item across slots and returns the number removed. */
	UFUNCTION(BlueprintCallable, Category = "Inventory")
	int32 RemoveItem(const UBuzItemDefinition* Item, int32 Count);

	UFUNCTION(BlueprintPure, Category = "Inventory")
	int32 CountOf(const UBuzItemDefinition* Item) const;

	UFUNCTION(BlueprintPure, Category = "Inventory")
	int32 GetSlotCount() const { return Slots.Num(); }

	UFUNCTION(BlueprintPure, Category = "Inventory")
	int32 GetUsedSlotCount() const;

	UFUNCTION(BlueprintPure, Category = "Inventory")
	const TArray<FBuzInventorySlot>& GetSlots() const { return Slots; }

	/** Adds one charged item (e.g. a packed-up stove with its fuel). Returns true if it fit. */
	UFUNCTION(BlueprintCallable, Category = "Inventory")
	bool AddItemWithCharges(UBuzItemDefinition* Item, int32 Charges);

	/** Replaces the whole inventory (used when loading a save). Pads or trims to the slot count. */
	void ImportSlots(const TArray<FBuzInventorySlot>& NewSlots);

	/** Index of the first slot holding this item, or INDEX_NONE. */
	UFUNCTION(BlueprintPure, Category = "Inventory")
	int32 FindSlotWith(const UBuzItemDefinition* Item) const;

	/** Spends one charge of the first matching item; the item disappears when its last charge is spent. */
	UFUNCTION(BlueprintCallable, Category = "Inventory")
	bool ConsumeCharge(const UBuzItemDefinition* Item);

	/** Uses the item in a slot: eats/drinks consumables or equips clothing. Returns true if the item was used. */
	UFUNCTION(BlueprintCallable, Category = "Inventory")
	bool UseItem(int32 SlotIndex);

	/** Puts the whole stack of a slot on the floor in front of the owner as a pickup (so a full inventory never blocks the story); false if nothing could be dropped. */
	UFUNCTION(BlueprintCallable, Category = "Inventory")
	bool DropSlot(int32 SlotIndex);

	UPROPERTY(BlueprintAssignable, Category = "Inventory")
	FBuzOnInventoryChanged OnInventoryChanged;

private:
	UPROPERTY()
	TArray<FBuzInventorySlot> Slots;
};
