#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "Save/BuzSaveable.h"
#include "BuzGarageChain.generated.h"

class ABuzGarageDoor;
class UBoxComponent;
class UStaticMeshComponent;

/**
 * The hand chain on the inside wall that raises the workshop's garage door (a long hold, GDD: "iceriden manuel zincirle ana garaj kapisini acar,
 * basili tutma"). Like the market's jack the progress is kept when the key is let go; the door rises with it and the chain handle sinks as it is pulled.
 * When the pull is complete the GarageOpen story flag is set. Actor origin = the top of the chain (the hook).
 */
UCLASS()
class BUZULIYET_API ABuzGarageChain : public AActor, public IBuzInteractable, public IBuzSaveable
{
	GENERATED_BODY()

public:
	ABuzGarageChain();

	virtual void OnConstruction(const FTransform& Transform) override;

	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual float GetHoldDuration_Implementation(AActor* Interactor) const override;
	virtual float GetHoldResumeFraction_Implementation(AActor* Interactor) const override;
	virtual void OnHoldTick_Implementation(AActor* Interactor, float DeltaSeconds) override;
	virtual void Interact_Implementation(AActor* Interactor) override;
	virtual void SerializeSaveState(FArchive& Ar) override;

	/** The door this chain raises. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Chain")
	TObjectPtr<ABuzGarageDoor> Door;

	/** Seconds of holding for the whole pull. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Chain", meta = (ClampMin = "1.0"))
	float PullSeconds = 12.f;

	UFUNCTION(BlueprintPure, Category = "Chain")
	float GetProgress() const { return Progress; }

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Chain")
	TObjectPtr<UStaticMeshComponent> Mesh;

private:
	void LoadMesh();
	void Apply();

	float Progress = 0.f;
	/** Seconds until the next chain rattle while the pull is held. */
	float ChainSoundTimer = 0.f;
};
