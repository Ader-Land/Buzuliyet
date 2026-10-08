#include "Survival/BuzFireSource.h"

#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Kismet/GameplayStatics.h"
#include "Save/BuzSaveSubsystem.h"
#include "Survival/BuzIndoorVolume.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"
#include "Survival/BuzVitalsComponent.h"
#include "UObject/ConstructorHelpers.h"

ABuzFireSource::ABuzFireSource()
{
	PrimaryActorTick.bCanEverTick = true;

	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	RootComponent = Mesh;
	// Gray-box stove body until real art exists.
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeFinder(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (CubeFinder.Succeeded())
	{
		Mesh->SetStaticMesh(CubeFinder.Object);
	}
	Mesh->SetRelativeScale3D(FVector(0.6f, 0.6f, 0.9f));

	HeatSphere = CreateDefaultSubobject<USphereComponent>(TEXT("HeatSphere"));
	HeatSphere->SetupAttachment(Mesh);
	HeatSphere->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	HeatSphere->SetCollisionResponseToAllChannels(ECR_Ignore);
	HeatSphere->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
	HeatSphere->SetGenerateOverlapEvents(true);
	HeatSphere->SetHiddenInGame(true);

	FlameLight = CreateDefaultSubobject<UPointLightComponent>(TEXT("FlameLight"));
	FlameLight->SetupAttachment(Mesh);
	FlameLight->SetRelativeLocation(FVector(0.f, 0.f, 80.f));
	FlameLight->SetMobility(EComponentMobility::Movable);
	FlameLight->SetLightColor(FLinearColor(1.f, 0.55f, 0.2f));
	FlameLight->SetIntensity(2000.f);
	FlameLight->SetAttenuationRadius(500.f);
	FlameLight->SetVisibility(false);
}

void ABuzFireSource::BeginPlay()
{
	Super::BeginPlay();

	// CookSlotCount is editable, so size the slot array to it.
	CookSlots.SetNum(FMath::Max(0, CookSlotCount));

	// The sphere is parented to a scaled mesh, so size it in world units.
	HeatSphere->OnComponentBeginOverlap.AddDynamic(this, &ABuzFireSource::OnHeatBeginOverlap);
	HeatSphere->OnComponentEndOverlap.AddDynamic(this, &ABuzFireSource::OnHeatEndOverlap);

	const FVector Scale = Mesh->GetComponentScale();
	HeatSphere->SetSphereRadius(HeatRadius / FMath::Max(Scale.GetMin(), 0.01f));

	// Players that were already inside when this fire appeared never get a begin-overlap event.
	TArray<UPrimitiveComponent*> Overlapping;
	HeatSphere->GetOverlappingComponents(Overlapping);
	for (UPrimitiveComponent* Comp : Overlapping)
	{
		if (Cast<UCapsuleComponent>(Comp) && Comp->GetOwner())
		{
			if (UBuzVitalsComponent* Vitals = Comp->GetOwner()->FindComponentByClass<UBuzVitalsComponent>())
			{
				Warmed.Add(Vitals);
			}
		}
	}
}

void ABuzFireSource::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	// Stop warming anyone who is still inside so no fire overlap count leaks.
	SetBurning(false);
	Super::EndPlay(EndPlayReason);
}

bool ABuzFireSource::IsSheltered() const
{
	return ABuzIndoorVolume::IsPointSheltered(GetWorld(), GetActorLocation(), ShelterRule == EBuzFireShelterRule::RequiresIndoors);
}

void ABuzFireSource::SetFuelSeconds(float NewFuelSeconds)
{
	FuelSeconds = FMath::Clamp(NewFuelSeconds, 0.f, MaxFuelSeconds);
}

void ABuzFireSource::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (!bBurning)
	{
		return;
	}

	if (!IsSheltered())
	{
		Extinguish();
		return;
	}

	TickCooking(DeltaSeconds);

	FuelSeconds -= DeltaSeconds;
	if (FuelSeconds <= 0.f)
	{
		FuelSeconds = 0.f;
		Extinguish();
	}
}

void ABuzFireSource::TickCooking(float DeltaSeconds)
{
	for (FBuzCookSlot& Slot : CookSlots)
	{
		if (Slot.IsFree() || Slot.bDone)
		{
			continue;
		}
		Slot.Elapsed += DeltaSeconds;
		if (Slot.Elapsed >= Slot.Source->CookSeconds)
		{
			Slot.bDone = true;
		}
	}
}

bool ABuzFireSource::Ignite()
{
	if (bBurning)
	{
		return true;
	}
	if (FuelSeconds <= 0.f || !IsSheltered())
	{
		return false;
	}
	SetBurning(true);
	return true;
}

void ABuzFireSource::Extinguish()
{
	SetBurning(false);
}

