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
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Narration/BuzNarrationComponent.h"
#include "Survival/BuzClothingComponent.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"
#include "Survival/BuzVitalsComponent.h"

const FString UBuzSaveSubsystem::SlotName = TEXT("BuzMain");

namespace
{
	// the slot container: magic, payload CRC and size ahead of the engine's save game bytes
	constexpr uint32 SaveMagic = 0x535A5542; // "BUZS"
	constexpr int32 SaveHeaderBytes = 12;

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

FString UBuzSaveSubsystem::SlotPath()
{
	return FPaths::ProjectSavedDir() / TEXT("SaveGames") / (SlotName + TEXT(".sav"));
}

UBuzSaveGame* UBuzSaveSubsystem::ReadSlot() const
{
	TArray<uint8> File;
	if (!FFileHelper::LoadFileToArray(File, *SlotPath(), FILEREAD_Silent) || File.Num() < SaveHeaderBytes)
	{
		return nullptr;
	}
	uint32 Magic = 0, Crc = 0, Size = 0;
	FMemory::Memcpy(&Magic, File.GetData(), 4);
	FMemory::Memcpy(&Crc, File.GetData() + 4, 4);
	FMemory::Memcpy(&Size, File.GetData() + 8, 4);
	const int32 PayloadBytes = File.Num() - SaveHeaderBytes;
	if (Magic != SaveMagic || Size != static_cast<uint32>(PayloadBytes) || FCrc::MemCrc32(File.GetData() + SaveHeaderBytes, PayloadBytes) != Crc)
	{
		UE_LOG(LogBuzuliyet, Warning, TEXT("Save slot is damaged or not a Buzuliyet save; it is ignored."));
		return nullptr;
	}
	TArray<uint8> Payload(File.GetData() + SaveHeaderBytes, PayloadBytes);
	UBuzSaveGame* Data = Cast<UBuzSaveGame>(UGameplayStatics::LoadGameFromMemory(Payload));
	if (Data && Data->Version != GetDefault<UBuzSaveGame>()->Version)
	{
		UE_LOG(LogBuzuliyet, Warning, TEXT("Save slot has version %d (current %d); it is ignored."), Data->Version, GetDefault<UBuzSaveGame>()->Version);
		return nullptr;
	}
	return Data;
}

bool UBuzSaveSubsystem::HasSave() const
{
	return ReadSlot() != nullptr;
}

void UBuzSaveSubsystem::DeleteSave()
{
	IFileManager::Get().Delete(*SlotPath(), false, true, true);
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

	// written beside the slot and moved over it: quitting or crashing mid-write leaves the previous save whole
	TArray<uint8> Payload;
	bool bOk = UGameplayStatics::SaveGameToMemory(Data, Payload);
	if (bOk)
	{
		TArray<uint8> File;
		File.SetNumUninitialized(SaveHeaderBytes);
		const uint32 Magic = SaveMagic;
		const uint32 Crc = FCrc::MemCrc32(Payload.GetData(), Payload.Num());
		const uint32 Size = static_cast<uint32>(Payload.Num());
		FMemory::Memcpy(File.GetData(), &Magic, 4);
		FMemory::Memcpy(File.GetData() + 4, &Crc, 4);
		FMemory::Memcpy(File.GetData() + 8, &Size, 4);
		File.Append(Payload);
		const FString Final = SlotPath();
		const FString Temp = Final + TEXT(".tmp");
		bOk = FFileHelper::SaveArrayToFile(File, *Temp) && IFileManager::Get().Move(*Final, *Temp, true, true);
	}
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
	UBuzSaveGame* Data = ReadSlot();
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
