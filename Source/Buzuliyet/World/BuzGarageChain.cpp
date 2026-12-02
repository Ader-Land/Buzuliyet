#include "World/BuzGarageChain.h"

#include "Audio/BuzAudioLibrary.h"
#include "Components/StaticMeshComponent.h"
#include "Core/BuzStoryFlags.h"
#include "Core/BuzuliyetGameState.h"
#include "Engine/StaticMesh.h"
#include "UI/BuzText.h"
#include "World/BuzGarageDoor.h"

namespace
{
	const TCHAR* ChainPath = TEXT("/Game/Buzuliyet/Environment/Props/SM_P_Chain.SM_P_Chain");
	// how far the handle is pulled down over the whole job (cm)
	constexpr float HandleTravel = 60.f;
}

ABuzGarageChain::ABuzGarageChain()
{
	PrimaryActorTick.bCanEverTick = false;
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	RootComponent = Mesh;
	Mesh->SetCollisionProfileName(TEXT("BlockAll"));
}

void ABuzGarageChain::LoadMesh()
{
	if (!Mesh->GetStaticMesh())
	{
		Mesh->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, ChainPath, nullptr, LOAD_NoWarn));
	}
}

void ABuzGarageChain::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	LoadMesh();
}

void ABuzGarageChain::BeginPlay()
{
	Super::BeginPlay();
	LoadMesh();
	Apply();
}

void ABuzGarageChain::Apply()
{
	// the pull shortens the visible chain a little (the handle sinks as the door rises)
	Mesh->SetRelativeScale3D(FVector(1.f, 1.f, 1.f));
	if (Door)
	{
		Door->SetLift(Progress);
	}
}

bool ABuzGarageChain::CanInteract_Implementation(AActor* Interactor) const
{
	return Progress < 0.999f;
}

FText ABuzGarageChain::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	return BuzText::Get(TEXT("Interact_Chain"));
}

float ABuzGarageChain::GetHoldDuration_Implementation(AActor* Interactor) const
{
	// what is left of the pull, so a resumed hold finishes when the job does
	return FMath::Max(PullSeconds * (1.f - Progress), 0.1f);
}

float ABuzGarageChain::GetHoldResumeFraction_Implementation(AActor* Interactor) const
{
	return Progress;
}

void ABuzGarageChain::OnHoldTick_Implementation(AActor* Interactor, float DeltaSeconds)
{
	Progress = FMath::Min(Progress + DeltaSeconds / PullSeconds, 0.995f);
	Apply();
	// the chain rattles through the hold
	ChainSoundTimer -= DeltaSeconds;
	if (ChainSoundTimer <= 0.f)
	{
		ChainSoundTimer = 0.55f;
		UBuzAudioLibrary::PlayCue(this, TEXT("metal_clunk"), GetActorLocation(), 0.7f);
	}
}

void ABuzGarageChain::Interact_Implementation(AActor* Interactor)
{
	Progress = 1.f;
	Apply();
	UBuzAudioLibrary::PlayCue(this, TEXT("metal_heavy"), GetActorLocation());
	if (ABuzuliyetGameState* GameState = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr)
	{
		GameState->SetStoryFlag(BuzStory::GarageOpen());
	}
}

void ABuzGarageChain::SerializeSaveState(FArchive& Ar)
{
	Ar << Progress;
	if (Ar.IsLoading())
	{
		LoadMesh();
		Apply();
	}
}
