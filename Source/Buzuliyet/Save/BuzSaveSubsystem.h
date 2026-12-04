#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "BuzSaveSubsystem.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE(FBuzOnSaveEvent);

class UBuzSaveGame;

/**
 * Reads and writes the single save slot and restores the world in place. The file is a small container (magic, CRC, size) around the
 * engine's serialized save game, written to a temporary file and moved over the old one, so a crash or quit while saving never leaves a
 * half-written slot, and a damaged or older file is refused instead of being read (the main menu then offers no "Devam et").
 */
UCLASS()
class BUZULIYET_API UBuzSaveSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	UFUNCTION(BlueprintCallable, Category = "Save")
	bool SaveGame();

	UFUNCTION(BlueprintCallable, Category = "Save")
	bool LoadGame();

	/** True when the slot exists, is intact and has the current save version. */
	UFUNCTION(BlueprintPure, Category = "Save")
	bool HasSave() const;

	UFUNCTION(BlueprintCallable, Category = "Save")
	void DeleteSave();

	UPROPERTY(BlueprintAssignable, Category = "Save")
	FBuzOnSaveEvent OnGameSaved;

	UPROPERTY(BlueprintAssignable, Category = "Save")
	FBuzOnSaveEvent OnGameLoaded;

	static const FString SlotName;

private:
	/** The slot file, or null when it is missing, damaged or from another save version. */
	UBuzSaveGame* ReadSlot() const;
	static FString SlotPath();
};
