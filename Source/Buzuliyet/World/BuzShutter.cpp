#include "World/BuzShutter.h"

#include "Audio/BuzAudioLibrary.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Core/BuzStoryFlags.h"
#include "Core/BuzuliyetCharacter.h"
#include "Core/BuzuliyetGameState.h"
#include "Engine/StaticMesh.h"
#include "Kismet/GameplayStatics.h"
#include "Narration/BuzNarrationComponent.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"
#include "UI/BuzText.h"

namespace
{
	const TCHAR* CurtainPath = TEXT("/Game/Buzuliyet/Environment/Items/SM_Item_RollerShutter.SM_Item_RollerShutter");
	const TCHAR* IcePath = TEXT("/Game/Buzuliyet/Environment/Items/SM_Item_ShutterIce.SM_Item_ShutterIce");
	const TCHAR* HousingPath = TEXT("/Game/Buzuliyet/Environment/Items/SM_Item_ShutterBox.SM_Item_ShutterBox");
}

ABuzShutter::ABuzShutter()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;
	PrimaryActorTick.TickInterval = 0.25f;

	USceneComponent* Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent = Root;

	Curtain = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Curtain"));
	Curtain->SetupAttachment(Root);
	Curtain->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	IceCrust = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("IceCrust"));
	IceCrust->SetupAttachment(Root);
	IceCrust->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Housing = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Housing"));
	Housing->SetupAttachment(Root);
	Housing->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	Block = CreateDefaultSubobject<UBoxComponent>(TEXT("Block"));
	Block->SetupAttachment(Root);
	Block->SetBoxExtent(FVector(10.f, 118.f, 125.f));
	Block->SetRelativeLocation(FVector(0.f, 0.f, -125.f));
	Block->SetCollisionProfileName(TEXT("BlockAll"));

	FirstEntryLines = { TEXT("Market_FirstEntry"), TEXT("Radio_B3_1"), TEXT("Radio_B3_2") };
}

void ABuzShutter::LoadMeshes()
{
	// loaded here, not in the constructor, so a level saved before the meshes existed still picks them up
	if (!Curtain->GetStaticMesh())
	{
		Curtain->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, CurtainPath, nullptr, LOAD_NoWarn));
	}
	if (!IceCrust->GetStaticMesh())
	{
		IceCrust->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, IcePath, nullptr, LOAD_NoWarn));
	}
	if (!Housing->GetStaticMesh())
	{
		Housing->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, HousingPath, nullptr, LOAD_NoWarn));
	}
}

void ABuzShutter::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	LoadMeshes();
	ApplyState();
}

void ABuzShutter::BeginPlay()
{
	Super::BeginPlay();
	LoadMeshes();
	ApplyState();
	SetActorTickEnabled(bOpen && !bEntered);
}

void ABuzShutter::ApplyState()
{
	const float Scale = FMath::Lerp(1.f, RolledUpScale, FMath::Clamp(LiftProgress, 0.f, 1.f));
	Curtain->SetRelativeScale3D(FVector(1.f, 1.f, Scale));
	IceCrust->SetVisibility(!bIceBroken);
	Block->SetCollisionEnabled(bOpen ? ECollisionEnabled::NoCollision : ECollisionEnabled::QueryAndPhysics);
}

bool ABuzShutter::HasCarried(AActor* Interactor, const UBuzItemDefinition* Item) const
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	return Item && Character && Character->GetInventory() && Character->GetInventory()->CountOf(Item) > 0;
}

void ABuzShutter::ConsumeTool(AActor* Interactor, const UBuzItemDefinition* Item) const
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	if (bConsumeTools && Item && Character && Character->GetInventory())
	{
		Character->GetInventory()->RemoveItem(Item, 1);
	}
}

void ABuzShutter::Say(AActor* Interactor, FName Line)
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	UBuzNarrationComponent* Narration = Character ? Character->GetNarration() : nullptr;
	// never stack the same complaint while a line is still on screen
	if (Narration && !Line.IsNone() && !Narration->IsSpeaking())
	{
		Narration->QueueLine(Line, false);
	}
}

bool ABuzShutter::CanInteract_Implementation(AActor* Interactor) const
{
	return !bOpen;
}

FText ABuzShutter::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	if (!bIceBroken)
	{
		return HasCarried(Interactor, BreakItem) ? BuzText::Get(TEXT("Interact_BreakIce")) : BuzText::Get(TEXT("DoorFrozen"));
	}
	return BuzText::Get(TEXT("Interact_Lift"));
}

