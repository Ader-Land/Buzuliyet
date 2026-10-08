#include "Survival/BuzClothingComponent.h"

#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"
#include "Survival/BuzVitalsComponent.h"

UBuzClothingComponent::UBuzClothingComponent()
{
	Worn.SetNum(static_cast<int32>(EBuzClothingSlot::Count));
}

UBuzItemDefinition* UBuzClothingComponent::GetWorn(EBuzClothingSlot Slot) const
{
	const int32 Index = static_cast<int32>(Slot);
	return Worn.IsValidIndex(Index) ? Worn[Index].Get() : nullptr;
}

float UBuzClothingComponent::GetTotalProtection() const
{
	float Total = 0.f;
	for (const UBuzItemDefinition* Item : Worn)
	{
		if (Item)
		{
			Total += Item->ClothingProtection;
		}
	}
	return FMath::Clamp(Total, 0.f, 1.f);
}

bool UBuzClothingComponent::EquipFromInventory(int32 InventorySlotIndex)
{
	UBuzInventoryComponent* Inventory = GetOwner() ? GetOwner()->FindComponentByClass<UBuzInventoryComponent>() : nullptr;
	if (!Inventory || !Inventory->GetSlots().IsValidIndex(InventorySlotIndex))
	{
		return false;
	}

	UBuzItemDefinition* NewItem = Inventory->GetSlots()[InventorySlotIndex].Item;
	if (!NewItem || NewItem->ItemType != EBuzItemType::Clothing)
	{
		return false;
	}

	const int32 WornIndex = static_cast<int32>(NewItem->ClothingSlot);
	UBuzItemDefinition* Previous = Worn[WornIndex];

	// Free the inventory slot first so the swapped-out item always has room to return.
	Inventory->RemoveFromSlot(InventorySlotIndex, 1);
	Worn[WornIndex] = NewItem;
	if (Previous)
	{
		Inventory->AddItem(Previous, 1);
	}

	ApplyProtection();
	return true;
}

bool UBuzClothingComponent::Unequip(EBuzClothingSlot Slot)
{
	UBuzInventoryComponent* Inventory = GetOwner() ? GetOwner()->FindComponentByClass<UBuzInventoryComponent>() : nullptr;
	const int32 Index = static_cast<int32>(Slot);
	if (!Inventory || !Worn.IsValidIndex(Index) || !Worn[Index])
	{
		return false;
	}

	UBuzItemDefinition* Item = Worn[Index];
	if (Inventory->AddItem(Item, 1) < 1)
	{
		return false;
	}

	Worn[Index] = nullptr;
	ApplyProtection();
	return true;
}

void UBuzClothingComponent::ImportWorn(const TArray<UBuzItemDefinition*>& NewWorn)
{
	for (int32 Index = 0; Index < Worn.Num(); ++Index)
	{
		Worn[Index] = NewWorn.IsValidIndex(Index) ? NewWorn[Index] : nullptr;
	}
	ApplyProtection();
}

void UBuzClothingComponent::ApplyProtection()
{
	if (UBuzVitalsComponent* Vitals = GetOwner() ? GetOwner()->FindComponentByClass<UBuzVitalsComponent>() : nullptr)
	{
		Vitals->SetClothingProtection(GetTotalProtection());
	}
	OnClothingChanged.Broadcast();
}
