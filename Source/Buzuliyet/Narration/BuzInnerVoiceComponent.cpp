#include "Narration/BuzInnerVoiceComponent.h"

#include "Core/BuzStoryFlags.h"
#include "Core/BuzuliyetGameState.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Narration/BuzNarrationComponent.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"
#include "Survival/BuzSurvivalSettings.h"
#include "Survival/BuzVitalsComponent.h"

namespace
{
	const TCHAR* ItemFolder = TEXT("/Game/Buzuliyet/Survival/Items/");

	UBuzItemDefinition* LoadItem(const TCHAR* Name)
	{
		return LoadObject<UBuzItemDefinition>(nullptr, *FString::Printf(TEXT("%s%s.%s"), ItemFolder, Name, Name), nullptr, LOAD_NoWarn);
	}
}

UBuzInnerVoiceComponent::UBuzInnerVoiceComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UBuzInnerVoiceComponent::Initialize(UBuzSurvivalSettings* InSettings)
{
	Settings = InSettings ? InSettings : NewObject<UBuzSurvivalSettings>(this);
}

void UBuzInnerVoiceComponent::BeginPlay()
{
	Super::BeginPlay();
	if (!Settings)
	{
		Settings = NewObject<UBuzSurvivalSettings>(this);
	}
	HotCanItem = LoadItem(TEXT("DA_Item_CannedFoodHot"));
	ChargedBatteryItem = LoadItem(TEXT("DA_Item_BatteryCharged"));
	FullFuelItem = LoadItem(TEXT("DA_Item_FuelCanFull"));
	LighterItem = LoadItem(TEXT("DA_Item_Lighter"));
	if (AActor* Owner = GetOwner())
	{
		if (UBuzInventoryComponent* Inventory = Owner->FindComponentByClass<UBuzInventoryComponent>())
		{
			Inventory->OnInventoryChanged.AddUniqueDynamic(this, &UBuzInnerVoiceComponent::HandleInventoryChanged);
		}
	}
}

void UBuzInnerVoiceComponent::HandleInventoryChanged()
{
	bInventoryDirty = true;
}

void UBuzInnerVoiceComponent::HandleStoryFlag(FName Flag)
{
	if (Flag == BuzStory::WorkshopRoadOpen())
	{
		Say(TEXT("Resolve_2"), 3.f);
	}
}

void UBuzInnerVoiceComponent::Say(FName Line, float DelaySeconds)
{
	const AActor* Owner = GetOwner();
	UBuzNarrationComponent* Narration = Owner ? Owner->FindComponentByClass<UBuzNarrationComponent>() : nullptr;
	// the conditions are re-checked all the time: a line already said, queued or waiting is not stacked again
	if (!Narration || Narration->HasPlayed(Line) || Narration->IsLineQueued(Line) || Pending.ContainsByPredicate([Line](const FPending& P) { return P.Line == Line; }))
	{
		return;
	}
	if (DelaySeconds > 0.f)
	{
		Pending.Add({ Line, DelaySeconds });
		return;
	}
	Narration->QueueLine(Line, true);
}

void UBuzInnerVoiceComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	for (int32 I = Pending.Num() - 1; I >= 0; --I)
	{
		Pending[I].Remaining -= DeltaTime;
		if (Pending[I].Remaining <= 0.f)
		{
			const FName Line = Pending[I].Line;
			Pending.RemoveAt(I);
			Say(Line);
		}
	}

	CheckTimer += DeltaTime;
	if (CheckTimer >= CheckInterval)
	{
		CheckTimer = 0.f;
		Check();
	}
}

void UBuzInnerVoiceComponent::Check()
{
	const AActor* Owner = GetOwner();
	const UWorld* World = GetWorld();
	const UBuzVitalsComponent* Vitals = Owner ? Owner->FindComponentByClass<UBuzVitalsComponent>() : nullptr;
	ABuzuliyetGameState* State = World ? World->GetGameState<ABuzuliyetGameState>() : nullptr;
	if (!Vitals || !State || !Settings || Vitals->IsDead() || Vitals->bSimulationPaused)
	{
		return;
	}

	// the game state may appear after BeginPlay
	if (!bBound)
	{
		bBound = true;
		State->OnStoryFlagSet.AddUniqueDynamic(this, &UBuzInnerVoiceComponent::HandleStoryFlag);
	}

	// the body: every line is said once, the first time the threshold is crossed
	const float Low = Settings->InnerVoiceLowMeter;
	const float Critical = Settings->InnerVoiceCriticalMeter;
	const float Heat = Vitals->GetMeter(EBuzMeter::Heat);
	if (Heat < Settings->HeatWarningThreshold)
	{
		Say(TEXT("Cold_25"));
		bWasCold = true;
	}
	if (Heat < Settings->HeatCriticalThreshold)
	{
		Say(TEXT("Cold_10"));
	}
	if (bWasCold && Heat > Settings->InnerVoiceColdRecoverHeat)
	{
		bWasCold = false;
		Say(TEXT("Cold_Recover"));
	}
	struct FMeterLines { EBuzMeter Meter; const TCHAR* LowLine; const TCHAR* CriticalLine; };
	static const FMeterLines Meters[] = {
		{ EBuzMeter::Hunger, TEXT("Hunger_Low"), TEXT("Hunger_Critical") },
		{ EBuzMeter::Thirst, TEXT("Thirst_Low"), TEXT("Thirst_Critical") },
		{ EBuzMeter::Fatigue, TEXT("Fatigue_Low"), TEXT("Fatigue_Critical") },
	};
	for (const FMeterLines& M : Meters)
	{
		const float Value = Vitals->GetMeter(M.Meter);
		if (Value < Low)
		{
			Say(M.LowLine);
		}
		if (Value < Critical)
		{
			Say(M.CriticalLine);
		}
	}

	// the world
	if (State->bIsNight)
	{
		Say(TEXT("Night_Falls"));
	}
	if (State->StormWarning01 > 0.02f)
	{
		Say(TEXT("Storm_Warning"), Settings->InnerVoiceStormLineDelay);
	}
	if (State->StormIntensity > 0.35f && !Vitals->IsIndoors())
	{
		Say(TEXT("Storm_Begin"));
	}

	// firsts
	if (Vitals->IsNearFire())
	{
		Say(TEXT("First_Fire"));
		if (State->HasStoryFlag(BuzStory::Midpoint()))
		{
			Say(TEXT("Resolve_1"));
		}
	}
	if (Vitals->GetClothingProtection() > 0.01f)
	{
		Say(TEXT("First_Clothing"));
	}

	// what he carries (looked at only after the inventory changed)
	if (bInventoryDirty)
	{
		bInventoryDirty = false;
		if (const UBuzInventoryComponent* Inventory = Owner->FindComponentByClass<UBuzInventoryComponent>())
		{
			if (HotCanItem && Inventory->CountOf(HotCanItem) > 0)
			{
				Say(TEXT("First_Hot_Can"));
			}
			if (ChargedBatteryItem && Inventory->CountOf(ChargedBatteryItem) > 0)
			{
				Say(TEXT("Battery_Taken"));
			}
			if (FullFuelItem && Inventory->CountOf(FullFuelItem) > 0)
			{
				Say(TEXT("Fuel_Taken"));
			}
			if (LighterItem)
			{
				for (const FBuzInventorySlot& Slot : Inventory->GetSlots())
				{
					if (Slot.Item == LighterItem && Slot.Charges <= Settings->InnerVoiceLighterLowCharges)
					{
						Say(TEXT("Lighter_Low"));
						break;
					}
				}
			}
		}
	}
}
