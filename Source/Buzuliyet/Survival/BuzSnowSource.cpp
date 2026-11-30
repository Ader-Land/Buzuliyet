#include "Survival/BuzSnowSource.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"
#include "UI/BuzText.h"
#include "UObject/ConstructorHelpers.h"

ABuzSnowSource::ABuzSnowSource()
{
	PrimaryActorTick.bCanEverTick = false;

	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	RootComponent = Mesh;
	// Gray-box ledge until real art exists.
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeFinder(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (CubeFinder.Succeeded())
	{
		Mesh->SetStaticMesh(CubeFinder.Object);
	}
	Mesh->SetRelativeScale3D(FVector(0.5f, 0.8f, 0.1f));
}

bool ABuzSnowSource::CanInteract_Implementation(AActor* Interactor) const
{
	UBuzInventoryComponent* Inventory = Interactor ? Interactor->FindComponentByClass<UBuzInventoryComponent>() : nullptr;
	return Inventory && EmptyContainer && FilledContainer && Inventory->CountOf(EmptyContainer) > 0;
}

FText ABuzSnowSource::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	return BuzText::Get(TEXT("SnowCollect"));
}

FBuzArmsRequest ABuzSnowSource::GetArmsRequest_Implementation(AActor* Interactor) const
{
	// reach out with the empty cup and come back with snow in it
	return FBuzArmsRequest(EBuzArmsAction::Pickup, FilledContainer ? FilledContainer->WorldMesh.Get() : nullptr);
}

void ABuzSnowSource::Interact_Implementation(AActor* Interactor)
{
	UBuzInventoryComponent* Inventory = Interactor ? Interactor->FindComponentByClass<UBuzInventoryComponent>() : nullptr;
	if (!Inventory || !EmptyContainer || !FilledContainer)
	{
		return;
	}

	// The filled cup takes the freed slot, so the swap always fits.
	if (Inventory->RemoveItem(EmptyContainer, 1) > 0)
	{
		Inventory->AddItem(FilledContainer, 1);
	}
}
