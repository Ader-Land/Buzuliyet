#include "World/BuzIceBarrier.h"

#include "Audio/BuzAudioLibrary.h"
#include "Components/StaticMeshComponent.h"
#include "Core/BuzuliyetCharacter.h"
#include "Core/BuzuliyetGameState.h"
#include "Narration/BuzNarrationComponent.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"
#include "UI/BuzText.h"
#include "Engine/StaticMesh.h"
#include "UObject/ConstructorHelpers.h"

ABuzIceBarrier::ABuzIceBarrier()
{
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	RootComponent = Mesh;
	// Gray-box block until the real ice art exists.
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeFinder(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (CubeFinder.Succeeded())
	{
		Mesh->SetStaticMesh(CubeFinder.Object);
	}
	Mesh->SetCollisionProfileName(TEXT("BlockAll"));
}

void ABuzIceBarrier::BeginPlay()
{
	Super::BeginPlay();
	ApplyState();
}

void ABuzIceBarrier::Open()
{
	bOpen = true;
	ApplyState();
}

void ABuzIceBarrier::Close()
{
	bOpen = false;
	ApplyState();
}

void ABuzIceBarrier::ApplyState()
{
	Mesh->SetVisibility(!bOpen);
	Mesh->SetCollisionEnabled(bOpen ? ECollisionEnabled::NoCollision : ECollisionEnabled::QueryAndPhysics);
}

void ABuzIceBarrier::SerializeSaveState(FArchive& Ar)
{
	Ar << bOpen;
	if (Ar.IsLoading())
	{
		ApplyState();
	}
}

bool ABuzIceBarrier::HasTool(AActor* Interactor) const
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	return ToolItem && Character && Character->GetInventory() && Character->GetInventory()->CountOf(ToolItem) > 0;
}

bool ABuzIceBarrier::FlagReady() const
{
	if (RequiredFlag.IsNone())
	{
		return true;
	}
	const ABuzuliyetGameState* GameState = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr;
	return GameState && GameState->HasStoryFlag(RequiredFlag);
}

bool ABuzIceBarrier::CanInteract_Implementation(AActor* Interactor) const
{
	return bClearableWithTool && !bOpen;
}

FText ABuzIceBarrier::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	return BuzText::Get(TEXT("Interact_Dig"));
}

float ABuzIceBarrier::GetHoldDuration_Implementation(AActor* Interactor) const
{
	return HasTool(Interactor) && FlagReady() ? DigSeconds : 0.f;
}

FBuzArmsRequest ABuzIceBarrier::GetArmsRequest_Implementation(AActor* Interactor) const
{
	if (HasTool(Interactor) && FlagReady())
	{
		return FBuzArmsRequest(EBuzArmsAction::Place, ToolItem->WorldMesh.Get());
	}
	return FBuzArmsRequest();
}

void ABuzIceBarrier::Interact_Implementation(AActor* Interactor)
{
	if (bOpen || !bClearableWithTool)
	{
		return;
	}
	if (!HasTool(Interactor) || !FlagReady())
	{
		const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
		UBuzNarrationComponent* Narration = Character ? Character->GetNarration() : nullptr;
		if (Narration && !NeedsToolLine.IsNone() && !Narration->IsSpeaking())
		{
			Narration->QueueLine(NeedsToolLine, false);
		}
		return;
	}
	Open();
	UBuzAudioLibrary::PlayCue(this, TEXT("ice_smash"), GetActorLocation());
	if (bConsumeTool)
	{
		if (const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor))
		{
			if (Character->GetInventory())
			{
				Character->GetInventory()->RemoveItem(ToolItem, 1);
			}
		}
	}
	if (!FlagOnOpen.IsNone())
	{
		if (ABuzuliyetGameState* GameState = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr)
		{
			GameState->SetStoryFlag(FlagOnOpen);
		}
	}
}
