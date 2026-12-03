#include "Save/BuzSaveSubsystem.h"

#include "Buzuliyet.h"
#include "Cinematics/BuzCinematicDirector.h"
#include "Core/BuzuliyetCharacter.h"
#include "Core/BuzuliyetGameState.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Save/BuzSaveGame.h"
#include "Save/BuzSaveable.h"
#include "Serialization/MemoryReader.h"
#include "Serialization/MemoryWriter.h"
#include "Serialization/ObjectAndNameAsStringProxyArchive.h"
#include "Narration/BuzNarrationComponent.h"
#include "Survival/BuzClothingComponent.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"
#include "Survival/BuzVitalsComponent.h"

const FString UBuzSaveSubsystem::SlotName = TEXT("BuzMain");

namespace
{
	void WriteActorState(IBuzSaveable* Saveable, TArray<uint8>& OutData)
	{
		FMemoryWriter Writer(OutData);
		FObjectAndNameAsStringProxyArchive Ar(Writer, true);
		Ar.SetIsSaving(true);
		Saveable->SerializeSaveState(Ar);
	}

	void ReadActorState(IBuzSaveable* Saveable, const TArray<uint8>& Data)
	{
		FMemoryReader Reader(Data);
		FObjectAndNameAsStringProxyArchive Ar(Reader, true);
		Ar.SetIsLoading(true);
		Saveable->SerializeSaveState(Ar);
		Saveable->OnSaveStateLoaded();
	}
}

bool UBuzSaveSubsystem::HasSave() const
{
	return UGameplayStatics::DoesSaveGameExist(SlotName, 0);
}

void UBuzSaveSubsystem::DeleteSave()
{
	UGameplayStatics::DeleteGameInSlot(SlotName, 0);
}

bool UBuzSaveSubsystem::SaveGame()
{
	UWorld* World = GetWorld();
	ABuzuliyetCharacter* Pawn = World ? Cast<ABuzuliyetCharacter>(UGameplayStatics::GetPlayerPawn(World, 0)) : nullptr;
	if (!Pawn)
	{
		return false;
	}

	UBuzSaveGame* Data = NewObject<UBuzSaveGame>();
	Data->PlayerTransform = Pawn->GetActorTransform();
	if (const APlayerController* PC = Cast<APlayerController>(Pawn->GetController()))
	{
		Data->ControlRotation = PC->GetControlRotation();
	}

	if (const UBuzVitalsComponent* Vitals = Pawn->GetVitals())
	{
		Data->Heat = Vitals->GetMeter(EBuzMeter::Heat);
		Data->Hunger = Vitals->GetMeter(EBuzMeter::Hunger);
		Data->Thirst = Vitals->GetMeter(EBuzMeter::Thirst);
		Data->Fatigue = Vitals->GetMeter(EBuzMeter::Fatigue);
	}

	if (const UBuzNarrationComponent* Narration = Pawn->GetNarration())
	{
		Data->PlayedVoiceLines = Narration->GetPlayedLines();
	}

	for (const FBuzInventorySlot& Slot : Pawn->GetInventory()->GetSlots())
	{
		FBuzSavedSlot Saved;
		if (!Slot.IsEmpty())
		{
			Saved.Item = FSoftObjectPath(Slot.Item);
			Saved.Count = Slot.Count;
			Saved.Charges = Slot.Charges;
		}
		Data->Inventory.Add(Saved);
	}

	for (int32 Index = 0; Index < static_cast<int32>(EBuzClothingSlot::Count); ++Index)
	{
		const UBuzItemDefinition* Worn = Pawn->GetClothing()->GetWorn(static_cast<EBuzClothingSlot>(Index));
		Data->Worn.Add(Worn ? FSoftObjectPath(Worn) : FSoftObjectPath());
	}

	if (const ABuzuliyetGameState* GameState = World->GetGameState<ABuzuliyetGameState>())
	{
		Data->GameTimeHours = GameState->GameTimeHours;
		Data->StormClockSeconds = GameState->StormClockSeconds;
		Data->NextStormStartSeconds = GameState->NextStormStartSeconds;
		Data->StoryFlags = GameState->GetStoryFlagList();
	}

	for (TActorIterator<AActor> It(World); It; ++It)
	{
		IBuzSaveable* Saveable = Cast<IBuzSaveable>(*It);
		if (!Saveable)
		{
			continue;
		}
		FBuzSavedActor Record;
		Record.SaveId = Saveable->GetSaveId();
		Record.ActorClass = FSoftClassPath(It->GetClass());
		Record.Transform = It->GetActorTransform();
		Record.bRuntime = It->ActorHasTag(IBuzSaveable::RuntimeTag);
		WriteActorState(Saveable, Record.Data);
		Data->Actors.Add(MoveTemp(Record));
	}

	const bool bOk = UGameplayStatics::SaveGameToSlot(Data, SlotName, 0);
	UE_LOG(LogBuzuliyet, Log, TEXT("Game saved (%s): %d actors."), bOk ? TEXT("ok") : TEXT("FAILED"), Data->Actors.Num());
	if (bOk)
	{
		OnGameSaved.Broadcast();
	}
	return bOk;
}