void ABuzFireSource::SetBurning(bool bNewBurning)
{
	if (bNewBurning == bBurning)
	{
		return;
	}
	bBurning = bNewBurning;
	FlameLight->SetVisibility(bBurning);

	for (const TWeakObjectPtr<UBuzVitalsComponent>& Vitals : Warmed)
	{
		if (UBuzVitalsComponent* V = Vitals.Get())
		{
			bBurning ? V->AddFireOverlap() : V->RemoveFireOverlap();
		}
	}
}

void ABuzFireSource::OnHeatBeginOverlap(UPrimitiveComponent*, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32, bool, const FHitResult&)
{
	if (!OtherActor || !Cast<UCapsuleComponent>(OtherComp))
	{
		return;
	}
	if (UBuzVitalsComponent* Vitals = OtherActor->FindComponentByClass<UBuzVitalsComponent>())
	{
		bool bAlreadyIn = false;
		Warmed.Add(Vitals, &bAlreadyIn);
		if (!bAlreadyIn && bBurning)
		{
			Vitals->AddFireOverlap();
		}
	}
}

void ABuzFireSource::OnHeatEndOverlap(UPrimitiveComponent*, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32)
{
	if (!OtherActor || !Cast<UCapsuleComponent>(OtherComp))
	{
		return;
	}
	if (UBuzVitalsComponent* Vitals = OtherActor->FindComponentByClass<UBuzVitalsComponent>())
	{
		if (Warmed.Remove(Vitals) > 0 && bBurning)
		{
			Vitals->RemoveFireOverlap();
		}
	}
}

EBuzFireAction ABuzFireSource::DetermineAction(AActor* Interactor, UBuzItemDefinition** OutItem) const
{
	UBuzInventoryComponent* Inventory = Interactor ? Interactor->FindComponentByClass<UBuzInventoryComponent>() : nullptr;
	if (!Inventory)
	{
		return EBuzFireAction::None;
	}

	// 1. Collect finished food/water first so results never block the fire.
	for (const FBuzCookSlot& Slot : CookSlots)
	{
		if (Slot.bDone && Slot.Source && Slot.Source->CookResult && Inventory->CanFit(Slot.Source->CookResult, 1))
		{
			if (OutItem)
			{
				*OutItem = Slot.Source->CookResult;
			}
			return EBuzFireAction::Collect;
		}
	}

	// 2. Light a cold, loaded fire.
	if (!bBurning && FuelSeconds > 0.f && IsSheltered() && LighterItem && Inventory->FindSlotWith(LighterItem) != INDEX_NONE)
	{
		return EBuzFireAction::Light;
	}

	// 3. Put something cookable on a free spot while the fire burns.
	if (bBurning && CookSlots.ContainsByPredicate([](const FBuzCookSlot& S) { return S.IsFree(); }))
	{
		for (const FBuzInventorySlot& InvSlot : Inventory->GetSlots())
		{
			if (!InvSlot.IsEmpty() && InvSlot.Item->CookResult && InvSlot.Item->CookSeconds > 0.f)
			{
				if (OutItem)
				{
					*OutItem = InvSlot.Item;
				}
				return EBuzFireAction::Cook;
			}
		}
	}

	// 4. Add fuel.
	if (FuelSeconds < MaxFuelSeconds)
	{
		for (UBuzItemDefinition* Fuel : AcceptedFuel)
		{
			if (Fuel && Inventory->CountOf(Fuel) > 0)
			{
				if (OutItem)
				{
					*OutItem = Fuel;
				}
				return EBuzFireAction::AddFuel;
			}
		}
	}
	return EBuzFireAction::None;
}

bool ABuzFireSource::CanInteract_Implementation(AActor* Interactor) const
{
	return DetermineAction(Interactor) != EBuzFireAction::None;
}

FText ABuzFireSource::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	UBuzItemDefinition* Item = nullptr;
	const EBuzFireAction Action = DetermineAction(Interactor, &Item);
	const FText ItemName = Item ? Item->DisplayName : FText::GetEmpty();
	switch (Action)
	{
	case EBuzFireAction::Collect:
		return FText::Format(NSLOCTEXT("Buzuliyet", "FireCollect", "Take {0}"), ItemName);
	case EBuzFireAction::Light:
		return NSLOCTEXT("Buzuliyet", "FireLight", "Light the fire");
	case EBuzFireAction::Cook:
		return FText::Format(NSLOCTEXT("Buzuliyet", "FireCook", "Heat {0}"), ItemName);
	case EBuzFireAction::AddFuel:
		return FText::Format(NSLOCTEXT("Buzuliyet", "FireAddFuel", "Add {0}"), ItemName);
	default:
		return FText::GetEmpty();
	}
}

float ABuzFireSource::GetHoldDuration_Implementation(AActor* Interactor) const
{
	return DetermineAction(Interactor) == EBuzFireAction::Light ? LightHoldSeconds : 0.f;
}

