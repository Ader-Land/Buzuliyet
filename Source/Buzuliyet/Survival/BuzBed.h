#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "BuzBed.generated.h"

class UStaticMeshComponent;

/** A bed. Holding the interact key starts sleep when the player is warmed by a fire. */
UCLASS()
class BUZULIYET_API ABuzBed : public AActor, public IBuzInteractable
{
	GENERATED_BODY()

public:
	ABuzBed();

	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual float GetHoldDuration_Implementation(AActor* Interactor) const override { return HoldSeconds; }
	virtual void Interact_Implementation(AActor* Interactor) override;
	virtual FBuzArmsRequest GetArmsRequest_Implementation(AActor* Interactor) const override;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Bed", meta = (ClampMin = "0.0"))
	float HoldSeconds = 1.f;

	/** Story flag that must be set before this bed can be used (the family house bed after the midpoint); empty means always usable. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Bed")
	FName RequiredFlag;

protected:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Bed")
	TObjectPtr<UStaticMeshComponent> Mesh;
};
