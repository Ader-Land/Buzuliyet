#include "Interaction/BuzPickupActor.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"
#include "UI/BuzText.h"
#include "UObject/ConstructorHelpers.h"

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
	Mesh->SetRelativeScale3D(FVector(0.3f));
}

void ABuzPickupActor::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	if (Item && Item->WorldMesh)
	{
		Mesh->SetStaticMesh(Item->WorldMesh);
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

void ABuzPickupActor::Interact_Implementation(AActor* Interactor)
{
	UBuzInventoryComponent* Inventory = Interactor ? Interactor->FindComponentByClass<UBuzInventoryComponent>() : nullptr;
	if (!Inventory || !Item)
	{
		return;
	}

	Count -= Inventory->AddItem(Item, Count);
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
	if (Ar.IsLoading())
	{
		Item = Cast<UBuzItemDefinition>(SavedItem);
	}
}
