#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "BuzClimbPoint.generated.h"

class UBoxComponent;

/**
 * A scripted climb (GDD "Kapi problemleri": Tamirhane, ladder to the roof). Holding the interaction key at the foot of the ladder carries the player to
 * DestinationWorld over ClimbSeconds: input is ignored, the character is moved along a smoothed path and then released to land on the roof. The same actor
 * placed on the roof (destination: the ground) brings the player back down. No ladder physics, no climbing movement mode: nothing can snag.
 */
UCLASS()
class BUZULIYET_API ABuzClimbPoint : public AActor, public IBuzInteractable
{
	GENERATED_BODY()

public:
	ABuzClimbPoint();

	virtual void Tick(float DeltaSeconds) override;

	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual float GetHoldDuration_Implementation(AActor* Interactor) const override { return HoldSeconds; }
	virtual void Interact_Implementation(AActor* Interactor) override;

	/** Where the character's actor location ends up (world, cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Climb", meta = (MakeEditWidget = "true"))
	FVector DestinationWorld = FVector::ZeroVector;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Climb", meta = (ClampMin = "0.5"))
	float ClimbSeconds = 4.f;

	/** Seconds the key is held to start the climb. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Climb", meta = (ClampMin = "0.0"))
	float HoldSeconds = 1.f;

	UFUNCTION(BlueprintPure, Category = "Climb")
	bool IsClimbing() const { return bClimbing; }

protected:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Climb")
	TObjectPtr<UBoxComponent> Target;

private:
	void Finish();

	bool bClimbing = false;
	float Elapsed = 0.f;
	FVector Start = FVector::ZeroVector;
	TWeakObjectPtr<class ABuzuliyetCharacter> Climber;
};
