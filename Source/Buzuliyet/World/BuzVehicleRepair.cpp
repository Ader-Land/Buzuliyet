#include "World/BuzVehicleRepair.h"

#include "Audio/BuzAudioLibrary.h"
#include "Cinematics/BuzCinematicDirector.h"
#include "Components/AudioComponent.h"
#include "TimerManager.h"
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
	if (IsComplete())
	{
		return !bRunning;
	}
	return NextPart(Interactor) != nullptr;
}

FText ABuzVehicleRepair::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	return BuzText::Get(IsComplete() ? TEXT("Interact_StartEngine") : TEXT("Interact_Fit"));
}

float ABuzVehicleRepair::GetHoldDuration_Implementation(AActor* Interactor) const
{
	if (IsComplete())
	{
		return StartSeconds;
	}
	return NextPart(Interactor) ? FitSeconds : 0.f;
}

void ABuzVehicleRepair::OnHoldTick_Implementation(AActor* Interactor, float DeltaSeconds)
{
	if (!IsComplete() || bRunning)
	{
		return;
	}
	HoldElapsed += DeltaSeconds;
	if (CoughsDone < CoughTimes.Num() && HoldElapsed >= CoughTimes[CoughsDone])
	{
		++CoughsDone;
		Cough();
		if (CoughsDone == 1)
		{
			if (const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor))
			{
				if (UBuzNarrationComponent* Narration = Character->GetNarration())
				{
					Narration->QueueLine(TEXT("Final_Start_1"), false);
				}
			}
		}
	}
}

void ABuzVehicleRepair::OnHoldCancelled_Implementation(AActor* Interactor)
{
	// letting go starts the cranking over
	HoldElapsed = 0.f;
	CoughsDone = 0;
}

void ABuzVehicleRepair::Cough()
{
	// the cold engine turns over and dies: a burst of the running loop, faded out again (no separate cough recording exists)
	UBuzAudioLibrary::PlayCue(this, TEXT("metal_clunk"), GetActorLocation(), 0.8f);
	if (UAudioComponent* Burst = UBuzAudioLibrary::StartLoopAttached(this, TEXT("tractor_idle"), Body))
	{
		UBuzAudioLibrary::RefreshLoop(this, Burst, TEXT("tractor_idle"), 1.f, 0.15f);
		Burst->bAutoDestroy = true;
		TWeakObjectPtr<UAudioComponent> WeakBurst(Burst);
		FTimerHandle Handle;
		GetWorldTimerManager().SetTimer(Handle, [WeakBurst]()
		{
			if (WeakBurst.IsValid())
			{
				WeakBurst->FadeOut(0.5f, 0.f);
			}
		}, 0.55f, false);
	}
}

void ABuzVehicleRepair::StartFinale()
{
	if (EngineLoop)
	{
		EngineLoop->FadeOut(1.f, 0.f);
		EngineLoop = nullptr;
	}
	// the film has its own tractor; the workshop one stays behind out of sight
	SetActorHiddenInGame(true);
	if (ABuzCinematicDirector* Director = ABuzCinematicDirector::Find(this))
	{
		Director->PlayCinematic(FinaleCinematic);
	}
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
	if (IsComplete())
	{
		if (bRunning)
		{
			return;
		}
		// the engine catches: it keeps running until the film takes over
		bRunning = true;
		HoldElapsed = 0.f;
		UBuzAudioLibrary::PlayCue(this, TEXT("metal_heavy"), GetActorLocation(), 0.7f);
		EngineLoop = UBuzAudioLibrary::StartLoopAttached(this, TEXT("tractor_idle"), Body);
		UBuzAudioLibrary::RefreshLoop(this, EngineLoop, TEXT("tractor_idle"), 1.f, 0.4f);
		if (Character && Character->GetNarration())
		{
			Character->GetNarration()->QueueLine(TEXT("Final_Start_2"), false);
		}
		GetWorldTimerManager().SetTimer(FinaleTimer, this, &ABuzVehicleRepair::StartFinale, FMath::Max(CinematicDelay, 0.1f), false);
		return;
	}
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
