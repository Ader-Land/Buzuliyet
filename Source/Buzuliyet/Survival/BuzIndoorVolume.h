#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Survival/BuzVitalsComponent.h"
#include "BuzIndoorVolume.generated.h"

class UBoxComponent;

/**
 * Marks a region as sheltered. With bAffectsPlayerHeat the player inside it uses the indoor heat model
 * (no storm effect, low heat loss). Without it the region only shelters fires from the wind (e.g. a doorway alcove).
 */
UCLASS()
class BUZULIYET_API ABuzIndoorVolume : public AActor
{
	GENERATED_BODY()

public:
	ABuzIndoorVolume();

	/** True when the point lies inside any such volume. bIndoorOnly skips wind-shelter-only volumes. */
	static bool IsPointSheltered(const UWorld* World, const FVector& Point, bool bIndoorOnly);

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Volume")
	bool bAffectsPlayerHeat = true;

protected:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Volume")
	TObjectPtr<UBoxComponent> Box;

	UFUNCTION()
	void OnBeginOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor, UPrimitiveComponent* OtherComp,
		int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);

	UFUNCTION()
	void OnEndOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor, UPrimitiveComponent* OtherComp,
		int32 OtherBodyIndex);

	virtual void BeginPlay() override;

	/** Players currently inside, so enter/exit counts never double up. */
	TSet<TWeakObjectPtr<UBuzVitalsComponent>> Occupants;
};
