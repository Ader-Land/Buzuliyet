#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameStateBase.h"
#include "BuzuliyetGameState.generated.h"

/**
 * Single source of truth for world conditions read by survival, audio, visibility and lighting.
 * Phase 2 (weather/time) drives these values; Phase 1 sets them by hand for testing.
 */
UCLASS()
class BUZULIYET_API ABuzuliyetGameState : public AGameStateBase
{
	GENERATED_BODY()

public:
	/** In-game clock, 0-24 hours. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "World")
	float GameTimeHours = 8.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "World")
	bool bIsNight = false;

	/** Moves the clock forward (used by sleep) and wraps at 24. */
	UFUNCTION(BlueprintCallable, Category = "World")
	void AdvanceGameTime(float Hours);

	/** Storm intensity, 0 (none) to 1 (full whiteout). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "World", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float StormIntensity = 0.f;
};
