#include "World/BuzFuelTank.h"

#include "Audio/BuzAudioLibrary.h"
#include "Components/StaticMeshComponent.h"
#include "Core/BuzuliyetCharacter.h"
#include "Engine/StaticMesh.h"
#include "Narration/BuzNarrationComponent.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"
#include "UI/BuzText.h"

namespace
{
	const TCHAR* TankPath = TEXT("/Game/Buzuliyet/Environment/Items/SM_Item_FuelTank.SM_Item_FuelTank");
}

ABuzFuelTank::ABuzFuelTank()
{
	PrimaryActorTick.bCanEverTick = false;
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	RootComponent = Mesh;
	Mesh->SetCollisionProfileName(TEXT("BlockAll"));
}

void ABuzFuelTank::LoadMesh()
{
	// loaded here so a level saved before the mesh existed still picks it up
	if (!Mesh->GetStaticMesh())
	{
		Mesh->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TankPath, nullptr, LOAD_NoWarn));
	}
}

void ABuzFuelTank::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	LoadMesh();
}

void ABuzFuelTank::BeginPlay()
{
	Super::BeginPlay();
	LoadMesh();
}

bool ABuzFuelTank::HasCarried(AActor* Interactor, const UBuzItemDefinition* Item) const
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	return Item && Character && Character->GetInventory() && Character->GetInventory()->CountOf(Item) > 0;
}

bool ABuzFuelTank::CanInteract_Implementation(AActor* Interactor) const
{
	return !bDrained;
}

FText ABuzFuelTank::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	return BuzText::Get(TEXT("Interact_FuelFill"));
}

float ABuzFuelTank::GetHoldDuration_Implementation(AActor* Interactor) const
{
	return HasCarried(Interactor, EmptyCan) ? FillSeconds : 0.f;
}

FBuzArmsRequest ABuzFuelTank::GetArmsRequest_Implementation(AActor* Interactor) const
{
	if (EmptyCan && HasCarried(Interactor, EmptyCan))
	{
		return FBuzArmsRequest(EBuzArmsAction::Place, EmptyCan->WorldMesh.Get());
	}
	return FBuzArmsRequest();
}

void ABuzFuelTank::Interact_Implementation(AActor* Interactor)
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	if (bDrained || !Character)
	{
		return;
	}
	if (!HasCarried(Interactor, EmptyCan))
	{
		UBuzNarrationComponent* Narration = Character->GetNarration();
		if (Narration && !Narration->IsSpeaking())
		{
			Narration->QueueLine(NeedsCanLine, false);
		}
		return;
	}
	UBuzInventoryComponent* Inventory = Character->GetInventory();
	// a swap, so it always fits even with a full inventory
	Inventory->RemoveItem(EmptyCan, 1);
	Inventory->AddItem(FullCan, 1);
	UBuzAudioLibrary::PlayCue(this, TEXT("fuel_pour"), GetActorLocation());
	bDrained = true;
}

void ABuzFuelTank::SerializeSaveState(FArchive& Ar)
{
	Ar << bDrained;
}
