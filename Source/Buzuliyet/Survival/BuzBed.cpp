#include "Survival/BuzBed.h"

#include "Components/StaticMeshComponent.h"
#include "Core/BuzuliyetGameState.h"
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
	if (!RequiredFlag.IsNone())
	{
		const ABuzuliyetGameState* GameState = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr;
		if (!GameState || !GameState->HasStoryFlag(RequiredFlag))
		{
			return false;
		}
	}
	const UBuzSleepComponent* Sleep = Interactor ? Interactor->FindComponentByClass<UBuzSleepComponent>() : nullptr;
	return Sleep && !Sleep->IsSleeping();
}

FText ABuzBed::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	return BuzText::Get(TEXT("BedSleep"));
}

FBuzArmsRequest ABuzBed::GetArmsRequest_Implementation(AActor* Interactor) const
{
	// only when sleep is allowed; a refusal is the inner voice alone
	const UBuzSleepComponent* Sleep = Interactor ? Interactor->FindComponentByClass<UBuzSleepComponent>() : nullptr;
	return Sleep && Sleep->CanSleep() ? FBuzArmsRequest(EBuzArmsAction::LieDown, nullptr) : FBuzArmsRequest();
}

void ABuzBed::Interact_Implementation(AActor* Interactor)
{
	if (UBuzSleepComponent* Sleep = Interactor ? Interactor->FindComponentByClass<UBuzSleepComponent>() : nullptr)
	{
		Sleep->TrySleep();
	}
}
