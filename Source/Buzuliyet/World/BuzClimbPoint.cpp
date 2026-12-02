#include "World/BuzClimbPoint.h"

#include "Audio/BuzAudioLibrary.h"
#include "Components/BoxComponent.h"
#include "Core/BuzuliyetCharacter.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "UI/BuzText.h"

ABuzClimbPoint::ABuzClimbPoint()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;

	Target = CreateDefaultSubobject<UBoxComponent>(TEXT("Target"));
	RootComponent = Target;
	Target->SetBoxExtent(FVector(40.f, 40.f, 120.f));
	// the interaction ray has to hit it; it must not block the player (the ladder prop carries its own collision)
	Target->SetCollisionProfileName(TEXT("BlockAll"));
}

bool ABuzClimbPoint::CanInteract_Implementation(AActor* Interactor) const
{
	return !bClimbing;
}

FText ABuzClimbPoint::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	return BuzText::Get(TEXT("Interact_Climb"));
}

void ABuzClimbPoint::Interact_Implementation(AActor* Interactor)
{
	ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	if (!Character || bClimbing)
	{
		return;
	}
	Climber = Character;
	Start = Character->GetActorLocation();
	Elapsed = 0.f;
	bClimbing = true;
	if (APlayerController* PC = Cast<APlayerController>(Character->GetController()))
	{
		PC->SetIgnoreMoveInput(true);
	}
	if (UCharacterMovementComponent* Movement = Character->GetCharacterMovement())
	{
		Movement->StopMovementImmediately();
		Movement->DisableMovement();
	}
	SetActorTickEnabled(true);
}

void ABuzClimbPoint::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	ABuzuliyetCharacter* Character = Climber.Get();
	if (!bClimbing || !Character)
	{
		Finish();
		return;
	}
	Elapsed += DeltaSeconds;
	const float Alpha = FMath::Clamp(Elapsed / ClimbSeconds, 0.f, 1.f);
	// a rung every few tenths of a second while going straight up
	if (Alpha < 0.66f && FMath::Fmod(Elapsed, 0.42f) < DeltaSeconds)
	{
		UBuzAudioLibrary::PlayCue2D(this, TEXT("step_ladder"), 0.9f);
	}
	const float Eased = FMath::InterpEaseInOut(0.f, 1.f, Alpha, 2.f);
	// straight up first, then over onto the destination: the horizontal move happens in the last third
	const float Horizontal = FMath::Clamp((Alpha - 0.66f) / 0.34f, 0.f, 1.f);
	FVector Position;
	Position.X = FMath::Lerp(Start.X, DestinationWorld.X, FMath::InterpEaseInOut(0.f, 1.f, Horizontal, 2.f));
	Position.Y = FMath::Lerp(Start.Y, DestinationWorld.Y, FMath::InterpEaseInOut(0.f, 1.f, Horizontal, 2.f));
	Position.Z = FMath::Lerp(Start.Z, DestinationWorld.Z, Eased);
	Character->SetActorLocation(Position, false, nullptr, ETeleportType::TeleportPhysics);
	if (Alpha >= 1.f)
	{
		Finish();
	}
}

void ABuzClimbPoint::Finish()
{
	if (ABuzuliyetCharacter* Character = Climber.Get())
	{
		Character->SetActorLocation(DestinationWorld, false, nullptr, ETeleportType::TeleportPhysics);
		if (UCharacterMovementComponent* Movement = Character->GetCharacterMovement())
		{
			Movement->StopMovementImmediately();
			Movement->SetMovementMode(MOVE_Falling);
		}
		if (APlayerController* PC = Cast<APlayerController>(Character->GetController()))
		{
			PC->SetIgnoreMoveInput(false);
		}
	}
	bClimbing = false;
	Climber.Reset();
	SetActorTickEnabled(false);
}
