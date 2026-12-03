#pragma once

#include "CoreMinimal.h"
#include "Engine/GameInstance.h"
#include "BuzGameInstance.generated.h"

/** Carries the main menu's choice (new game or continue) into the town level. */
UCLASS()
class BUZULIYET_API UBuzGameInstance : public UGameInstance
{
	GENERATED_BODY()

public:
	/** Set by "Devam": the town restores the save slot instead of writing a fresh first checkpoint. */
	UPROPERTY(Transient, BlueprintReadWrite, Category = "Session")
	bool bContinueRequested = false;

	/** Set by "Yeni oyun": the town plays the opening cinematic before the wake-up. */
	UPROPERTY(Transient, BlueprintReadWrite, Category = "Session")
	bool bOpeningRequested = false;

	UFUNCTION(BlueprintCallable, Category = "Session")
	void StartNewGame();

	UFUNCTION(BlueprintCallable, Category = "Session")
	void ContinueGame();

	UFUNCTION(BlueprintCallable, Category = "Session")
	void ReturnToMainMenu();

	static const TCHAR* TownMap;
	static const TCHAR* MenuMap;
};
