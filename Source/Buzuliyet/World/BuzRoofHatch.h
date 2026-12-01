#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "BuzRoofHatch.generated.h"

class UStaticMeshComponent;

/**
 * The workshop's roof window (GDD: the player climbs onto the roof and gets in through the skylight). "Iceri gir" fades the screen out, drops the
 * player at InsideWorld (beside the garage door's chain) and fades back in. One way: the way out is the garage door once it is chained open.
 */
UCLASS()
class BUZULIYET_API ABuzRoofHatch : public AActor, public IBuzInteractable
{
	GENERATED_BODY()

public:
	ABuzRoofHatch();

	virtual void OnConstruction(const FTransform& Transform) override;

	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual float GetHoldDuration_Implementation(AActor* Interactor) const override { return HoldSeconds; }
	virtual void Interact_Implementation(AActor* Interactor) override;

	/** Where the player lands inside (world, cm; the character's actor location). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hatch", meta = (MakeEditWidget = "true"))
	FVector InsideWorld = FVector::ZeroVector;

	/** Yaw the player faces after dropping in. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hatch")
	float InsideYaw = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hatch", meta = (ClampMin = "0.0"))
	float HoldSeconds = 1.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hatch", meta = (ClampMin = "0.1"))
	float FadeSeconds = 0.6f;

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Hatch")
	TObjectPtr<UStaticMeshComponent> Mesh;

private:
	void LoadMesh();
	void DropIn();

	TWeakObjectPtr<class ABuzuliyetCharacter> Entering;
	FTimerHandle FadeTimer;
};
