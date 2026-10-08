#include "Survival/BuzBed.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Survival/BuzSleepComponent.h"
#include "UI/BuzText.h"
#include "UObject/ConstructorHelpers.h"

ABuzBed::ABuzBed()
{
	PrimaryActorTick.bCanEverTick = false;

	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	RootComponent = Mesh;
	// Gray-box mattress until real art exists.
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeFinder(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (CubeFinder.Succeeded())
	{
		Mesh->SetStaticMesh(CubeFinder.Object);
	}
	Mesh->SetRelativeScale3D(FVector(0.9f, 2.0f, 0.4f));
}

bool ABuzBed::CanInteract_Implementation(AActor* Interactor) const
{
	const UBuzSleepComponent* Sleep = Interactor ? Interactor->FindComponentByClass<UBuzSleepComponent>() : nullptr;
	return Sleep && !Sleep->IsSleeping();
}

FText ABuzBed::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	return BuzText::Get(TEXT("BedSleep"));
}

void ABuzBed::Interact_Implementation(AActor* Interactor)
{
	if (UBuzSleepComponent* Sleep = Interactor ? Interactor->FindComponentByClass<UBuzSleepComponent>() : nullptr)
	{
		Sleep->TrySleep();
	}
}
