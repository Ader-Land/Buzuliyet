#include "World/BuzCharger.h"

#include "Audio/BuzAudioLibrary.h"
#include "Components/AudioComponent.h"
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
	const TCHAR* ChargerPath = TEXT("/Game/Buzuliyet/Environment/Items/SM_Item_Charger.SM_Item_Charger");
	const TCHAR* ChargerBatteryPath = TEXT("/Game/Buzuliyet/Environment/Items/SM_Item_Battery.SM_Item_Battery");
}

ABuzCharger::ABuzCharger()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;
	PrimaryActorTick.TickInterval = 0.25f;

	Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Body"));
	RootComponent = Body;
	Body->SetCollisionProfileName(TEXT("BlockAll"));

	BatteryMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("BatteryMesh"));
	BatteryMesh->SetupAttachment(Body);
	BatteryMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	BatteryMesh->SetRelativeLocation(FVector(0.f, 0.f, 16.f));
	BatteryMesh->SetVisibility(false);

	StatusLight = CreateDefaultSubobject<UPointLightComponent>(TEXT("StatusLight"));
	StatusLight->SetupAttachment(Body);
	StatusLight->SetRelativeLocation(FVector(10.f, 0.f, 28.f));
	StatusLight->SetIntensityUnits(ELightUnits::Candelas);
	StatusLight->SetIntensity(5.f);
	StatusLight->SetAttenuationRadius(220.f);
	StatusLight->SetSourceRadius(2.f);
	StatusLight->SetCastShadows(false);
	StatusLight->SetVisibility(false);
}

void ABuzCharger::LoadMeshes()
{
	if (!Body->GetStaticMesh())
	{
		Body->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, ChargerPath, nullptr, LOAD_NoWarn));
	}
	if (!BatteryMesh->GetStaticMesh())
	{
		BatteryMesh->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, ChargerBatteryPath, nullptr, LOAD_NoWarn));
	}
}

void ABuzCharger::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	LoadMeshes();
	ApplyState();
}

void ABuzCharger::BeginPlay()
{
	Super::BeginPlay();
	LoadMeshes();
	ApplyState();
}

void ABuzCharger::ApplyState()
{
	BatteryMesh->SetVisibility(bHasBattery);
	StatusLight->SetVisibility(bHasBattery);
	// amber while charging, green when done
	StatusLight->SetLightColor(bDone ? FLinearColor(0.2f, 1.f, 0.35f) : FLinearColor(1.f, 0.55f, 0.1f));
	SetActorTickEnabled(bHasBattery && !bDone);
}

bool ABuzCharger::IsPowered() const
{
	if (PowerFlag.IsNone())
	{
		return true;
	}
	const ABuzuliyetGameState* GameState = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr;
	return GameState && GameState->HasStoryFlag(PowerFlag);
}

bool ABuzCharger::HasCarried(AActor* Interactor, const UBuzItemDefinition* Item) const
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	return Item && Character && Character->GetInventory() && Character->GetInventory()->CountOf(Item) > 0;
}

void ABuzCharger::Say(AActor* Interactor, FName Line) const
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	UBuzNarrationComponent* Narration = Character ? Character->GetNarration() : nullptr;
	if (Narration && !Line.IsNone() && !Narration->IsSpeaking())
	{
		Narration->QueueLine(Line, false);
	}
}

void ABuzCharger::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const bool bCharging = bHasBattery && !bDone && IsPowered();
	if (bCharging != bHumOn)
	{
		bHumOn = bCharging;
		if (bHumOn && !HumLoop)
		{
			HumLoop = UBuzAudioLibrary::StartLoopAttached(this, TEXT("charger_hum"), GetRootComponent());
		}
		if (HumLoop)
		{
			UBuzAudioLibrary::RefreshLoop(this, HumLoop, TEXT("charger_hum"), bHumOn ? 1.f : 0.f, 0.8f);
		}
	}
	if (!bCharging)
	{
		return;
	}
	Charged += DeltaSeconds;
	if (Charged >= ChargeSeconds)
	{
		Charged = ChargeSeconds;
		bDone = true;
		ApplyState();
		bHumOn = false;
		if (HumLoop)
		{
			UBuzAudioLibrary::RefreshLoop(this, HumLoop, TEXT("charger_hum"), 0.f, 0.8f);
		}
		UBuzAudioLibrary::PlayCue(this, TEXT("ui_confirm"), GetActorLocation());
	}
}

bool ABuzCharger::CanInteract_Implementation(AActor* Interactor) const
{
	if (bDone)
	{
		return true;
	}
	if (bHasBattery)
	{
		return true;			// the charging line
	}
	// empty: only worth a prompt when the player carries the flat battery (or the power is off and a hint is due)
	return HasCarried(Interactor, FlatBattery) || !IsPowered();
}

FText ABuzCharger::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	return BuzText::Get(bDone ? TEXT("Interact_ChargeTake") : TEXT("Interact_ChargeIn"));
}

FBuzArmsRequest ABuzCharger::GetArmsRequest_Implementation(AActor* Interactor) const
{
	if (!bHasBattery && IsPowered() && FlatBattery && HasCarried(Interactor, FlatBattery))
	{
		return FBuzArmsRequest(EBuzArmsAction::Place, FlatBattery->WorldMesh.Get());
	}
	return FBuzArmsRequest();
}

void ABuzCharger::Interact_Implementation(AActor* Interactor)
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(Interactor);
	if (!Character || !Character->GetInventory())
	{
		return;
	}
	UBuzInventoryComponent* Inventory = Character->GetInventory();

	if (bDone)
	{
		// the swap keeps the slot count: nothing is added to a full inventory
		if (ChargedBattery && Inventory->AddItem(ChargedBattery, 1) > 0)
		{
			bHasBattery = false;
			bDone = false;
			Charged = 0.f;
			ApplyState();
			if (ABuzuliyetGameState* GameState = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr)
			{
				GameState->SetStoryFlag(BuzStory::BatteryCharged());
			}
		}
		return;
	}
	if (bHasBattery)
	{
		Say(Interactor, TEXT("Charger_Charging"));
		return;
	}
	if (!IsPowered())
	{
		Say(Interactor, TEXT("Charger_NoPower"));
		return;
	}
	if (!HasCarried(Interactor, FlatBattery))
	{
		return;
	}
	Inventory->RemoveItem(FlatBattery, 1);
	UBuzAudioLibrary::PlayCue(this, TEXT("part_fit"), GetActorLocation());
	bHasBattery = true;
	bDone = false;
	Charged = 0.f;
	ApplyState();
	Say(Interactor, TEXT("Charger_Charging"));
}

void ABuzCharger::SerializeSaveState(FArchive& Ar)
{
	Ar << bHasBattery << bDone << Charged;
	if (Ar.IsLoading())
	{
		LoadMeshes();
		ApplyState();
	}
}
