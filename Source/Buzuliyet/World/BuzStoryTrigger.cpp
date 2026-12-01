#include "World/BuzStoryTrigger.h"

#include "Core/BuzuliyetCharacter.h"
#include "Core/BuzuliyetGameState.h"
#include "Kismet/GameplayStatics.h"
#include "Narration/BuzNarrationComponent.h"

ABuzStoryTrigger::ABuzStoryTrigger()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickInterval = 0.25f;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

void ABuzStoryTrigger::BeginPlay()
{
	Super::BeginPlay();
	SetActorTickEnabled(!bFired);
}

void ABuzStoryTrigger::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (bFired)
	{
		SetActorTickEnabled(false);
		return;
	}
	ABuzuliyetGameState* GameState = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr;
	const ABuzuliyetCharacter* Player = Cast<ABuzuliyetCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!GameState || !Player || (!RequiredFlag.IsNone() && !GameState->HasStoryFlag(RequiredFlag)))
	{
		return;
	}
	const FVector D = GetActorTransform().InverseTransformPosition(Player->GetActorLocation()).GetAbs();
	if (D.X > Extent.X || D.Y > Extent.Y || D.Z > Extent.Z)
	{
		return;
	}
	bFired = true;
	SetActorTickEnabled(false);
	if (!SetFlag.IsNone())
	{
		GameState->SetStoryFlag(SetFlag);
	}
	if (Lines.Num() > 0)
	{
		if (UBuzNarrationComponent* Narration = Player->GetNarration())
		{
			Narration->QueueLines(Lines, true);
		}
	}
}

void ABuzStoryTrigger::SerializeSaveState(FArchive& Ar)
{
	Ar << bFired;
	if (Ar.IsLoading())
	{
		SetActorTickEnabled(!bFired);
	}
}
