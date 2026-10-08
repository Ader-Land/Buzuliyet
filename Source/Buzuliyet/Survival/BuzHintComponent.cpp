#include "Survival/BuzHintComponent.h"

#include "Interaction/BuzInteractionComponent.h"
#include "Survival/BuzClothingComponent.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzSurvivalSettings.h"
#include "UI/BuzText.h"

UBuzHintComponent::UBuzHintComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UBuzHintComponent::Initialize(UBuzSurvivalSettings* InSettings)
{
	Settings = InSettings ? InSettings : NewObject<UBuzSurvivalSettings>(this);

	if (AActor* Owner = GetOwner())
	{
		if (UBuzInteractionComponent* Interaction = Owner->FindComponentByClass<UBuzInteractionComponent>())
		{
			Interaction->OnInteracted.AddDynamic(this, &UBuzHintComponent::HandleProgress);
		}
		if (UBuzInventoryComponent* Inventory = Owner->FindComponentByClass<UBuzInventoryComponent>())
		{
			Inventory->OnInventoryChanged.AddDynamic(this, &UBuzHintComponent::HandleProgress);
		}
		if (UBuzClothingComponent* Clothing = Owner->FindComponentByClass<UBuzClothingComponent>())
		{
			Clothing->OnClothingChanged.AddDynamic(this, &UBuzHintComponent::HandleProgress);
		}
	}
}

void UBuzHintComponent::HandleProgress()
{
	NotifyProgress();
}

void UBuzHintComponent::NotifyProgress()
{
	IdleSeconds = 0.f;
	RaisedLevel = 0;
	ActiveLevel = 0;
	DisplayRemaining = 0.f;
}

FText UBuzHintComponent::GetActiveHint() const
{
	if (DisplayRemaining <= 0.f || ActiveLevel == 0)
	{
		return FText::GetEmpty();
	}
	return BuzText::Get(ActiveLevel == 1 ? TEXT("Hint_1") : TEXT("Hint_2"));
}

void UBuzHintComponent::AdvanceIdleForTesting(float Seconds)
{
	IdleSeconds += Seconds;
}

void UBuzHintComponent::Raise(int32 Level)
{
	RaisedLevel = Level;
	ActiveLevel = Level;
	DisplayRemaining = Settings ? Settings->HintDisplaySeconds : 8.f;
}

void UBuzHintComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	if (!Settings)
	{
		return;
	}

	IdleSeconds += DeltaTime;
	DisplayRemaining = FMath::Max(0.f, DisplayRemaining - DeltaTime);

	if (RaisedLevel < 2 && IdleSeconds >= Settings->HintDelay2Seconds)
	{
		Raise(2);
	}
	else if (RaisedLevel < 1 && IdleSeconds >= Settings->HintDelay1Seconds)
	{
		Raise(1);
	}
}
