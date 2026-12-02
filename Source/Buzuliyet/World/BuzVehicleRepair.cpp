#include "World/BuzVehicleRepair.h"

#include "Audio/BuzAudioLibrary.h"
#include "Components/StaticMeshComponent.h"
#include "Core/BuzStoryFlags.h"
#include "Core/BuzuliyetCharacter.h"
#include "Core/BuzuliyetGameState.h"
#include "Engine/StaticMesh.h"
#include "Narration/BuzNarrationComponent.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"
#include "UI/BuzText.h"

namespace
{
	const TCHAR* RepairTractorPath = TEXT("/Game/Buzuliyet/Environment/Props/SM_P_Tractor.SM_P_Tractor");
	const TCHAR* RepairBatteryPath = TEXT("/Game/Buzuliyet/Environment/Items/SM_Item_Battery.SM_Item_Battery");
	const TCHAR* RepairFuelPath = TEXT("/Game/Buzuliyet/Environment/Items/SM_Item_FuelCan.SM_Item_FuelCan");
	const TCHAR* RepairBladePath = TEXT("/Game/Buzuliyet/Environment/Items/SM_Item_IceBlade.SM_Item_IceBlade");
}

ABuzVehicleRepair::ABuzVehicleRepair()
{
	PrimaryActorTick.bCanEverTick = false;

	Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Body"));
	RootComponent = Body;
	Body->SetCollisionProfileName(TEXT("BlockAll"));

	// the fitted parts: positions are set in the level (place_workshop_interior.py)
	BatteryMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("BatteryMesh"));
	FuelMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("FuelMesh"));
	BladeMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("BladeMesh"));
	for (UStaticMeshComponent* Part : { BatteryMesh.Get(), FuelMesh.Get(), BladeMesh.Get() })
	{
		Part->SetupAttachment(Body);
		Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Part->SetVisibility(false);
	}
}

void ABuzVehicleRepair::LoadMeshes()
{
	if (!Body->GetStaticMesh())
	{
		Body->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, RepairTractorPath, nullptr, LOAD_NoWarn));
	}
	if (!BatteryMesh->GetStaticMesh())
	{
		BatteryMesh->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, RepairBatteryPath, nullptr, LOAD_NoWarn));
	}
	if (!FuelMesh->GetStaticMesh())
	{
		FuelMesh->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, RepairFuelPath, nullptr, LOAD_NoWarn));
	}
	if (!BladeMesh->GetStaticMesh())
	{
		BladeMesh->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, RepairBladePath, nullptr, LOAD_NoWarn));
	}
}

void ABuzVehicleRepair::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	LoadMeshes();
	ApplyState();
}

void ABuzVehicleRepair::BeginPlay()
{
	Super::BeginPlay();
	LoadMeshes();
	ApplyState();
}

void ABuzVehicleRepair::ApplyState()
{
	BatteryMesh->SetVisibility(bBattery);
	FuelMesh->SetVisibility(bFuel);
	BladeMesh->SetVisibility(bBlade);
}

bool ABuzVehicleRepair::HasCarried(AActor* Interactor, const UBuzItemDefinition* Item) const
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	return Item && Character && Character->GetInventory() && Character->GetInventory()->CountOf(Item) > 0;
}

const UBuzItemDefinition* ABuzVehicleRepair::NextPart(AActor* Interactor) const
{
	if (!bBattery && HasCarried(Interactor, BatteryItem))
	{
		return BatteryItem;
	}
	if (!bFuel && HasCarried(Interactor, FuelItem))
	{
		return FuelItem;
	}
	if (!bBlade && HasCarried(Interactor, BladeItem))
	{
		return BladeItem;
	}
	return nullptr;
}

bool ABuzVehicleRepair::CanInteract_Implementation(AActor* Interactor) const
{
	return !IsComplete() && NextPart(Interactor) != nullptr;
}

FText ABuzVehicleRepair::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	return BuzText::Get(TEXT("Interact_Fit"));
}

float ABuzVehicleRepair::GetHoldDuration_Implementation(AActor* Interactor) const
{
	return NextPart(Interactor) ? FitSeconds : 0.f;
}

FBuzArmsRequest ABuzVehicleRepair::GetArmsRequest_Implementation(AActor* Interactor) const
{
	if (const UBuzItemDefinition* Part = NextPart(Interactor))
	{
		return FBuzArmsRequest(EBuzArmsAction::Place, Part->WorldMesh.Get());
	}
	return FBuzArmsRequest();
}

void ABuzVehicleRepair::Interact_Implementation(AActor* Interactor)
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	const UBuzItemDefinition* Part = NextPart(Interactor);
	if (!Character || !Character->GetInventory() || !Part)
	{
		return;
	}
	FName Line;
	if (Part == BatteryItem)
	{
		bBattery = true;
		Line = TEXT("Vehicle_BatteryFitted");
	}
	else if (Part == FuelItem)
	{
		bFuel = true;
		Line = TEXT("Vehicle_FuelFitted");
	}
	else
	{
		bBlade = true;
		Line = TEXT("Vehicle_BladeFitted");
	}
	Character->GetInventory()->RemoveItem(Part, 1);
	ApplyState();
	UBuzAudioLibrary::PlayCue(this, IsComplete() ? TEXT("metal_heavy") : TEXT("part_fit"), GetActorLocation());

	TArray<FName> Lines;
	Lines.Add(Line);
	if (IsComplete())
	{
		if (ABuzuliyetGameState* GameState = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr)
		{
			GameState->SetStoryFlag(BuzStory::VehicleReady());
		}
		Lines.Add(TEXT("Vehicle_Ready"));
	}
	if (UBuzNarrationComponent* Narration = Character->GetNarration())
	{
		Narration->QueueLines(Lines, false);
	}
}

void ABuzVehicleRepair::SerializeSaveState(FArchive& Ar)
{
	Ar << bBattery << bFuel << bBlade;
	if (Ar.IsLoading())
	{
		LoadMeshes();
		ApplyState();
	}
}
