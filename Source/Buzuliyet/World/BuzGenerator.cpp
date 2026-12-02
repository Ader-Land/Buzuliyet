#include "World/BuzGenerator.h"

#include "Audio/BuzAudioLibrary.h"
#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Core/BuzStoryFlags.h"
#include "Core/BuzuliyetCharacter.h"
#include "Core/BuzuliyetGameState.h"
#include "Engine/StaticMesh.h"
#include "Narration/BuzNarrationComponent.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"
#include "UI/BuzText.h"

namespace
{
	const TCHAR* FuseNewPath = TEXT("/Game/Buzuliyet/Environment/Items/SM_Item_Fuse.SM_Item_Fuse");
	const TCHAR* FuseBlownPath = TEXT("/Game/Buzuliyet/Environment/Items/SM_Item_FuseBlown.SM_Item_FuseBlown");
	const TCHAR* LeverPath = TEXT("/Game/Buzuliyet/Environment/Items/SM_Item_GeneratorSwitch.SM_Item_GeneratorSwitch");
	// the lever leans left when off and right when on (roll about its foot, degrees)
	constexpr float LeverOffRoll = -38.f;
	constexpr float LeverOnRoll = 38.f;
}

ABuzGenerator::ABuzGenerator()
{
	PrimaryActorTick.bCanEverTick = false;

	Target = CreateDefaultSubobject<UBoxComponent>(TEXT("Target"));
	RootComponent = Target;
	Target->SetBoxExtent(FVector(40.f, 60.f, 60.f));
	// the interaction ray has to hit it (the shed model already blocks movement around it)
	Target->SetCollisionProfileName(TEXT("BlockAll"));

	FuseMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("FuseMesh"));
	FuseMesh->SetupAttachment(RootComponent);
	FuseMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	FuseMesh->SetCastShadow(false);
	LeverMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("LeverMesh"));
	LeverMesh->SetupAttachment(RootComponent);
	LeverMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	LeverMesh->SetCastShadow(false);

	IndicatorLight = CreateDefaultSubobject<UPointLightComponent>(TEXT("IndicatorLight"));
	IndicatorLight->SetupAttachment(RootComponent);
	IndicatorLight->SetIntensityUnits(ELightUnits::Candelas);
	IndicatorLight->SetIntensity(6.f);
	IndicatorLight->SetLightColor(FLinearColor(0.2f, 1.f, 0.35f));
	IndicatorLight->SetAttenuationRadius(260.f);
	IndicatorLight->SetSourceRadius(3.f);
	IndicatorLight->SetCastShadows(false);
	IndicatorLight->SetVisibility(false);
}

void ABuzGenerator::LoadMeshes()
{
	if (Part != EBuzGeneratorPart::Panel)
	{
		FuseMesh->SetVisibility(false);
		LeverMesh->SetVisibility(false);
		return;
	}
	if (!LeverMesh->GetStaticMesh())
	{
		LeverMesh->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, LeverPath, nullptr, LOAD_NoWarn));
	}
	FuseMesh->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, bFuseFitted ? FuseNewPath : FuseBlownPath, nullptr, LOAD_NoWarn));
}

void ABuzGenerator::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	LoadMeshes();
	ApplyState();
}

void ABuzGenerator::BeginPlay()
{
	Super::BeginPlay();
	if (RequiredAttempts <= 0)
	{
		RequiredAttempts = FMath::RandRange(FMath::Max(MinAttempts, 1), FMath::Max(MaxAttempts, MinAttempts));
	}
	LoadMeshes();
	ApplyState();
}

void ABuzGenerator::ApplyState()
{
	if (Part == EBuzGeneratorPart::Panel)
	{
		LeverMesh->SetRelativeRotation(FRotator(0.f, 0.f, bSwitchOn ? LeverOnRoll : LeverOffRoll));
		IndicatorLight->SetVisibility(bRunning);
	}
	else
	{
		IndicatorLight->SetVisibility(false);
		if (bRunning && !RunLoop)
		{
			RunLoop = UBuzAudioLibrary::StartLoopAttached(this, TEXT("generator_run"), GetRootComponent());
		}
		if (RunLoop)
		{
			UBuzAudioLibrary::RefreshLoop(this, RunLoop, TEXT("generator_run"), bRunning ? 1.f : 0.f, 1.5f);
		}
	}
}

const ABuzGenerator* ABuzGenerator::GetPanel() const
{
	return Part == EBuzGeneratorPart::Panel ? this : PanelActor.Get();
}

