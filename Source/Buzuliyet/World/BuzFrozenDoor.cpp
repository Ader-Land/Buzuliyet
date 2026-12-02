#include "World/BuzFrozenDoor.h"

#include "Audio/BuzAudioLibrary.h"
#include "Components/StaticMeshComponent.h"
#include "Core/BuzuliyetCharacter.h"
#include "Core/BuzuliyetGameState.h"
#include "Kismet/GameplayStatics.h"
#include "Survival/BuzFireSource.h"
#include "EngineUtils.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "Narration/BuzNarrationComponent.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"
#include "TimerManager.h"
#include "UI/BuzText.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	// Local cm in the door's frame: the leaf extends along +X from the hinge, the latch edge is near x = 88.
	const FVector EdgeLocation(86.f, 0.f, 104.f);
	const FVector SillLocation(45.f, 0.f, 6.f);
	// Scale that turns the 1 m engine cube into each strip; the modelled meshes are already that size (scale 1).
	const FVector CubeEdgeScale(0.12f, 0.15f, 2.08f);
	const FVector CubeSillScale(0.9f, 0.15f, 0.12f);
	const TCHAR* EdgeMeshPath = TEXT("/Game/Buzuliyet/Environment/Barriers/SM_DoorIce_Edge.SM_DoorIce_Edge");
	const TCHAR* SillMeshPath = TEXT("/Game/Buzuliyet/Environment/Barriers/SM_DoorIce_Sill.SM_DoorIce_Sill");
	const TCHAR* IceMaterialPath = TEXT("/Game/Buzuliyet/Environment/M_Ice.M_Ice");
}

ABuzFrozenDoor::ABuzFrozenDoor()
{
	// The base class only ticks while the leaf turns; the melt turns it on by itself.
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeFinder(TEXT("/Engine/BasicShapes/Cube.Cube"));

	IceEdge = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("IceEdge"));
	IceEdge->SetupAttachment(RootComponent);
	IceSill = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("IceSill"));
	IceSill->SetupAttachment(RootComponent);
	for (UStaticMeshComponent* Ice : { IceEdge.Get(), IceSill.Get() })
	{
		if (CubeFinder.Succeeded())
		{
			Ice->SetStaticMesh(CubeFinder.Object);
		}
		Ice->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Ice->SetCastShadow(false);
	}
	IceEdge->SetRelativeLocation(EdgeLocation);
	IceEdge->SetRelativeScale3D(CubeEdgeScale);
	IceSill->SetRelativeLocation(SillLocation);
	IceSill->SetRelativeScale3D(CubeSillScale);
}

void ABuzFrozenDoor::UseIceMeshes()
{
	// Loaded here rather than in the constructor so a door placed before the meshes existed still picks them up.
	UStaticMesh* EdgeMesh = LoadObject<UStaticMesh>(nullptr, EdgeMeshPath, nullptr, LOAD_NoWarn);
	UStaticMesh* SillMesh = LoadObject<UStaticMesh>(nullptr, SillMeshPath, nullptr, LOAD_NoWarn);
	EdgeBaseScale = CubeEdgeScale;
	SillBaseScale = CubeSillScale;
	if (EdgeMesh)
	{
		IceEdge->SetStaticMesh(EdgeMesh);
		EdgeBaseScale = FVector::OneVector;
	}
	if (SillMesh)
	{
		IceSill->SetStaticMesh(SillMesh);
		SillBaseScale = FVector::OneVector;
	}
	// the modelled strips carry their own rime material (MI_DoorIce); only the gray-box cubes need the ice material
	if (UMaterialInterface* IceMaterial = LoadObject<UMaterialInterface>(nullptr, IceMaterialPath, nullptr, LOAD_NoWarn))
	{
		if (!EdgeMesh)
		{
			IceEdge->SetMaterial(0, IceMaterial);
		}
		if (!SillMesh)
		{
			IceSill->SetMaterial(0, IceMaterial);
		}
	}
}

