#include "Interaction/BuzPickupActor.h"

#include "Audio/BuzAudioLibrary.h"
#include "Components/StaticMeshComponent.h"
#include "Core/BuzuliyetCharacter.h"
#include "Core/BuzuliyetGameState.h"
#include "Narration/BuzNarrationComponent.h"
#include "Engine/StaticMesh.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"
#include "UI/BuzText.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	constexpr float GrayBoxScale = 0.3f;
}

ABuzPickupActor::ABuzPickupActor()
{
	PrimaryActorTick.bCanEverTick = false;

	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	RootComponent = Mesh;

	// Gray-box fallback until an item has its own world mesh.
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeFinder(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (CubeFinder.Succeeded())
	{
		Mesh->SetStaticMesh(CubeFinder.Object);
	}
	Mesh->SetRelativeScale3D(FVector(GrayBoxScale));
}

void ABuzPickupActor::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	if (Item && Item->WorldMesh)
	{
		Mesh->SetStaticMesh(Item->WorldMesh);
		// The 0.3 default only sizes the 1 m gray-box cube; a real mesh is modelled at true size (it shrank the radio to 8 cm).
		if (GetActorScale3D().Equals(FVector(GrayBoxScale)))
		{
			SetActorScale3D(FVector::OneVector);
		}
	}
}

bool ABuzPickupActor::CanInteract_Implementation(AActor* Interactor) const
{
	return Item != nullptr && Count > 0;
}

FText ABuzPickupActor::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	return BuzText::Format(TEXT("PickupLabel"), Item ? Item->GetDisplayName() : FText::GetEmpty());
}

FBuzArmsRequest ABuzPickupActor::GetArmsRequest_Implementation(AActor* Interactor) const
{
	return FBuzArmsRequest(EBuzArmsAction::Pickup, Item ? Item->WorldMesh.Get() : nullptr);
}

void ABuzPickupActor::Interact_Implementation(AActor* Interactor)
{
	UBuzInventoryComponent* Inventory = Interactor ? Interactor->FindComponentByClass<UBuzInventoryComponent>() : nullptr;
	if (!Inventory || !Item)
	{
		return;
	}

	int32 Taken = 0;
	if (Charges >= 0 && Item->MaxCharges > 0 && Count == 1)
	{
		// a dropped charged item (lighter, gas stove) keeps its charges
		Taken = Inventory->AddItemWithCharges(Item, Charges) ? 1 : 0;
	}
	else
	{
		Taken = Inventory->AddItem(Item, Count);
	}
	Count -= Taken;
	if (Taken > 0)
	{
		UBuzAudioLibrary::PlayCue(this, TEXT("pickup"), GetActorLocation());
	}
	else if (const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor))
	{
		// the bag is full: the item stays where it is, and Araz says so (no on-screen message, GDD)
		UBuzNarrationComponent* Narration = Character->GetNarration();
		if (Narration && !Narration->IsSpeaking() && !Narration->IsLineQueued(TEXT("Bag_Full")))
		{
			Narration->QueueLine(TEXT("Bag_Full"), false);
		}
	}
	if (Taken > 0 && !FlagOnPickup.IsNone())
	{
		if (ABuzuliyetGameState* GameState = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr)
		{
			GameState->SetStoryFlag(FlagOnPickup);
		}
	}
	if (Count <= 0)
	{
		Destroy();
	}
}

void ABuzPickupActor::SerializeSaveState(FArchive& Ar)
{
	UObject* SavedItem = Item;
	Ar << SavedItem;
	Ar << Count;
	Ar << Charges;
	if (Ar.IsLoading())
	{
		Item = Cast<UBuzItemDefinition>(SavedItem);
	}
}
