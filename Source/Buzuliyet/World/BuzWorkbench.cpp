#include "World/BuzWorkbench.h"

#include "Audio/BuzAudioLibrary.h"
#include "Components/BoxComponent.h"
#include "Core/BuzStoryFlags.h"
#include "Core/BuzuliyetCharacter.h"
#include "Core/BuzuliyetGameState.h"
#include "Narration/BuzNarrationComponent.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"
#include "UI/BuzText.h"

ABuzWorkbench::ABuzWorkbench()
{
	PrimaryActorTick.bCanEverTick = false;
	Target = CreateDefaultSubobject<UBoxComponent>(TEXT("Target"));
	RootComponent = Target;
	Target->SetBoxExtent(FVector(45.f, 100.f, 20.f));
	Target->SetCollisionProfileName(TEXT("BlockAll"));
}

bool ABuzWorkbench::HasCarried(AActor* Interactor, const UBuzItemDefinition* Item) const
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	return Item && Character && Character->GetInventory() && Character->GetInventory()->CountOf(Item) > 0;
}

bool ABuzWorkbench::CanInteract_Implementation(AActor* Interactor) const
{
	// only worth a prompt once the blade body is in hand, and only until the blade exists
	return HasCarried(Interactor, BladeBody);
}

FText ABuzWorkbench::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	return BuzText::Get(TEXT("Interact_Assemble"));
}

float ABuzWorkbench::GetHoldDuration_Implementation(AActor* Interactor) const
{
	return (HasCarried(Interactor, BladeBody) && HasCarried(Interactor, BladePin)) ? AssembleSeconds : 0.f;
}

FBuzArmsRequest ABuzWorkbench::GetArmsRequest_Implementation(AActor* Interactor) const
{
	if (BladeBody && HasCarried(Interactor, BladeBody) && HasCarried(Interactor, BladePin))
	{
		return FBuzArmsRequest(EBuzArmsAction::Place, BladeBody->WorldMesh.Get());
	}
	return FBuzArmsRequest();
}

void ABuzWorkbench::Interact_Implementation(AActor* Interactor)
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	if (!Character || !Character->GetInventory())
	{
		return;
	}
	if (!HasCarried(Interactor, BladePin))
	{
		UBuzNarrationComponent* Narration = Character->GetNarration();
		if (Narration && !MissingPinLine.IsNone() && !Narration->IsSpeaking())
		{
			Narration->QueueLine(MissingPinLine, false);
		}
		return;
	}
	if (!HasCarried(Interactor, BladeBody))
	{
		return;
	}
	UBuzInventoryComponent* Inventory = Character->GetInventory();
	// two slots become one, so the result always fits
	Inventory->RemoveItem(BladeBody, 1);
	Inventory->RemoveItem(BladePin, 1);
	Inventory->AddItem(Blade, 1);
	UBuzAudioLibrary::PlayCue(this, TEXT("metal_clunk"), GetActorLocation());
	if (ABuzuliyetGameState* GameState = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr)
	{
		GameState->SetStoryFlag(BuzStory::BladeAssembled());
	}
}
