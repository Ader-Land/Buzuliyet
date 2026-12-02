#include "Survival/BuzInventoryComponent.h"

#include "Audio/BuzAudioLibrary.h"
#include "Interaction/BuzPickupActor.h"

#include "Core/BuzFPArmsComponent.h"

#include "Engine/World.h"
#include "Save/BuzSaveable.h"
#include "Survival/BuzClothingComponent.h"
#include "Survival/BuzFireSource.h"
#include "Survival/BuzItemDefinition.h"
#include "Survival/BuzSurvivalSettings.h"
#include "Survival/BuzVitalsComponent.h"

void UBuzInventoryComponent::Initialize(UBuzSurvivalSettings* Settings)
{
	const int32 SlotCount = Settings ? Settings->InventorySlotCount : 10;
	Slots.Reset();
	Slots.SetNum(FMath::Max(1, SlotCount));
}

int32 UBuzInventoryComponent::AddItem(UBuzItemDefinition* Item, int32 Count)
{
	if (!Item || Count <= 0)
	{
		return 0;
	}

	const int32 MaxStack = Item->MaxCharges > 0 ? 1 : FMath::Max(1, Item->MaxStack);
	int32 Remaining = Count;

	// Top up existing stacks first, then use empty slots.
	for (FBuzInventorySlot& Slot : Slots)
	{
		if (Remaining <= 0) { break; }
		if (Slot.Item == Item && Slot.Count < MaxStack)
		{
			const int32 Moved = FMath::Min(Remaining, MaxStack - Slot.Count);
			Slot.Count += Moved;
			Remaining -= Moved;
		}
	}
	for (FBuzInventorySlot& Slot : Slots)
	{
		if (Remaining <= 0) { break; }
		if (Slot.IsEmpty())
		{
			const int32 Moved = FMath::Min(Remaining, MaxStack);
			Slot.Item = Item;
			Slot.Count = Moved;
			Slot.Charges = Item->bStartsWithoutCharges ? 0 : Item->MaxCharges;
			Remaining -= Moved;
		}
	}

	const int32 Added = Count - Remaining;
	if (Added > 0)
	{
		OnInventoryChanged.Broadcast();
	}
	return Added;
}

bool UBuzInventoryComponent::AddItemWithCharges(UBuzItemDefinition* Item, int32 Charges)
{
	if (!Item || AddItem(Item, 1) < 1)
	{
		return false;
	}
	// AddItem put it in the first free slot; find the newest uncharged copy and set its charges.
	for (int32 Index = Slots.Num() - 1; Index >= 0; --Index)
	{
		if (Slots[Index].Item == Item)
		{
			Slots[Index].Charges = FMath::Clamp(Charges, 0, FMath::Max(Item->MaxCharges, 0));
			break;
		}
	}
	OnInventoryChanged.Broadcast();
	return true;
}

bool UBuzInventoryComponent::CanFit(const UBuzItemDefinition* Item, int32 Count) const
{
	if (!Item || Count <= 0)
	{
		return true;
	}

	const int32 MaxStack = Item->MaxCharges > 0 ? 1 : FMath::Max(1, Item->MaxStack);
	int32 Room = 0;
	for (const FBuzInventorySlot& Slot : Slots)
	{
		if (Slot.IsEmpty())
		{
			Room += MaxStack;
		}
		else if (Slot.Item == Item)
		{
			Room += MaxStack - Slot.Count;
		}
	}
	return Room >= Count;
}

int32 UBuzInventoryComponent::RemoveFromSlot(int32 SlotIndex, int32 Count)
{
	if (!Slots.IsValidIndex(SlotIndex) || Slots[SlotIndex].IsEmpty() || Count <= 0)
	{
		return 0;
	}

	FBuzInventorySlot& Slot = Slots[SlotIndex];
	const int32 Removed = FMath::Min(Count, Slot.Count);
	Slot.Count -= Removed;
	if (Slot.Count <= 0)
	{
		Slot = FBuzInventorySlot();
	}
	OnInventoryChanged.Broadcast();
	return Removed;
}

