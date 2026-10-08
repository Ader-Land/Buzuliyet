#pragma once

#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "BuzSaveable.generated.h"

UINTERFACE(MinimalAPI)
class UBuzSaveable : public UInterface
{
	GENERATED_BODY()
};

/**
 * Implemented by world actors whose state must survive a save/load (fires, pickups, deployed stoves).
 * Level-placed actors are matched by SaveId (their object name); actors tagged BuzRuntime were spawned
 * during play and are recreated from their class on load.
 */
class BUZULIYET_API IBuzSaveable
{
	GENERATED_BODY()

public:
	static const FName RuntimeTag;
	/** Prefix of the tag that carries the original SaveId of a level actor that was respawned on load. */
	static const FString IdTagPrefix;

	virtual FString GetSaveId() const;

	/** Reads or writes the actor state; the same function serves both directions via Ar.IsLoading(). */
	virtual void SerializeSaveState(FArchive& Ar) {}

	/** Called after SerializeSaveState finished loading. */
	virtual void OnSaveStateLoaded() {}
};