bool UBuzSaveSubsystem::LoadGame()
{
	UWorld* World = GetWorld();
	ABuzuliyetCharacter* Pawn = World ? Cast<ABuzuliyetCharacter>(UGameplayStatics::GetPlayerPawn(World, 0)) : nullptr;
	UBuzSaveGame* Data = Cast<UBuzSaveGame>(UGameplayStatics::LoadGameFromSlot(SlotName, 0));
	if (!Pawn || !Data)
	{
		UE_LOG(LogBuzuliyet, Warning, TEXT("LoadGame failed: %s."), Pawn ? TEXT("no save slot") : TEXT("no player pawn"));
		return false;
	}

	// "Son kayda don" from the pause menu during a cinematic: the film stops without its end effects, the save decides the state
	if (ABuzCinematicDirector* Director = ABuzCinematicDirector::Find(World))
	{
		Director->AbortActive();
	}

	// 1. Collect current saveable actors; runtime ones are rebuilt from the save.
	TMap<FString, AActor*> LevelActors;
	TArray<AActor*> ToDestroy;
	for (TActorIterator<AActor> It(World); It; ++It)
	{
		IBuzSaveable* Saveable = Cast<IBuzSaveable>(*It);
		if (!Saveable)
		{
			continue;
		}
		if (It->ActorHasTag(IBuzSaveable::RuntimeTag))
		{
			ToDestroy.Add(*It);
		}
		else
		{
			LevelActors.Add(Saveable->GetSaveId(), *It);
		}
	}
	for (AActor* Actor : ToDestroy)
	{
		Actor->Destroy();
	}

	// 2. Restore level actors, recreate runtime ones, and drop level actors absent from the save.
	for (const FBuzSavedActor& Record : Data->Actors)
	{
		AActor* Actor = nullptr;
		if (Record.bRuntime)
		{
			UClass* ActorClass = Record.ActorClass.TryLoadClass<AActor>();
			if (ActorClass)
			{
				FActorSpawnParameters Params;
				Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
				Actor = World->SpawnActor<AActor>(ActorClass, Record.Transform, Params);
				if (Actor)
				{
					Actor->Tags.AddUnique(IBuzSaveable::RuntimeTag);
				}
			}
		}
		else if (AActor** Found = LevelActors.Find(Record.SaveId))
		{
			Actor = *Found;
			LevelActors.Remove(Record.SaveId);
			Actor->SetActorTransform(Record.Transform);
		}
		else if (UClass* ActorClass = Record.ActorClass.TryLoadClass<AActor>())
		{
			// A level actor that was destroyed after the save (e.g. a picked-up item): bring it back.
			FActorSpawnParameters Params;
			Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			Actor = World->SpawnActor<AActor>(ActorClass, Record.Transform, Params);
			if (Actor)
			{
				Actor->Tags.AddUnique(FName(*(IBuzSaveable::IdTagPrefix + Record.SaveId)));
			}
		}

		if (IBuzSaveable* Saveable = Cast<IBuzSaveable>(Actor))
		{
			ReadActorState(Saveable, Record.Data);
		}
	}
	for (const TPair<FString, AActor*>& Missing : LevelActors)
	{
		Missing.Value->Destroy();
	}

	// 3. World clock.
	if (ABuzuliyetGameState* GameState = World->GetGameState<ABuzuliyetGameState>())
	{
		GameState->GameTimeHours = Data->GameTimeHours;
		GameState->StormClockSeconds = Data->StormClockSeconds;
		GameState->NextStormStartSeconds = Data->NextStormStartSeconds;
		GameState->ReplaceStoryFlags(Data->StoryFlags);
	}

	// 4. Player.
	TArray<FBuzInventorySlot> Slots;
	for (const FBuzSavedSlot& Saved : Data->Inventory)
	{
		FBuzInventorySlot Slot;
		if (UBuzItemDefinition* Item = Cast<UBuzItemDefinition>(Saved.Item.TryLoad()))
		{
			Slot.Item = Item;
			Slot.Count = Saved.Count;
			Slot.Charges = Saved.Charges;
		}
		Slots.Add(Slot);
	}
	Pawn->GetInventory()->ImportSlots(Slots);

	TArray<UBuzItemDefinition*> Worn;
	for (const FSoftObjectPath& Path : Data->Worn)
	{
		Worn.Add(Cast<UBuzItemDefinition>(Path.TryLoad()));
	}
	Pawn->GetClothing()->ImportWorn(Worn);

	if (UBuzVitalsComponent* Vitals = Pawn->GetVitals())
	{
		Vitals->RestoreMeters(Data->Heat, Data->Hunger, Data->Thirst, Data->Fatigue);
	}

	if (UBuzNarrationComponent* Narration = Pawn->GetNarration())
	{
		Narration->SetPlayedLines(Data->PlayedVoiceLines);
	}

	Pawn->GetCharacterMovement()->StopMovementImmediately();
	Pawn->SetActorTransform(Data->PlayerTransform, false, nullptr, ETeleportType::TeleportPhysics);
	if (APlayerController* PC = Cast<APlayerController>(Pawn->GetController()))
	{
		PC->SetControlRotation(Data->ControlRotation);
	}

	UE_LOG(LogBuzuliyet, Log, TEXT("Game loaded: %d actors."), Data->Actors.Num());
	OnGameLoaded.Broadcast();
	return true;
}
