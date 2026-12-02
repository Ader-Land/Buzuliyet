#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "Save/BuzSaveable.h"
#include "BuzPickupActor.generated.h"

class UBuzItemDefinition;
class UStaticMeshComponent;

/** An item lying in the world. Interacting moves it into the player's inventory. */
UCLASS()
class BUZULIYET_API ABuzPickupActor : public AActor, public IBuzInteractable, public IBuzSaveable
{
	GENERATED_BODY()

public:
	ABuzPickupActor();

	virtual void OnConstruction(const FTransform& Transform) override;

	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual float GetHoldDuration_Implementation(AActor* Interactor) const override { return HoldSeconds; }
	virtual void Interact_Implementation(AActor* Interactor) override;
	virtual FBuzArmsRequest GetArmsRequest_Implementation(AActor* Interactor) const override;
	virtual void SerializeSaveState(FArchive& Ar) override;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pickup")
	TObjectPtr<UBuzItemDefinition> Item;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pickup", meta = (ClampMin = "1"))
	int32 Count = 1;

	/** Seconds the key must be held to take the item; 0 is instant. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pickup", meta = (ClampMin = "0.0"))
	float HoldSeconds = 0.f;

	/** Charges of a charged item that was dropped (a lighter keeps what it had); -1 means the item's default. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pickup")
	int32 Charges = -1;

	/** Story flag set when the item is taken (the father's pickaxe); empty means none. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pickup")
	FName FlagOnPickup;

protected:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Pickup")
	TObjectPtr<UStaticMeshComponent> Mesh;
};
