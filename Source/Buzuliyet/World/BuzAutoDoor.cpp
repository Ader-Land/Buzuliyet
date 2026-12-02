#include "World/BuzAutoDoor.h"

#include "Audio/BuzAudioLibrary.h"
#include "Components/StaticMeshComponent.h"
#include "Core/BuzuliyetCharacter.h"
#include "Core/BuzuliyetGameState.h"
#include "Engine/StaticMesh.h"
#include "Kismet/GameplayStatics.h"
#include "Narration/BuzNarrationComponent.h"
#include "UI/BuzText.h"

namespace
{
	const TCHAR* LeafPath = TEXT("/Game/Buzuliyet/Environment/Kit/SM_Kit_Door_90.SM_Kit_Door_90");
	// the kit leaf is 88 cm wide and 208 cm high (it extends along +X from its origin)
	constexpr float KitLeafWidth = 88.f;
	constexpr float KitLeafHeight = 208.f;
}

ABuzAutoDoor::ABuzAutoDoor()
{
	PrimaryActorTick.bCanEverTick = true;

	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	LeftLeaf = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("LeftLeaf"));
	LeftLeaf->SetupAttachment(RootComponent);
	LeftLeaf->SetCollisionProfileName(TEXT("BlockAll"));
	RightLeaf = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("RightLeaf"));
	RightLeaf->SetupAttachment(RootComponent);
	RightLeaf->SetCollisionProfileName(TEXT("BlockAll"));
}

void ABuzAutoDoor::LoadMeshes()
{
	if (!LeftLeaf->GetStaticMesh())
	{
		UStaticMesh* Leaf = LoadObject<UStaticMesh>(nullptr, LeafPath, nullptr, LOAD_NoWarn);
		LeftLeaf->SetStaticMesh(Leaf);
		RightLeaf->SetStaticMesh(Leaf);
	}
	// each leaf covers half the opening, slightly narrower so the pair never touches the frame
	const float LeafWidth = OpeningWidth * 0.5f - 4.f;
	const FVector Scale(LeafWidth / KitLeafWidth, 1.f, (240.f - 3.f) / KitLeafHeight);
	LeftLeaf->SetRelativeScale3D(Scale);
	RightLeaf->SetRelativeScale3D(Scale);
	// the right leaf is turned half a turn so it extends towards -X from its own origin
	RightLeaf->SetRelativeRotation(FRotator(0.f, 180.f, 0.f));
}

void ABuzAutoDoor::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	LoadMeshes();
	ApplyLeaves();
}

void ABuzAutoDoor::BeginPlay()
{
	Super::BeginPlay();
	LoadMeshes();
	ApplyLeaves();
}

bool ABuzAutoDoor::IsPowered() const
{
	if (PowerFlag.IsNone())
	{
		return true;
	}
	const ABuzuliyetGameState* GameState = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr;
	return GameState && GameState->HasStoryFlag(PowerFlag);
}

void ABuzAutoDoor::ApplyLeaves()
{
	// the leaves slide outwards into the wall by their own width; the left one starts at -half, the right one at +half
	const float Half = OpeningWidth * 0.5f;
	const float Slide = (Half - 2.f) * OpenAlpha;
	LeftLeaf->SetRelativeLocation(FVector(-Half + 2.f - Slide, 0.f, 0.f));
	RightLeaf->SetRelativeLocation(FVector(Half - 2.f + Slide, 0.f, 0.f));
	// open enough to walk through: stop blocking
	const ECollisionEnabled::Type Collision = OpenAlpha > 0.85f ? ECollisionEnabled::NoCollision : ECollisionEnabled::QueryAndPhysics;
	LeftLeaf->SetCollisionEnabled(Collision);
	RightLeaf->SetCollisionEnabled(Collision);
}

void ABuzAutoDoor::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	// a position query, not an overlap (CLAUDE.md)
	const APawn* Player = UGameplayStatics::GetPlayerPawn(this, 0);
	const bool bWantOpen = Player && IsPowered() && FVector::Dist(Player->GetActorLocation(), GetActorLocation() + FVector(0.f, 0.f, 100.f)) <= OpenDistance;
	const float Target = bWantOpen ? 1.f : 0.f;
	if (!FMath::IsNearlyEqual(OpenAlpha, Target))
	{
		if (!FMath::IsNearlyEqual(AnnouncedTarget, Target))
		{
			AnnouncedTarget = Target;
			UBuzAudioLibrary::PlayCue(this, TEXT("auto_door"), GetActorLocation() + FVector(0.f, 0.f, 100.f));
		}
		const float Speed = SlideSpeed / FMath::Max(OpeningWidth * 0.5f, 1.f);
		OpenAlpha = FMath::FInterpConstantTo(OpenAlpha, Target, DeltaSeconds, Speed);
		ApplyLeaves();
	}
}

bool ABuzAutoDoor::CanInteract_Implementation(AActor* Interactor) const
{
	// only the unpowered, shut door answers; once powered it opens by itself
	return !IsPowered() && OpenAlpha < 0.05f;
}

FText ABuzAutoDoor::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	return BuzText::Get(TEXT("DoorLocked"));
}

void ABuzAutoDoor::Interact_Implementation(AActor* Interactor)
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	UBuzNarrationComponent* Narration = Character ? Character->GetNarration() : nullptr;
	if (Narration && !NoPowerLine.IsNone() && !Narration->IsSpeaking())
	{
		Narration->QueueLine(NoPowerLine, false);
	}
}
