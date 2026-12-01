#include "World/BuzVoiceRecorder.h"

#include "Components/StaticMeshComponent.h"
#include "Core/BuzuliyetCharacter.h"
#include "Core/BuzuliyetGameState.h"
#include "Engine/StaticMesh.h"
#include "Narration/BuzNarrationComponent.h"
#include "UI/BuzText.h"

namespace
{
	const TCHAR* RecorderPath = TEXT("/Game/Buzuliyet/Environment/Items/SM_Item_Recorder.SM_Item_Recorder");
}

ABuzVoiceRecorder::ABuzVoiceRecorder()
{
	PrimaryActorTick.bCanEverTick = false;
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	RootComponent = Mesh;
	Mesh->SetCollisionProfileName(TEXT("BlockAll"));
	MessageLines = { TEXT("Message_1"), TEXT("Message_2"), TEXT("Message_3"), TEXT("Message_4"), TEXT("Message_5") };
}

void ABuzVoiceRecorder::LoadMesh()
{
	if (!Mesh->GetStaticMesh())
	{
		Mesh->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, RecorderPath, nullptr, LOAD_NoWarn));
	}
}

void ABuzVoiceRecorder::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	LoadMesh();
}

void ABuzVoiceRecorder::BeginPlay()
{
	Super::BeginPlay();
	LoadMesh();
}

void ABuzVoiceRecorder::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UBuzNarrationComponent* Narration = BoundNarration.Get())
	{
		Narration->OnLineFinished.RemoveDynamic(this, &ABuzVoiceRecorder::HandleLineFinished);
	}
	Super::EndPlay(EndPlayReason);
}

bool ABuzVoiceRecorder::CanInteract_Implementation(AActor* Interactor) const
{
	return !bPlaying;
}

FText ABuzVoiceRecorder::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	return BuzText::Get(TEXT("Interact_Listen"));
}

void ABuzVoiceRecorder::Interact_Implementation(AActor* Interactor)
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	UBuzNarrationComponent* Narration = Character ? Character->GetNarration() : nullptr;
	if (!Narration || bPlaying || MessageLines.Num() == 0)
	{
		return;
	}
	if (BoundNarration.Get() != Narration)
	{
		BoundNarration = Narration;
		Narration->OnLineFinished.AddDynamic(this, &ABuzVoiceRecorder::HandleLineFinished);
	}
	bPlaying = true;
	// not "once": the message can be listened to again
	Narration->QueueLines(MessageLines, false);
}

void ABuzVoiceRecorder::HandleLineFinished(FName LineId)
{
	if (!bPlaying || MessageLines.Num() == 0 || LineId != MessageLines.Last())
	{
		return;
	}
	bPlaying = false;
	if (!FlagWhenHeard.IsNone())
	{
		if (ABuzuliyetGameState* GameState = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr)
		{
			GameState->SetStoryFlag(FlagWhenHeard);
		}
	}
}
