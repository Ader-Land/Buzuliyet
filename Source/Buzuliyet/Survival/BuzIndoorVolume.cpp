#include "Survival/BuzIndoorVolume.h"

#include "Components/BoxComponent.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"

ABuzIndoorVolume::ABuzIndoorVolume()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickInterval = 0.1f;

	Box = CreateDefaultSubobject<UBoxComponent>(TEXT("Box"));
	Box->SetBoxExtent(FVector(200.f, 200.f, 125.f));
	// Pure trigger shape for the editor: it must never block traces or movement.
	Box->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Box->SetHiddenInGame(true);
	RootComponent = Box;
}

bool ABuzIndoorVolume::Contains(const FVector& Point) const
{
	const FVector Local = Box->GetComponentTransform().InverseTransformPosition(Point);
	const FVector Extent = Box->GetUnscaledBoxExtent();
	return FMath::Abs(Local.X) <= Extent.X && FMath::Abs(Local.Y) <= Extent.Y && FMath::Abs(Local.Z) <= Extent.Z;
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
		if (It->Contains(Point))
		{
			return true;
		}
	}
	return false;
}

void ABuzIndoorVolume::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (!bAffectsPlayerHeat)
	{
		return;
	}

	const APawn* Pawn = UGameplayStatics::GetPlayerPawn(this, 0);
	UBuzVitalsComponent* Vitals = Pawn ? Pawn->FindComponentByClass<UBuzVitalsComponent>() : nullptr;
	if (!Vitals)
	{
		return;
	}

	const bool bInside = Contains(Pawn->GetActorLocation());
	const bool bTracked = Occupants.Contains(Vitals);
	if (bInside && !bTracked)
	{
		Occupants.Add(Vitals);
		Vitals->AddIndoorOverlap();
	}
	else if (!bInside && bTracked)
	{
		Occupants.Remove(Vitals);
		Vitals->RemoveIndoorOverlap();
	}
}

void ABuzIndoorVolume::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	// Release anyone still counted as inside so the indoor count never leaks.
	for (const TWeakObjectPtr<UBuzVitalsComponent>& Vitals : Occupants)
	{
		if (UBuzVitalsComponent* V = Vitals.Get())
		{
			V->RemoveIndoorOverlap();
		}
	}
	Occupants.Reset();
	Super::EndPlay(EndPlayReason);
}