void ABuzFrozenDoor::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	UseIceMeshes();
	ApplyIceScale(bFrozen ? 1.f : 0.f);
}

void ABuzFrozenDoor::BeginPlay()
{
	Super::BeginPlay();

	UseIceMeshes();
	ApplyIceScale(bFrozen ? 1.f : 0.f);
	// A frozen door stays shut whatever the base class thinks.
	if (bFrozen)
	{
		SetLocked(true);
		if (bHeatThaw)
		{
			ApplyIceScale(1.f - HeatProgress);
			GetWorldTimerManager().SetTimer(HeatTimer, this, &ABuzFrozenDoor::PollHeat, 0.25f, true);
		}
	}
}

void ABuzFrozenDoor::PollHeat()
{
	if (!bFrozen || !bHeatThaw)
	{
		GetWorldTimerManager().ClearTimer(HeatTimer);
		return;
	}
	// a position query every quarter second, not an overlap (CLAUDE.md)
	bool bHeated = false;
	for (TActorIterator<ABuzFireSource> It(GetWorld()); It; ++It)
	{
		if (It->IsBurning() && FVector::Dist(It->GetActorLocation(), GetActorLocation()) <= ThawRadius)
		{
			bHeated = true;
			break;
		}
	}
	const float Step = 0.25f / HeatThawSeconds;
	HeatProgress = FMath::Clamp(HeatProgress + (bHeated ? Step : -Step * HeatLossRatio), 0.f, 1.f);
	ApplyIceScale(1.f - HeatProgress);
	if (HeatProgress >= 1.f)
	{
		GetWorldTimerManager().ClearTimer(HeatTimer);
		Thawer = UGameplayStatics::GetPlayerPawn(this, 0);
		FinishThaw();
	}
}

bool ABuzFrozenDoor::HasCarried(AActor* Interactor, const UBuzItemDefinition* Item) const
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	return Item && Character && Character->GetInventory() && Character->GetInventory()->CountOf(Item) > 0;
}

void ABuzFrozenDoor::Say(AActor* Interactor, FName Line)
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	UBuzNarrationComponent* Narration = Character ? Character->GetNarration() : nullptr;
	// Never stack the same complaint while one is still on screen.
	if (Narration && !Line.IsNone() && !Narration->IsSpeaking())
	{
		Narration->QueueLine(Line, false);
	}
}

bool ABuzFrozenDoor::CanInteract_Implementation(AActor* Interactor) const
{
	return !bMelting;
}

FText ABuzFrozenDoor::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	if (!bFrozen)
	{
		return Super::GetInteractionLabel_Implementation(Interactor);
	}
	if (!bHeatThaw && HasCarried(Interactor, ThawItem) && (!RequiredItem || HasCarried(Interactor, RequiredItem)))
	{
		return BuzText::Get(TEXT("DoorThaw"));
	}
	return BuzText::Get(TEXT("DoorFrozen"));
}

float ABuzFrozenDoor::GetHoldDuration_Implementation(AActor* Interactor) const
{
	if (bFrozen && !bHeatThaw && HasCarried(Interactor, ThawItem) && (!RequiredItem || HasCarried(Interactor, RequiredItem)))
	{
		return ThawHoldSeconds;
	}
	return 0.f;
}

FBuzArmsRequest ABuzFrozenDoor::GetArmsRequest_Implementation(AActor* Interactor) const
{
	const bool bCanPour = bFrozen && !bHeatThaw && !bMelting && ThawItem && HasCarried(Interactor, ThawItem) && (!RequiredItem || HasCarried(Interactor, RequiredItem));
	return bCanPour ? FBuzArmsRequest(EBuzArmsAction::Pour, ThawItem->WorldMesh.Get()) : FBuzArmsRequest();
}

