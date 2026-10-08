#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "BuzSaveSubsystem.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE(FBuzOnSaveEvent);

/** Reads and writes the single save slot and restores the world in place. */
UCLASS()
class BUZULIYET_API UBuzSaveSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	UFUNCTION(BlueprintCallable, Category = "Save")
	bool SaveGame();

	UFUNCTION(BlueprintCallable, Category = "Save")
	bool LoadGame();

	UFUNCTION(BlueprintPure, Category = "Save")
	bool HasSave() const;

	UFUNCTION(BlueprintCallable, Category = "Save")
	void DeleteSave();

	UPROPERTY(BlueprintAssignable, Category = "Save")
	FBuzOnSaveEvent OnGameSaved;

	UPROPERTY(BlueprintAssignable, Category = "Save")
	FBuzOnSaveEvent OnGameLoaded;

	static const FString SlotName;
};
