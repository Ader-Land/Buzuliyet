#include "Interaction/BuzInteractionComponent.h"

#include "Core/BuzFPArmsComponent.h"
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
		CancelHold();
		return;
	}

	HoldTime += DeltaTime;
	const float Done = HoldDuration > 0.f ? FMath::Clamp(HoldTime / HoldDuration, 0.f, 1.f) : 1.f;
	HoldProgress = HoldResume + (1.f - HoldResume) * Done;
	IBuzInteractable::Execute_OnHoldTick(Focus, GetOwner(), DeltaTime);
	if (Done >= 1.f)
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
	CancelHold();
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

	// the hands start with the key press: a hold (lighting, pouring) is acted out while the key is held
	UBuzFPArmsComponent::PlayOn(GetOwner(), IBuzInteractable::Execute_GetArmsRequest(Focus, GetOwner()));

	const float Duration = IBuzInteractable::Execute_GetHoldDuration(Focus, GetOwner());
	if (Duration <= 0.f)
	{
		ExecuteInteraction();
		return;
	}

	bHolding = true;
	HoldTime = 0.f;
	HoldResume = FMath::Clamp(IBuzInteractable::Execute_GetHoldResumeFraction(Focus, GetOwner()), 0.f, 0.99f);
	HoldProgress = HoldResume;
	HoldDuration = Duration;
	HoldTarget = Focus;
}

void UBuzInteractionComponent::EndInteract()
{
	CancelHold();
}

void UBuzInteractionComponent::CancelHold()
{
	if (bHolding)
	{
		if (AActor* Target = HoldTarget.Get())
		{
			IBuzInteractable::Execute_OnHoldCancelled(Target, GetOwner());
		}
		// a hold let go early: the hands drop the action they started
		if (UBuzFPArmsComponent* FPArms = GetOwner() ? GetOwner()->FindComponentByClass<UBuzFPArmsComponent>() : nullptr)
		{
			FPArms->StopAction();
		}
	}
	ResetHold();
}

void UBuzInteractionComponent::ResetHold()
{
	bHolding = false;
	HoldTime = 0.f;
	HoldProgress = 0.f;
	HoldDuration = 0.f;
	HoldResume = 0.f;
	HoldTarget.Reset();
}

void UBuzInteractionComponent::ExecuteInteraction()
{
	if (AActor* Focus = FocusedActor.Get())
	{
		IBuzInteractable::Execute_Interact(Focus, GetOwner());
		OnInteracted.Broadcast();
	}
}