void ABuzFrozenDoor::Interact_Implementation(AActor* Interactor)
{
	if (!bFrozen)
	{
		Super::Interact_Implementation(Interactor);
		return;
	}
	if (bMelting)
	{
		return;
	}
	if (bHeatThaw)
	{
		// hot water is not enough here; the inner voice says so and nothing else
		Say(Interactor, StuckLine);
		return;
	}
	if (RequiredItem && !HasCarried(Interactor, RequiredItem))
	{
		Say(Interactor, MissingItemLine);
		return;
	}
	if (!HasCarried(Interactor, ThawItem))
	{
		Say(Interactor, StuckLine);
		return;
	}

	// Pour the water: the cup is used up and comes back empty.
	if (ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor))
	{
		UBuzInventoryComponent* Inventory = Character->GetInventory();
		Inventory->RemoveItem(ThawItem, 1);
		if (ThawItem->ReplacementOnUse)
		{
			Inventory->AddItem(ThawItem->ReplacementOnUse, 1);
		}
	}
	Thawer = Interactor;
	bMelting = true;
	MeltTimer = 0.f;
	SetActorTickEnabled(true);
}

void ABuzFrozenDoor::ApplyIceScale(float Alpha)
{
	const float A = FMath::Clamp(Alpha, 0.f, 1.f);
	IceEdge->SetVisibility(A > 0.01f);
	IceSill->SetVisibility(A > 0.01f);
	// Melts downwards and thins out.
	IceEdge->SetRelativeScale3D(FVector(EdgeBaseScale.X * (0.4f + 0.6f * A), EdgeBaseScale.Y * (0.5f + 0.5f * A), EdgeBaseScale.Z * A));
	IceEdge->SetRelativeLocation(FVector(EdgeLocation.X, EdgeLocation.Y, 6.f + (EdgeLocation.Z - 6.f) * A));
	IceSill->SetRelativeScale3D(FVector(SillBaseScale.X, SillBaseScale.Y * (0.4f + 0.6f * A), SillBaseScale.Z * FMath::Max(A, 0.05f)));
}

void ABuzFrozenDoor::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (bMelting)
	{
		SetActorTickEnabled(true);
		MeltTimer += DeltaSeconds;
		ApplyIceScale(1.f - MeltTimer / MeltSeconds);
		if (MeltTimer >= MeltSeconds)
		{
			FinishThaw();
		}
	}
}

void ABuzFrozenDoor::FinishThaw()
{
	bMelting = false;
	bFrozen = false;
	ApplyIceScale(0.f);
	UBuzAudioLibrary::PlayCue(this, TEXT("ice_smash"), GetActorLocation(), 0.6f);
	SetLocked(false);
	if (!FlagOnOpen.IsNone())
	{
		if (ABuzuliyetGameState* GameState = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr)
		{
			GameState->SetStoryFlag(FlagOnOpen);
		}
	}
	Open(Thawer.Get());
	if (LinesAfterOpen.Num() > 0)
	{
		GetWorldTimerManager().SetTimer(LinesTimer, this, &ABuzFrozenDoor::QueueAfterOpenLines, FMath::Max(LinesDelaySeconds, 0.1f), false);
	}
}

void ABuzFrozenDoor::QueueAfterOpenLines()
{
	if (const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Thawer.Get()))
	{
		if (UBuzNarrationComponent* Narration = Character->GetNarration())
		{
			Narration->QueueLines(LinesAfterOpen, true);
		}
	}
}

void ABuzFrozenDoor::SerializeSaveState(FArchive& Ar)
{
	Super::SerializeSaveState(Ar);
	bool bWasFrozen = bFrozen;
	float Progress = HeatProgress;
	Ar << bWasFrozen << Progress;
	if (Ar.IsLoading())
	{
		bFrozen = bWasFrozen;
		bMelting = false;
		HeatProgress = Progress;
		ApplyIceScale(bFrozen ? 1.f - (bHeatThaw ? HeatProgress : 0.f) : 0.f);
		SetLocked(bFrozen);
		if (bFrozen && bHeatThaw && !GetWorldTimerManager().IsTimerActive(HeatTimer))
		{
			GetWorldTimerManager().SetTimer(HeatTimer, this, &ABuzFrozenDoor::PollHeat, 0.25f, true);
		}
	}
}
