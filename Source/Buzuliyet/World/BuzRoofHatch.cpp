#include "World/BuzRoofHatch.h"

#include "Audio/BuzAudioLibrary.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/StaticMeshComponent.h"
#include "Core/BuzuliyetCharacter.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "TimerManager.h"
#include "UI/BuzText.h"

namespace
{
	const TCHAR* HatchPath = TEXT("/Game/Buzuliyet/Environment/Props/SM_P_RoofHatch.SM_P_RoofHatch");
}

ABuzRoofHatch::ABuzRoofHatch()
{
	PrimaryActorTick.bCanEverTick = false;
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	RootComponent = Mesh;
	Mesh->SetCollisionProfileName(TEXT("BlockAll"));
}

void ABuzRoofHatch::LoadMesh()
{
	if (!Mesh->GetStaticMesh())
	{
		Mesh->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, HatchPath, nullptr, LOAD_NoWarn));
	}
}

void ABuzRoofHatch::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	LoadMesh();
}

void ABuzRoofHatch::BeginPlay()
{
	Super::BeginPlay();
	LoadMesh();
}

bool ABuzRoofHatch::CanInteract_Implementation(AActor* Interactor) const
{
	return !Entering.IsValid();
}

FText ABuzRoofHatch::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	return BuzText::Get(TEXT("Interact_EnterHatch"));
}

void ABuzRoofHatch::Interact_Implementation(AActor* Interactor)
{
	ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	if (!Character || Entering.IsValid())
	{
		return;
	}
	Entering = Character;
	UBuzAudioLibrary::PlayCue(this, TEXT("metal_heavy"), GetActorLocation(), 0.7f);
	if (APlayerController* PC = Cast<APlayerController>(Character->GetController()))
	{
		PC->SetIgnoreMoveInput(true);
		if (PC->PlayerCameraManager)
		{
			PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, FadeSeconds, FLinearColor::Black, false, true);
		}
	}
	GetWorldTimerManager().SetTimer(FadeTimer, this, &ABuzRoofHatch::DropIn, FadeSeconds + 0.1f, false);
}

void ABuzRoofHatch::DropIn()
{
	ABuzuliyetCharacter* Character = Entering.Get();
	if (!Character)
	{
		return;
	}
	Character->SetActorLocation(InsideWorld, false, nullptr, ETeleportType::TeleportPhysics);
	if (UCharacterMovementComponent* Movement = Character->GetCharacterMovement())
	{
		Movement->StopMovementImmediately();
		Movement->SetMovementMode(MOVE_Falling);
	}
	if (APlayerController* PC = Cast<APlayerController>(Character->GetController()))
	{
		PC->SetControlRotation(FRotator(0.f, InsideYaw, 0.f));
		if (PC->PlayerCameraManager)
		{
			PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, FadeSeconds, FLinearColor::Black, false, false);
		}
		PC->SetIgnoreMoveInput(false);
	}
	Entering.Reset();
}
