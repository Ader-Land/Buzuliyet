#include "Survival/BuzHintComponent.h"

#include "Core/BuzStoryFlags.h"
#include "Core/BuzuliyetGameState.h"
#include "Interaction/BuzInteractionComponent.h"
#include "Narration/BuzNarrationComponent.h"
#include "Survival/BuzClothingComponent.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzSurvivalSettings.h"
#include "Survival/BuzVitalsComponent.h"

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
}

void UBuzHintComponent::AdvanceIdleForTesting(float Seconds)
{
	IdleSeconds += Seconds;
}

FName UBuzHintComponent::GetPendingStep() const
{
	const AActor* Owner = GetOwner();
	const UBuzNarrationComponent* Narration = Owner ? Owner->FindComponentByClass<UBuzNarrationComponent>() : nullptr;
	const ABuzuliyetGameState* State = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr;
	if (!State)
	{
		return NAME_None;
	}
	auto Has = [State](FName Flag) { return State->HasStoryFlag(Flag); };

	// in story order; the order is also the twist protection: nothing about the family house or the way out is hinted before its turn
	// (Araz's own door counts as left once broadcast 2 played, which the door's opening sets off)
	if (!Narration || !Narration->HasPlayed(TEXT("Radio_B2_1")))
	{
		return TEXT("Home");
	}
	if (!Has(BuzStory::MarketOpened()))
	{
		return TEXT("Market");
	}
	if (!Has(BuzStory::FamilyDoorOpen()))
	{
		return TEXT("FamilyDoor");
	}
	if (!Has(BuzStory::MessageHeard()))
	{
		return TEXT("Message");
	}
	if (!Has(BuzStory::Midpoint()))
	{
		return TEXT("Leave");
	}
	if (!Has(BuzStory::PickaxeTaken()))
	{
		return TEXT("Pickaxe");
	}
	if (!Has(BuzStory::WorkshopRoadOpen()))
	{
		return TEXT("Dig");
	}
	if (Has(BuzStory::VehicleReady()))
	{
		return NAME_None;
	}
	// the three parts: first the overview, then whichever chain has not started (power for the battery, the workshop door for the blade)
	const bool bAnyPartProgress = Has(BuzStory::GeneratorOn()) || Has(BuzStory::BatteryCharged()) || Has(BuzStory::GarageOpen()) || Has(BuzStory::BladeAssembled());
	if (!bAnyPartProgress)
	{
		return TEXT("Parts");
	}
	if (!Has(BuzStory::GeneratorOn()) && !Has(BuzStory::BatteryCharged()))
	{
		return TEXT("Generator");
	}
	if (!Has(BuzStory::GarageOpen()) && !Has(BuzStory::BladeAssembled()))
	{
		return TEXT("Workshop");
	}
	return TEXT("Parts");
}

void UBuzHintComponent::Raise(int32 Level)
{
	const AActor* Owner = GetOwner();
	UBuzNarrationComponent* Narration = Owner ? Owner->FindComponentByClass<UBuzNarrationComponent>() : nullptr;
	const UBuzVitalsComponent* Vitals = Owner ? Owner->FindComponentByClass<UBuzVitalsComponent>() : nullptr;
	// never over another voice, a broadcast or a dead or paused game: try again on the next tick
	if (!Narration || Narration->IsSpeaking() || (Vitals && (Vitals->IsDead() || Vitals->bSimulationPaused)))
	{
		return;
	}
	RaisedLevel = Level;
	const FName Step = GetPendingStep();
	if (!Step.IsNone())
	{
		// repeatable on purpose: a player who is stuck again later hears it again
		Narration->QueueLine(*FString::Printf(TEXT("Hint_%s_%d"), *Step.ToString(), Level), false);
	}
}

void UBuzHintComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	if (!Settings)
	{
		return;
	}

	// a cinematic or sleep pauses the simulation: the time spent watching is not time spent stuck (the opening's 3 minutes used to
	// raise the first hint the moment play began)
	const UBuzVitalsComponent* Vitals = GetOwner() ? GetOwner()->FindComponentByClass<UBuzVitalsComponent>() : nullptr;
	if (Vitals && Vitals->bSimulationPaused)
	{
		return;
	}
	IdleSeconds += DeltaTime;

	if (RaisedLevel < 2 && IdleSeconds >= Settings->HintDelay2Seconds)
	{
		Raise(2);
	}
	else if (RaisedLevel < 1 && IdleSeconds >= Settings->HintDelay1Seconds)
	{
		Raise(1);
	}
}