int32 UBuzInventoryComponent::RemoveItem(const UBuzItemDefinition* Item, int32 Count)
{
	int32 Remaining = Count;
	for (int32 Index = Slots.Num() - 1; Index >= 0 && Remaining > 0; --Index)
	{
		if (Slots[Index].Item == Item)
		{
			Remaining -= RemoveFromSlot(Index, Remaining);
		}
	}
	return Count - Remaining;
}

int32 UBuzInventoryComponent::CountOf(const UBuzItemDefinition* Item) const
{
	int32 Total = 0;
	for (const FBuzInventorySlot& Slot : Slots)
	{
		if (Slot.Item == Item && !Slot.IsEmpty())
		{
			Total += Slot.Count;
		}
	}
	return Total;
}

int32 UBuzInventoryComponent::GetUsedSlotCount() const
{
	int32 Used = 0;
	for (const FBuzInventorySlot& Slot : Slots)
	{
		Used += Slot.IsEmpty() ? 0 : 1;
	}
	return Used;
}

void UBuzInventoryComponent::ImportSlots(const TArray<FBuzInventorySlot>& NewSlots)
{
	const int32 SlotCount = Slots.Num();
	Slots = NewSlots;
	Slots.SetNum(SlotCount > 0 ? SlotCount : NewSlots.Num());
	OnInventoryChanged.Broadcast();
}

int32 UBuzInventoryComponent::FindSlotWith(const UBuzItemDefinition* Item) const
{
	for (int32 Index = 0; Index < Slots.Num(); ++Index)
	{
		if (Slots[Index].Item == Item && !Slots[Index].IsEmpty())
		{
			return Index;
		}
	}
	return INDEX_NONE;
}

bool UBuzInventoryComponent::ConsumeCharge(const UBuzItemDefinition* Item)
{
	const int32 Index = FindSlotWith(Item);
	if (Index == INDEX_NONE || Slots[Index].Charges <= 0)
	{
		return false;
	}

	if (--Slots[Index].Charges <= 0)
	{
		Slots[Index] = FBuzInventorySlot();
	}
	OnInventoryChanged.Broadcast();
	return true;
}

