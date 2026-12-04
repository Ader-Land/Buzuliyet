#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "BuzSaveGame.generated.h"

USTRUCT()
struct FBuzSavedSlot
{
	GENERATED_BODY()

	UPROPERTY() FSoftObjectPath Item;
	UPROPERTY() int32 Count = 0;
	UPROPERTY() int32 Charges = 0;
};

USTRUCT()
struct FBuzSavedActor
{
	GENERATED_BODY()

	UPROPERTY() FString SaveId;
	UPROPERTY() FSoftClassPath ActorClass;
	UPROPERTY() FTransform Transform;
	UPROPERTY() bool bRuntime = false;
	UPROPERTY() TArray<uint8> Data;
};

/** The single save slot: player, world clock and every saveable actor. */
UCLASS()
class BUZULIYET_API UBuzSaveGame : public USaveGame
{
	GENERATED_BODY()

public:
	/** 2: story flags. 3: checksummed slot container (Phase 9). A slot with another version is not loaded: actor states have no per-field versioning. */
	UPROPERTY() int32 Version = 3;

	UPROPERTY() FTransform PlayerTransform;
	UPROPERTY() FRotator ControlRotation = FRotator::ZeroRotator;

	UPROPERTY() float Heat = 100.f;
	UPROPERTY() float Hunger = 100.f;
	UPROPERTY() float Thirst = 100.f;
	UPROPERTY() float Fatigue = 100.f;

	UPROPERTY() TArray<FBuzSavedSlot> Inventory;
	/** One entry per clothing slot; an empty path means nothing worn. */
	UPROPERTY() TArray<FSoftObjectPath> Worn;

	UPROPERTY() float GameTimeHours = 7.f;
	UPROPERTY() float StormClockSeconds = 0.f;
	UPROPERTY() float NextStormStartSeconds = 900.f;

	/** Voice lines already played, so the wake-up and one-shot thoughts never repeat after loading. */
	UPROPERTY() TArray<FName> PlayedVoiceLines;

	/** Story progress (ABuzuliyetGameState flags). */
	UPROPERTY() TArray<FName> StoryFlags;

	UPROPERTY() TArray<FBuzSavedActor> Actors;
};
