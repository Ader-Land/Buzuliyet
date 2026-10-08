#include "Survival/BuzIndoorVolume.h"

#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "EngineUtils.h"
#include "Survival/BuzVitalsComponent.h"

ABuzIndoorVolume::ABuzIndoorVolume()
{
	PrimaryActorTick.bCanEverTick = false;

	Box = CreateDefaultSubobject<UBoxComponent>(TEXT("Box"));
	Box->SetBoxExtent(FVector(200.f, 200.f, 125.f));
	// Trigger-only: ignore everything (including Visibility traces) except overlapping pawns.
	Box->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	Box->SetCollisionResponseToAllChannels(ECR_Ignore);
	Box->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
	Box->SetGenerateOverlapEvents(true);
	Box->SetHiddenInGame(true);
	RootComponent = Box;
}

bool ABuzIndoorVolume::IsPointSheltered(const UWorld* World, const FVector& Point, bool bIndoorOnly)
{
	if (!World)
	{
		return false;
	}
	for (TActorIterator<ABuzIndoorVolume> It(World); It; ++It)
	{
		if (bIndoorOnly && !It->bAffectsPlayerHeat)
		{
			continue;
		}
		const FVector Local = It->Box->GetComponentTransform().InverseTransformPosition(Point);
		if (FMath::Abs(Local.X) <= It->Box->GetUnscaledBoxExtent().X
			&& FMath::Abs(Local.Y) <= It->Box->GetUnscaledBoxExtent().Y
			&& FMath::Abs(Local.Z) <= It->Box->GetUnscaledBoxExtent().Z)
		{
			return true;
		}
	}
	return false;
}

void ABuzIndoorVolume::BeginPlay()
{
	Super::BeginPlay();
	Box->OnComponentBeginOverlap.AddDynamic(this, &ABuzIndoorVolume::OnBeginOverlap);
	Box->OnComponentEndOverlap.AddDynamic(this, &ABuzIndoorVolume::OnEndOverlap);

	// A player that starts inside the volume gets no begin-overlap event.
	TArray<UPrimitiveComponent*> Overlapping;
	Box->GetOverlappingComponents(Overlapping);
	for (UPrimitiveComponent* Comp : Overlapping)
	{
		OnBeginOverlap(Box, Comp ? Comp->GetOwner() : nullptr, Comp, 0, false, FHitResult());
	}
}

void ABuzIndoorVolume::OnBeginOverlap(UPrimitiveComponent*, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32, bool, const FHitResult&)
{
	if (bAffectsPlayerHeat && OtherActor && Cast<UCapsuleComponent>(OtherComp))
	{
		if (UBuzVitalsComponent* Vitals = OtherActor->FindComponentByClass<UBuzVitalsComponent>())
		{
			bool bAlreadyIn = false;
			Occupants.Add(Vitals, &bAlreadyIn);
			if (!bAlreadyIn)
			{
				Vitals->AddIndoorOverlap();
			}
		}
	}
}

void ABuzIndoorVolume::OnEndOverlap(UPrimitiveComponent*, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32)
{
	if (bAffectsPlayerHeat && OtherActor && Cast<UCapsuleComponent>(OtherComp))
	{
		if (UBuzVitalsComponent* Vitals = OtherActor->FindComponentByClass<UBuzVitalsComponent>())
		{
			if (Occupants.Remove(Vitals) > 0)
			{
				Vitals->RemoveIndoorOverlap();
			}
		}
	}
}