bool UBuzInventoryComponent::UseItem(int32 SlotIndex)
{
	if (!Slots.IsValidIndex(SlotIndex) || Slots[SlotIndex].IsEmpty())
	{
		return false;
	}

	UBuzItemDefinition* Item = Slots[SlotIndex].Item;
	AActor* Owner = GetOwner();

	switch (Item->ItemType)
	{
	case EBuzItemType::Food:
	case EBuzItemType::Drink:
	{
		// Raw food and snow must be cooked or melted on a fire first.
		if (Item->CookResult)
		{
			return false;
		}
		UBuzVitalsComponent* Vitals = Owner ? Owner->FindComponentByClass<UBuzVitalsComponent>() : nullptr;
		if (!Vitals)
		{
			return false;
		}
		Vitals->AddToMeter(EBuzMeter::Hunger, Item->HungerRestore);
		Vitals->AddToMeter(EBuzMeter::Thirst, Item->ThirstRestore);
		UBuzFPArmsComponent::PlayOn(Owner, FBuzArmsRequest(EBuzArmsAction::Drink, Item->WorldMesh));
		UBuzAudioLibrary::PlayCue2D(Owner, Item->ThirstRestore > Item->HungerRestore ? TEXT("consume_drink") : TEXT("consume_food"));
		RemoveFromSlot(SlotIndex, 1);
		if (Item->ReplacementOnUse)
		{
			AddItem(Item->ReplacementOnUse, 1);
		}
		return true;
	}
	case EBuzItemType::Clothing:
	{
		UBuzClothingComponent* Clothing = Owner ? Owner->FindComponentByClass<UBuzClothingComponent>() : nullptr;
		return Clothing && Clothing->EquipFromInventory(SlotIndex);
	}
	case EBuzItemType::Deployable:
	{
		if (!Item->DeployActorClass || !Owner || !Owner->GetWorld())
		{
			return false;
		}
		// Drop it on the floor about 130 cm in front of the player.
		const FVector Forward = Owner->GetActorForwardVector().GetSafeNormal2D();
		const FVector Probe = Owner->GetActorLocation() + Forward * 130.f;
		FHitResult Hit;
		FCollisionQueryParams Params(SCENE_QUERY_STAT(BuzDeploy), false, Owner);
		if (!Owner->GetWorld()->LineTraceSingleByChannel(Hit, Probe + FVector(0, 0, 60), Probe - FVector(0, 0, 300), ECC_Visibility, Params))
		{
			return false;
		}
		const int32 SavedCharges = Slots[SlotIndex].Charges;
		FActorSpawnParameters SpawnParams;
		SpawnParams.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn;
		AActor* Deployed = Owner->GetWorld()->SpawnActor<AActor>(Item->DeployActorClass, Hit.ImpactPoint, FRotator(0.f, Owner->GetActorRotation().Yaw, 0.f), SpawnParams);
		if (!Deployed)
		{
			return false;
		}
		Deployed->Tags.AddUnique(IBuzSaveable::RuntimeTag);
		// Actor origins are usually mid-body; lift it so its bottom rests on the floor.
		if (const UPrimitiveComponent* Root = Cast<UPrimitiveComponent>(Deployed->GetRootComponent()))
		{
			const float Bottom = Root->Bounds.Origin.Z - Root->Bounds.BoxExtent.Z;
			Deployed->AddActorWorldOffset(FVector(0.f, 0.f, Hit.ImpactPoint.Z - Bottom));
		}
		// Charges on deployables carry their fuel in seconds.
		if (ABuzFireSource* Fire = Cast<ABuzFireSource>(Deployed))
		{
			Fire->SetFuelSeconds(static_cast<float>(SavedCharges));
		}
		RemoveFromSlot(SlotIndex, 1);
		return true;
	}
	default:
		return false;
	}
}

bool UBuzInventoryComponent::DropSlot(int32 SlotIndex)
{
	if (!Slots.IsValidIndex(SlotIndex) || Slots[SlotIndex].IsEmpty())
	{
		return false;
	}
	AActor* Owner = GetOwner();
	UWorld* World = Owner ? Owner->GetWorld() : nullptr;
	if (!World)
	{
		return false;
	}
	// about 120 cm in front of the owner, on whatever floor is there
	const FVector Forward = Owner->GetActorForwardVector().GetSafeNormal2D();
	const FVector Probe = Owner->GetActorLocation() + Forward * 120.f;
	FHitResult Hit;
	FCollisionQueryParams Params(SCENE_QUERY_STAT(BuzDrop), false, Owner);
	if (!World->LineTraceSingleByChannel(Hit, Probe + FVector(0, 0, 60), Probe - FVector(0, 0, 300), ECC_Visibility, Params))
	{
		return false;
	}
	const FBuzInventorySlot Slot = Slots[SlotIndex];
	FTransform Transform(FRotator(0.f, Owner->GetActorRotation().Yaw, 0.f), Hit.ImpactPoint + FVector(0.f, 0.f, 2.f));
	ABuzPickupActor* Pickup = World->SpawnActorDeferred<ABuzPickupActor>(ABuzPickupActor::StaticClass(), Transform, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
	if (!Pickup)
	{
		return false;
	}
	Pickup->Item = Slot.Item;
	Pickup->Count = Slot.Count;
	Pickup->Charges = Slot.Item->MaxCharges > 0 ? Slot.Charges : -1;
	Pickup->Tags.AddUnique(IBuzSaveable::RuntimeTag);
	Pickup->FinishSpawning(Transform);
	RemoveFromSlot(SlotIndex, Slot.Count);
	UBuzAudioLibrary::PlayCue(Owner, TEXT("drop"), Transform.GetLocation());
	return true;
}