void ABuzFireSource::Interact_Implementation(AActor* Interactor)
{
	UBuzInventoryComponent* Inventory = Interactor ? Interactor->FindComponentByClass<UBuzInventoryComponent>() : nullptr;
	if (!Inventory)
	{
		return;
	}

	UBuzItemDefinition* Item = nullptr;
	switch (DetermineAction(Interactor, &Item))
	{
	case EBuzFireAction::Collect:
		for (FBuzCookSlot& Slot : CookSlots)
		{
			if (Slot.bDone && Slot.Source && Slot.Source->CookResult == Item)
			{
				if (Inventory->AddItem(Item, 1) > 0)
				{
					Slot = FBuzCookSlot();
				}
				break;
			}
		}
		break;
	case EBuzFireAction::Light:
		if (Inventory->ConsumeCharge(LighterItem) && !Ignite())
		{
			UE_LOG(LogTemp, Verbose, TEXT("%s could not be lit."), *GetName());
		}
		break;
	case EBuzFireAction::Cook:
		if (Item)
		{
			for (FBuzCookSlot& Slot : CookSlots)
			{
				if (Slot.IsFree())
				{
					if (Inventory->RemoveItem(Item, 1) > 0)
					{
						Slot.Source = Item;
						Slot.Elapsed = 0.f;
						Slot.bDone = false;
					}
					break;
				}
			}
		}
		break;
	case EBuzFireAction::AddFuel:
		if (Item && Inventory->RemoveItem(Item, 1) > 0)
		{
			SetFuelSeconds(FuelSeconds + Item->FuelBurnSeconds);
		}
		break;
	default:
		break;
	}
}

bool ABuzFireSource::CanSecondaryInteract_Implementation(AActor* Interactor) const
{
	if (bIsSavePoint)
	{
		return bBurning;
	}

	UBuzInventoryComponent* Inventory = Interactor ? Interactor->FindComponentByClass<UBuzInventoryComponent>() : nullptr;
	if (!PackedItem || !Inventory || bBurning || !Inventory->CanFit(PackedItem, 1))
	{
		return false;
	}
	// Do not pick it up while food or water is still on it.
	return !CookSlots.ContainsByPredicate([](const FBuzCookSlot& S) { return !S.IsFree(); });
}

FText ABuzFireSource::GetSecondaryLabel_Implementation(AActor* Interactor) const
{
	if (bIsSavePoint)
	{
		return NSLOCTEXT("Buzuliyet", "FireSave", "Save game");
	}
	return FText::Format(NSLOCTEXT("Buzuliyet", "FirePackUp", "Pick up {0}"), PackedItem ? PackedItem->DisplayName : FText::GetEmpty());
}

void ABuzFireSource::SecondaryInteract_Implementation(AActor* Interactor)
{
	if (bIsSavePoint)
	{
		if (UGameInstance* GameInstance = GetGameInstance())
		{
			if (UBuzSaveSubsystem* Save = GameInstance->GetSubsystem<UBuzSaveSubsystem>())
			{
				Save->SaveGame();
			}
		}
		return;
	}

	UBuzInventoryComponent* Inventory = Interactor ? Interactor->FindComponentByClass<UBuzInventoryComponent>() : nullptr;
	if (Inventory && PackedItem && Inventory->AddItemWithCharges(PackedItem, FMath::RoundToInt(FuelSeconds)))
	{
		Destroy();
	}
}

void ABuzFireSource::SerializeSaveState(FArchive& Ar)
{
	bool bWasBurning = bBurning;
	float SavedFuel = FuelSeconds;
	Ar << bWasBurning;
	Ar << SavedFuel;

	int32 SlotNum = CookSlots.Num();
	Ar << SlotNum;
	if (Ar.IsLoading())
	{
		CookSlots.Reset();
		CookSlots.SetNum(FMath::Max(0, SlotNum));
	}
	for (int32 Index = 0; Index < SlotNum; ++Index)
	{
		UObject* Source = Ar.IsSaving() ? CookSlots[Index].Source.Get() : nullptr;
		float Elapsed = Ar.IsSaving() ? CookSlots[Index].Elapsed : 0.f;
		bool bDone = Ar.IsSaving() ? CookSlots[Index].bDone : false;
		Ar << Source;
		Ar << Elapsed;
		Ar << bDone;
		if (Ar.IsLoading())
		{
			CookSlots[Index].Source = Cast<UBuzItemDefinition>(Source);
			CookSlots[Index].Elapsed = Elapsed;
			CookSlots[Index].bDone = bDone;
		}
	}

	if (Ar.IsLoading())
	{
		FuelSeconds = SavedFuel;
		if (bWasBurning)
		{
			Ignite();
		}
		else
		{
			Extinguish();
		}
	}
}
