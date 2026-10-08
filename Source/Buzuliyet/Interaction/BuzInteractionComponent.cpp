#include "Interaction/BuzInteractionComponent.h"

#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Interaction/BuzInteractable.h"
#include "Survival/BuzSurvivalSettings.h"

UBuzInteractionComponent::UBuzInteractionComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UBuzInteractionComponent::Initialize(UBuzSurvivalSettings* InSettings)
{
	Settings = InSettings ? InSettings : NewObject<UBuzSurvivalSettings>(this);
}

void UBuzInteractionComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	UpdateFocus();

	if (!bHolding)
	{
		return;
	}

	AActor* Focus = FocusedActor.Get();
	if (!Focus)
	{
		ResetHold();
		return;
	}

	HoldTime += DeltaTime;
	HoldProgress = HoldDuration > 0.f ? FMath::Clamp(HoldTime / HoldDuration, 0.f, 1.f) : 1.f;
	if (HoldProgress >= 1.f)
	{
		ExecuteInteraction();
		// Require a fresh key press for the next interaction.
		ResetHold();
	}
}

void UBuzInteractionComponent::UpdateFocus()
{
	AActor* NewFocus = nullptr;

	const APawn* Pawn = Cast<APawn>(GetOwner());
	const APlayerController* PC = Pawn ? Cast<APlayerController>(Pawn->GetController()) : nullptr;
	if (PC && GetWorld() && Settings)
	{
		FVector ViewLocation;
		FRotator ViewRotation;
		PC->GetPlayerViewPoint(ViewLocation, ViewRotation);

		FHitResult Hit;
		FCollisionQueryParams Params(SCENE_QUERY_STAT(BuzInteract), false, GetOwner());
		const FVector End = ViewLocation + ViewRotation.Vector() * Settings->InteractionRange;
		if (GetWorld()->LineTraceSingleByChannel(Hit, ViewLocation, End, ECC_Visibility, Params))
		{
			AActor* HitActor = Hit.GetActor();
			if (HitActor && HitActor->Implements<UBuzInteractable>()
				&& (IBuzInteractable::Execute_CanInteract(HitActor, GetOwner()) || IBuzInteractable::Execute_CanSecondaryInteract(HitActor, GetOwner())))
			{
				NewFocus = HitActor;
			}
		}
	}

	if (NewFocus != FocusedActor.Get())
	{
		SetFocus(NewFocus);
	}
}

void UBuzInteractionComponent::SetFocus(AActor* NewFocus)
{
	FocusedActor = NewFocus;
	// Looking away cancels a hold in progress.
	ResetHold();
	OnFocusChanged.Broadcast(NewFocus);
}

FText UBuzInteractionComponent::GetFocusLabel() const
{
	AActor* Focus = FocusedActor.Get();
	return (Focus && IBuzInteractable::Execute_CanInteract(Focus, GetOwner())) ? IBuzInteractable::Execute_GetInteractionLabel(Focus, GetOwner()) : FText::GetEmpty();
}

FText UBuzInteractionComponent::GetSecondaryFocusLabel() const
{
	AActor* Focus = FocusedActor.Get();
	return (Focus && IBuzInteractable::Execute_CanSecondaryInteract(Focus, GetOwner())) ? IBuzInteractable::Execute_GetSecondaryLabel(Focus, GetOwner()) : FText::GetEmpty();
}

void UBuzInteractionComponent::BeginSecondaryInteract()
{
	AActor* Focus = FocusedActor.Get();
	if (Focus && IBuzInteractable::Execute_CanSecondaryInteract(Focus, GetOwner()))
	{
		IBuzInteractable::Execute_SecondaryInteract(Focus, GetOwner());
		OnInteracted.Broadcast();
	}
}

void UBuzInteractionComponent::BeginInteract()
{
	AActor* Focus = FocusedActor.Get();
	if (!Focus || !IBuzInteractable::Execute_CanInteract(Focus, GetOwner()))
	{
		return;
	}

	const float Duration = IBuzInteractable::Execute_GetHoldDuration(Focus, GetOwner());
	if (Duration <= 0.f)
	{
		ExecuteInteraction();
		return;
	}

	bHolding = true;
	HoldTime = 0.f;
	HoldProgress = 0.f;
	HoldDuration = Duration;
}

void UBuzInteractionComponent::EndInteract()
{
	ResetHold();
}

void UBuzInteractionComponent::ResetHold()
{
	bHolding = false;
	HoldTime = 0.f;
	HoldProgress = 0.f;
	HoldDuration = 0.f;
}

void UBuzInteractionComponent::ExecuteInteraction()
{
	if (AActor* Focus = FocusedActor.Get())
	{
		IBuzInteractable::Execute_Interact(Focus, GetOwner());
		OnInteracted.Broadcast();
	}
}
