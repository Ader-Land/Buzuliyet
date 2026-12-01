#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Save/BuzSaveable.h"
#include "BuzStoryTrigger.generated.h"

/**
 * A one-shot zone for story beats: when the player stands inside it (a position query, not an overlap) and RequiredFlag is set, it queues
 * its lines and sets SetFlag, once. Used for the first step into the family house (inner voice) and for leaving it after the recorded
 * message (the midpoint and Broadcast 5). The zone has no collision and no mesh.
 */
UCLASS()
class BUZULIYET_API ABuzStoryTrigger : public AActor, public IBuzSaveable
{
	GENERATED_BODY()

public:
	ABuzStoryTrigger();

	virtual void Tick(float DeltaSeconds) override;
	virtual void SerializeSaveState(FArchive& Ar) override;

	/** Half-size of the zone in cm around the actor's location, in the actor's frame. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trigger")
	FVector Extent = FVector(150.f, 150.f, 150.f);

	/** Flag that must already be set; empty means none. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trigger")
	FName RequiredFlag;

	/** Flag set when the trigger fires; empty means none. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trigger")
	FName SetFlag;

	/** Lines queued when it fires (DT_VoiceLines rows). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trigger")
	TArray<FName> Lines;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Trigger")
	bool bFired = false;

protected:
	virtual void BeginPlay() override;
};
