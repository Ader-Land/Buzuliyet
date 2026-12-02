#include "World/BuzGarageDoor.h"

#include "Components/StaticMeshComponent.h"
#include "Core/BuzuliyetCharacter.h"
#include "Engine/StaticMesh.h"
#include "Narration/BuzNarrationComponent.h"
#include "UI/BuzText.h"

namespace
{
	const TCHAR* GarageDoorPath = TEXT("/Game/Buzuliyet/Environment/Props/SM_P_GarageDoor.SM_P_GarageDoor");
	const TCHAR* GarageIcePath = TEXT("/Game/Buzuliyet/Environment/Props/SM_P_GarageIce.SM_P_GarageIce");
}

ABuzGarageDoor::ABuzGarageDoor()
{
	PrimaryActorTick.bCanEverTick = false;

	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Panel = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Panel"));
	Panel->SetupAttachment(RootComponent);
	Panel->SetCollisionProfileName(TEXT("BlockAll"));
	Ice = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Ice"));
	Ice->SetupAttachment(RootComponent);
	Ice->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Ice->SetCastShadow(false);
}

void ABuzGarageDoor::LoadMeshes()
{
	if (!Panel->GetStaticMesh())
	{
		Panel->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, GarageDoorPath, nullptr, LOAD_NoWarn));
	}
	if (!Ice->GetStaticMesh())
	{
		Ice->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, GarageIcePath, nullptr, LOAD_NoWarn));
	}
	// the ice only belongs on the door that can be opened (it is the one that is frozen shut), and only while it is shut
	Ice->SetVisibility(true);
}

void ABuzGarageDoor::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	LoadMeshes();
	ApplyState();
}

void ABuzGarageDoor::BeginPlay()
{
	Super::BeginPlay();
	LoadMeshes();
	ApplyState();
}

void ABuzGarageDoor::ApplyState()
{
	Panel->SetRelativeLocation(FVector(0.f, 0.f, Lift * LiftHeight));
	// the ice cracks off as soon as the door starts to move; a clear passage once it is high enough
	Ice->SetVisibility(Lift < 0.02f);
	Panel->SetCollisionEnabled(Lift > 0.55f ? ECollisionEnabled::NoCollision : ECollisionEnabled::QueryAndPhysics);
}

void ABuzGarageDoor::SetLift(float NewLift)
{
	Lift = FMath::Clamp(NewLift, 0.f, 1.f);
	ApplyState();
}

bool ABuzGarageDoor::IsOutside(const AActor* Actor) const
{
	// the mesh faces +X: the outside is where the actor is in front of the door
	return Actor && FVector::DotProduct(GetActorForwardVector(), Actor->GetActorLocation() - GetActorLocation()) > 0.f;
}

bool ABuzGarageDoor::CanInteract_Implementation(AActor* Interactor) const
{
	// only the outside of a shut door answers (inside the chain is the way); the second door is frozen just the same
	return Lift < 0.02f && IsOutside(Interactor);
}

FText ABuzGarageDoor::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	return BuzText::Get(TEXT("DoorFrozen"));
}

void ABuzGarageDoor::Interact_Implementation(AActor* Interactor)
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	UBuzNarrationComponent* Narration = Character ? Character->GetNarration() : nullptr;
	if (Narration && !FrozenLine.IsNone() && !Narration->IsSpeaking())
	{
		Narration->QueueLine(FrozenLine, false);
	}
}

void ABuzGarageDoor::SerializeSaveState(FArchive& Ar)
{
	Ar << Lift;
	if (Ar.IsLoading())
	{
		LoadMeshes();
		ApplyState();
	}
}