float ABuzShutter::GetHoldDuration_Implementation(AActor* Interactor) const
{
	if (!bIceBroken)
	{
		return HasCarried(Interactor, BreakItem) ? BreakHoldSeconds : 0.f;
	}
	// what is left of the lift, so a resumed hold finishes when the job does
	return HasCarried(Interactor, LiftItem) ? FMath::Max(LiftSeconds * (1.f - LiftProgress), 0.1f) : 0.f;
}

float ABuzShutter::GetHoldResumeFraction_Implementation(AActor* Interactor) const
{
	return (bIceBroken && HasCarried(Interactor, LiftItem)) ? LiftProgress : 0.f;
}

void ABuzShutter::OnHoldTick_Implementation(AActor* Interactor, float DeltaSeconds)
{
	if (bIceBroken && !bOpen && HasCarried(Interactor, LiftItem))
	{
		LiftProgress = FMath::Min(LiftProgress + DeltaSeconds / LiftSeconds, 0.995f);
		ApplyState();
		// the jack pumps: a clunk every beat of the hold
		JackSoundTimer -= DeltaSeconds;
		if (JackSoundTimer <= 0.f)
		{
			JackSoundTimer = 0.7f;
			UBuzAudioLibrary::PlayCue(this, TEXT("metal_clunk"), GetActorLocation(), 0.8f);
		}
	}
}

FBuzArmsRequest ABuzShutter::GetArmsRequest_Implementation(AActor* Interactor) const
{
	// the crowbar is acted out while the ice breaks; the lift is a long hold shown by the shutter rising and the progress ring
	if (!bIceBroken && BreakItem && HasCarried(Interactor, BreakItem))
	{
		return FBuzArmsRequest(EBuzArmsAction::Place, BreakItem->WorldMesh.Get());
	}
	return FBuzArmsRequest();
}

void ABuzShutter::Interact_Implementation(AActor* Interactor)
{
	if (bOpen)
	{
		return;
	}
	if (!bIceBroken)
	{
		if (!HasCarried(Interactor, BreakItem))
		{
			Say(Interactor, StuckLine);
			return;
		}
		bIceBroken = true;
		ApplyState();
		UBuzAudioLibrary::PlayCue(this, TEXT("ice_smash"), GetActorLocation());
		ConsumeTool(Interactor, BreakItem);
		return;
	}
	if (!HasCarried(Interactor, LiftItem))
	{
		Say(Interactor, NeedsSupportLine);
		return;
	}
	OpenFully(Interactor);
}

void ABuzShutter::OpenFully(AActor* Interactor)
{
	bOpen = true;
	LiftProgress = 1.f;
	ApplyState();
	UBuzAudioLibrary::PlayCue(this, TEXT("metal_heavy"), GetActorLocation());
	ConsumeTool(Interactor, LiftItem);
	if (ABuzuliyetGameState* GameState = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr)
	{
		GameState->SetStoryFlag(BuzStory::MarketOpened());
	}
	SetActorTickEnabled(!bEntered);
}

void ABuzShutter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!bOpen || bEntered)
	{
		return;
	}
	// a position query, not an overlap (CLAUDE.md: overlaps miss a player who is already inside)
	const ABuzuliyetCharacter* Player = Cast<ABuzuliyetCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Player)
	{
		return;
	}
	const FVector Local = GetActorTransform().InverseTransformPosition(Player->GetActorLocation());
	const FVector D = (Local - EntryCentre).GetAbs();
	if (D.X <= EntryExtent.X && D.Y <= EntryExtent.Y && D.Z <= EntryExtent.Z)
	{
		bEntered = true;
		SetActorTickEnabled(false);
		if (UBuzNarrationComponent* Narration = Player->GetNarration())
		{
			Narration->QueueLines(FirstEntryLines, true);
		}
	}
}

void ABuzShutter::SerializeSaveState(FArchive& Ar)
{
	bool bBroken = bIceBroken;
	bool bWasOpen = bOpen;
	float Lift = LiftProgress;
	bool bWasEntered = bEntered;
	Ar << bBroken << bWasOpen << Lift << bWasEntered;
	if (Ar.IsLoading())
	{
		bIceBroken = bBroken;
		bOpen = bWasOpen;
		LiftProgress = Lift;
		bEntered = bWasEntered;
		ApplyState();
		SetActorTickEnabled(bOpen && !bEntered);
	}
}
