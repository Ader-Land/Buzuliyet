#include "Survival/BuzFireSource.h"

#include "Audio/BuzAudioLibrary.h"
#include "Components/AudioComponent.h"
#include "Components/CapsuleComponent.h"
#include "Core/BuzuliyetGameState.h"
#include "Components/PointLightComponent.h"
#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Kismet/GameplayStatics.h"
#include "Save/BuzSaveSubsystem.h"
#include "Survival/BuzIndoorVolume.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"
#include "Survival/BuzVitalsComponent.h"
#include "UI/BuzText.h"
#include "Weather/BuzWeatherSettings.h"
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
	// Only a visual aid in the editor: warming is decided by distance in UpdateWarmed.
	HeatSphere->SetCollisionEnabled(ECollisionEnabled::NoCollision);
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
	const FVector Scale = Mesh->GetComponentScale();
	HeatSphere->SetSphereRadius(HeatRadius / FMath::Max(Scale.GetMin(), 0.01f));

	// remember the authored light so the flicker works around it, and make a glow material for the stove's fire slit if it has one
	RestIntensity = FlameLight->Intensity;
	RestLightLocation = FlameLight->GetRelativeLocation();
	FlickerTime = FMath::FRand() * 100.f;
	const int32 GlowIndex = Mesh->GetMaterialSlotNames().IndexOfByKey(GlowSlotName);
	if (GlowIndex != INDEX_NONE)
	{
		if (UMaterialInterface* Base = Mesh->GetMaterial(GlowIndex))
		{
			float Probe = 0.f;
			if (Base->GetScalarParameterValue(FHashedMaterialParameterInfo(TEXT("GlowIntensity")), Probe))
			{
				GlowMaterial = Mesh->CreateDynamicMaterialInstance(GlowIndex, Base);
				GlowMaterial->SetScalarParameterValue(TEXT("GlowIntensity"), 0.f);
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
	// Only a closed room protects a flame from a storm; an alcove still stops the ordinary wind.
	if (ShelterRule != EBuzFireShelterRule::RequiresIndoors)
	{
		const ABuzuliyetGameState* GameState = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr;
		if (GameState && GameState->WeatherSettings && GameState->StormIntensity >= GameState->WeatherSettings->OpenFireExtinguishThreshold
			&& !ABuzIndoorVolume::IsPointSheltered(GetWorld(), GetActorLocation(), true))
		{
			return false;
		}
	}
	return ABuzIndoorVolume::IsPointSheltered(GetWorld(), GetActorLocation(), ShelterRule == EBuzFireShelterRule::RequiresIndoors);
}

void ABuzFireSource::SetFuelSeconds(float NewFuelSeconds)
{
	FuelSeconds = FMath::Clamp(NewFuelSeconds, 0.f, MaxFuelSeconds);
}

void ABuzFireSource::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	UpdateWarmed();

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
	UpdateFlameLook(DeltaSeconds);

	FuelSeconds -= DeltaSeconds;
	if (FuelSeconds <= 0.f)
	{
		FuelSeconds = 0.f;
		Extinguish();
	}
}

void ABuzFireSource::UpdateWarmed()
{
	const APawn* Pawn = UGameplayStatics::GetPlayerPawn(this, 0);
	UBuzVitalsComponent* Vitals = Pawn ? Pawn->FindComponentByClass<UBuzVitalsComponent>() : nullptr;
	if (!Vitals)
	{
		return;
	}

	const bool bInside = FVector::DistSquared(GetActorLocation(), Pawn->GetActorLocation()) <= FMath::Square(HeatRadius);
	const bool bTracked = Warmed.Contains(Vitals);
	if (bInside && !bTracked)
	{
		Warmed.Add(Vitals);
		if (bBurning)
		{
			Vitals->AddFireOverlap();
		}
	}
	else if (!bInside && bTracked)
	{
		Warmed.Remove(Vitals);
		if (bBurning)
		{
			Vitals->RemoveFireOverlap();
		}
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

void ABuzFireSource::UpdateFlameLook(float DeltaSeconds)
{
	FlickerTime += DeltaSeconds * FlickerSpeed;
	// two octaves of noise: a slow swell with a quicker lick on top (range roughly -1..1)
	const float N = 0.65f * FMath::PerlinNoise1D(FlickerTime) + 0.35f * FMath::PerlinNoise1D(FlickerTime * 2.9f + 17.f);
	const float Fuel = FMath::Lerp(LowFuelLight, 1.f, FMath::Clamp(FuelSeconds / FMath::Max(LowFuelSeconds, 1.f), 0.f, 1.f));
	const float Level = FMath::Max(0.f, 1.f + FlickerAmount * N) * Fuel;
	FlameLight->SetIntensity(RestIntensity * Level);
	// a weaker flame is redder and sits lower
	FlameLight->SetLightColor(FLinearColor(1.f, FMath::Lerp(0.42f, 0.56f, FMath::Clamp(Level, 0.f, 1.2f) / 1.2f), 0.18f));
	FlameLight->SetRelativeLocation(RestLightLocation + FVector(FMath::PerlinNoise1D(FlickerTime * 1.3f + 5.f), FMath::PerlinNoise1D(FlickerTime * 1.7f + 11.f), 0.f) * FlickerSway);
	if (GlowMaterial)
	{
		GlowMaterial->SetScalarParameterValue(TEXT("GlowIntensity"), GlowIntensity * Level);
	}
}

void ABuzFireSource::SetBurning(bool bNewBurning)
{
	if (bNewBurning == bBurning)
	{
		return;
	}
	bBurning = bNewBurning;
	FlameLight->SetVisibility(bBurning);
	if (bBurning && !FireLoop)
	{
		FireLoop = UBuzAudioLibrary::StartLoopAttached(this, TEXT("fire_loop"), Mesh);
	}
	if (FireLoop)
	{
		UBuzAudioLibrary::RefreshLoop(this, FireLoop, TEXT("fire_loop"), bBurning ? 1.f : 0.f, bBurning ? 0.6f : 1.2f);
	}
	if (!bBurning)
	{
		FlameLight->SetIntensity(RestIntensity);
		FlameLight->SetRelativeLocation(RestLightLocation);
		if (GlowMaterial)
		{
			GlowMaterial->SetScalarParameterValue(TEXT("GlowIntensity"), 0.f);
		}
	}

	for (const TWeakObjectPtr<UBuzVitalsComponent>& Vitals : Warmed)
	{
		if (UBuzVitalsComponent* V = Vitals.Get())
		{
			bBurning ? V->AddFireOverlap() : V->RemoveFireOverlap();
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
	const FText ItemName = Item ? Item->GetDisplayName() : FText::GetEmpty();
	switch (Action)
	{
	case EBuzFireAction::Collect:
		return BuzText::Format(TEXT("FireCollect"), ItemName);
	case EBuzFireAction::Light:
		return BuzText::Get(TEXT("FireLight"));
	case EBuzFireAction::Cook:
		return BuzText::Format(TEXT("FireCook"), ItemName);
	case EBuzFireAction::AddFuel:
		return BuzText::Format(TEXT("FireAddFuel"), ItemName);
	default:
		return FText::GetEmpty();
	}
}

float ABuzFireSource::GetHoldDuration_Implementation(AActor* Interactor) const
{
	return DetermineAction(Interactor) == EBuzFireAction::Light ? LightHoldSeconds : 0.f;
}

FBuzArmsRequest ABuzFireSource::GetArmsRequest_Implementation(AActor* Interactor) const
{
	UBuzItemDefinition* Item = nullptr;
	switch (DetermineAction(Interactor, &Item))
	{
	case EBuzFireAction::Light:
		return FBuzArmsRequest(EBuzArmsAction::LightFire, LighterItem ? LighterItem->WorldMesh.Get() : nullptr);
	case EBuzFireAction::AddFuel:
	case EBuzFireAction::Cook:
		return FBuzArmsRequest(EBuzArmsAction::Place, Item ? Item->WorldMesh.Get() : nullptr);
	case EBuzFireAction::Collect:
		return FBuzArmsRequest(EBuzArmsAction::Pickup, Item ? Item->WorldMesh.Get() : nullptr);
	default:
		return FBuzArmsRequest();
	}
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
		return BuzText::Get(TEXT("FireSave"));
	}
	return BuzText::Format(TEXT("FirePackUp"), PackedItem ? PackedItem->GetDisplayName() : FText::GetEmpty());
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