bool ABuzGenerator::PanelReady() const
{
	const ABuzGenerator* Panel = GetPanel();
	return Panel && Panel->bFuseFitted && Panel->bSwitchOn;
}

bool ABuzGenerator::HasCarried(AActor* Interactor, const UBuzItemDefinition* Item) const
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	return Item && Character && Character->GetInventory() && Character->GetInventory()->CountOf(Item) > 0;
}

void ABuzGenerator::Say(AActor* Interactor, FName Line) const
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	UBuzNarrationComponent* Narration = Character ? Character->GetNarration() : nullptr;
	if (Narration && !Line.IsNone() && !Narration->IsSpeaking())
	{
		Narration->QueueLine(Line, false);
	}
}

bool ABuzGenerator::CanInteract_Implementation(AActor* Interactor) const
{
	if (bRunning)
	{
		return false;
	}
	if (Part == EBuzGeneratorPart::Panel)
	{
		return !(bFuseFitted && bSwitchOn);
	}
	const ABuzGenerator* Panel = GetPanel();
	return !(Panel && Panel->bRunning);
}

FText ABuzGenerator::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	if (Part == EBuzGeneratorPart::Engine)
	{
		return BuzText::Get(TEXT("Interact_Start"));
	}
	return BuzText::Get(bFuseFitted ? TEXT("Interact_SwitchOn") : TEXT("Interact_FuseFit"));
}

float ABuzGenerator::GetHoldDuration_Implementation(AActor* Interactor) const
{
	// only a real attempt needs the key held; a missing step is answered at once by the inner voice
	return (Part == EBuzGeneratorPart::Engine && PanelReady()) ? StartHoldSeconds : 0.f;
}

FBuzArmsRequest ABuzGenerator::GetArmsRequest_Implementation(AActor* Interactor) const
{
	if (Part == EBuzGeneratorPart::Panel && !bFuseFitted && FuseItem && HasCarried(Interactor, FuseItem))
	{
		return FBuzArmsRequest(EBuzArmsAction::Place, FuseItem->WorldMesh.Get());
	}
	return FBuzArmsRequest();
}

void ABuzGenerator::Interact_Implementation(AActor* Interactor)
{
	if (bRunning)
	{
		return;
	}

	if (Part == EBuzGeneratorPart::Panel)
	{
		if (!bFuseFitted)
		{
			if (!HasCarried(Interactor, FuseItem))
			{
				Say(Interactor, TEXT("Generator_FuseBlown"));
				return;
			}
			if (const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor))
			{
				Character->GetInventory()->RemoveItem(FuseItem, 1);
			}
			bFuseFitted = true;
			LoadMeshes();
			UBuzAudioLibrary::PlayCue(this, TEXT("part_fit"), GetActorLocation());
		}
		else
		{
			bSwitchOn = true;
			UBuzAudioLibrary::PlayCue(this, TEXT("metal_clunk"), GetActorLocation());
		}
		ApplyState();
		return;
	}

	// engine: the panel has to be ready first
	const ABuzGenerator* Panel = GetPanel();
	if (!Panel || !Panel->bFuseFitted)
	{
		Say(Interactor, TEXT("Generator_FuseBlown"));
		return;
	}
	if (!Panel->bSwitchOn)
	{
		Say(Interactor, TEXT("Generator_SwitchFirst"));
		return;
	}
	++Attempts;
	if (Attempts < RequiredAttempts)
	{
		// a cough of the starter that does not catch
		UBuzAudioLibrary::PlayCue(this, TEXT("metal_heavy"), GetActorLocation(), 0.6f);
		Say(Interactor, Attempts == 1 ? TEXT("Generator_Fail_1") : TEXT("Generator_Fail_2"));
		return;
	}
	bRunning = true;
	if (ABuzGenerator* PanelMutable = PanelActor.Get())
	{
		PanelMutable->bRunning = true;
		PanelMutable->ApplyState();
	}
	if (ABuzuliyetGameState* GameState = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr)
	{
		GameState->SetStoryFlag(BuzStory::GeneratorOn());
	}
	Say(Interactor, TEXT("Generator_Running"));
	ApplyState();
}

void ABuzGenerator::SerializeSaveState(FArchive& Ar)
{
	Ar << bFuseFitted << bSwitchOn << bRunning << Attempts << RequiredAttempts;
	if (Ar.IsLoading())
	{
		LoadMeshes();
		ApplyState();
	}
}
