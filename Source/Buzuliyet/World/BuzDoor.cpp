#include "World/BuzDoor.h"

#include "Audio/BuzAudioLibrary.h"
#include "Core/BuzuliyetCharacter.h"
#include "Narration/BuzNarrationComponent.h"

#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "UI/BuzText.h"

ABuzDoor::ABuzDoor()
{
	PrimaryActorTick.bCanEverTick = true;
	// Only ticks while the leaf is turning.
	PrimaryActorTick.bStartWithTickEnabled = false;

	USceneComponent* Hinge = CreateDefaultSubobject<USceneComponent>(TEXT("Hinge"));
	RootComponent = Hinge;
	Leaf = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Leaf"));
	Leaf->SetupAttachment(Hinge);
	Leaf->SetCollisionProfileName(TEXT("BlockAll"));
}

void ABuzDoor::BeginPlay()
{
	Super::BeginPlay();
	SwingSign = DefaultSwingSign >= 0.f ? 1.f : -1.f;
	SetOpenImmediately(bStartsOpen);
}

void ABuzDoor::SetOpenImmediately(bool bNewOpen)
{
	bOpen = bNewOpen;
	TargetYaw = bOpen ? OpenAngleDegrees * SwingSign : 0.f;
	Leaf->SetRelativeRotation(FRotator(0.f, TargetYaw, 0.f));
	SetActorTickEnabled(false);
}

void ABuzDoor::Open(AActor* FromActor)
{
	if (bOpen)
	{
		return;
	}
	if (FromActor)
	{
		// Swing away from the opener: the side is the sign of the opener's offset along the door's local Y.
		const FVector Local = GetActorTransform().InverseTransformPosition(FromActor->GetActorLocation());
		SwingSign = Local.Y >= 0.f ? -1.f : 1.f;
	}
	bOpen = true;
	TargetYaw = OpenAngleDegrees * SwingSign;
	SetActorTickEnabled(true);
	UBuzAudioLibrary::PlayCue(this, TEXT("door_open"), GetActorLocation());
}

void ABuzDoor::Close()
{
	if (!bOpen)
	{
		return;
	}
	bOpen = false;
	TargetYaw = 0.f;
	SetActorTickEnabled(true);
	UBuzAudioLibrary::PlayCue(this, TEXT("door_close"), GetActorLocation());
}

void ABuzDoor::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	const float Current = Leaf->GetRelativeRotation().Yaw;
	const float Next = FMath::FixedTurn(Current, TargetYaw, SwingSpeed * DeltaSeconds);
	Leaf->SetRelativeRotation(FRotator(0.f, Next, 0.f));
	if (FMath::IsNearlyEqual(Next, TargetYaw, 0.01f))
	{
		SetActorTickEnabled(false);
	}
}

bool ABuzDoor::CanInteract_Implementation(AActor* Interactor) const
{
	return true;
}

FText ABuzDoor::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	if (bLocked && !bOpen)
	{
		return BuzText::Get(TEXT("DoorLocked"));
	}
	return BuzText::Get(bOpen ? TEXT("DoorClose") : TEXT("DoorOpen"));
}

void ABuzDoor::Interact_Implementation(AActor* Interactor)
{
	if (bOpen)
	{
		Close();
	}
	else if (!bLocked)
	{
		Open(Interactor);
	}
	else if (!LockedLine.IsNone())
	{
		UBuzAudioLibrary::PlayCue(this, TEXT("door_locked"), GetActorLocation());
		const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
		UBuzNarrationComponent* Narration = Character ? Character->GetNarration() : nullptr;
		if (Narration && !Narration->IsSpeaking())
		{
			Narration->QueueLine(LockedLine, false);
		}
	}
}

void ABuzDoor::SerializeSaveState(FArchive& Ar)
{
	bool bWasOpen = bOpen;
	bool bWasLocked = bLocked;
	float SavedSign = SwingSign;
	Ar << bWasOpen;
	Ar << bWasLocked;
	Ar << SavedSign;
	if (Ar.IsLoading())
	{
		bLocked = bWasLocked;
		SwingSign = SavedSign;
		SetOpenImmediately(bWasOpen);
	}
}
