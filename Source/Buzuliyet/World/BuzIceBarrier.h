#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Save/BuzSaveable.h"
#include "BuzIceBarrier.generated.h"

class UStaticMeshComponent;

/**
 * A heap of ice that closes a road until it is cleared (GDD: the workshop and exit road open after the
 * midpoint). Whatever clears it calls Open(); the state is saved with the game.
 */
UCLASS()
class BUZULIYET_API ABuzIceBarrier : public AActor, public IBuzSaveable
{
	GENERATED_BODY()

public:
	ABuzIceBarrier();

	virtual void SerializeSaveState(FArchive& Ar) override;

	UFUNCTION(BlueprintPure, Category = "Barrier")
	bool IsOpen() const { return bOpen; }

	/** Removes the barrier: it disappears and stops blocking. */
	UFUNCTION(BlueprintCallable, Category = "Barrier")
	void Open();

	/** Closes it again (used when a save made before the barrier opened is loaded). */
	UFUNCTION(BlueprintCallable, Category = "Barrier")
	void Close();

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Barrier")
	TObjectPtr<UStaticMeshComponent> Mesh;

private:
	void ApplyState();

	bool bOpen = false;
};
