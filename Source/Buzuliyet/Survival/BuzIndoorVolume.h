#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Survival/BuzVitalsComponent.h"
#include "BuzIndoorVolume.generated.h"

class UBoxComponent;

/**
 * Marks a region as sheltered. With bAffectsPlayerHeat the player inside it uses the indoor heat model
 * (no storm effect, low heat loss). Without it the region only shelters fires from the wind (e.g. a doorway alcove).
 * The player is polled instead of relying on overlap events, which are unreliable for actors that start inside.
 */
UCLASS()
class BUZULIYET_API ABuzIndoorVolume : public AActor
{
	GENERATED_BODY()

public:
	ABuzIndoorVolume();

	virtual void Tick(float DeltaSeconds) override;

	/** True when the point lies inside any such volume. bIndoorOnly skips wind-shelter-only volumes. */
	static bool IsPointSheltered(const UWorld* World, const FVector& Point, bool bIndoorOnly);

	UFUNCTION(BlueprintPure, Category = "Volume")
	bool Contains(const FVector& Point) const;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Volume")
	bool bAffectsPlayerHeat = true;

	/** Story flag that heats the whole volume (the hospital while the generator runs): while it is set the player inside is warmed as if
	 *  standing at a fire (recovery, sleep allowed). Empty means the volume is never a heat source by itself. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Volume")
	FName WarmFlag;

protected:
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Volume")
	TObjectPtr<UBoxComponent> Box;

	/** Players currently inside, so enter/exit counts never double up. */
	TSet<TWeakObjectPtr<UBuzVitalsComponent>> Occupants;

	/** Players currently counted as warmed by WarmFlag, so the fire count never leaks. */
	TSet<TWeakObjectPtr<UBuzVitalsComponent>> Warmed;
};
