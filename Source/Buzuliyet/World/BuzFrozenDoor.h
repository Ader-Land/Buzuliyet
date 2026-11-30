#pragma once

#include "CoreMinimal.h"
#include "World/BuzDoor.h"
#include "BuzFrozenDoor.generated.h"

class UBuzItemDefinition;

/**
 * A door jammed shut by ice from outside (GDD "Kapi problemleri": Araz's own door). Pouring hot water along its edge melts the
 * ice and the door opens. It can also demand a carried item first (the hand radio: Araz does not leave without it).
 * Wrong attempts only trigger an inner-voice line; nothing on screen explains the solution.
 */
UCLASS()
class BUZULIYET_API ABuzFrozenDoor : public ABuzDoor
{
	GENERATED_BODY()

public:
	ABuzFrozenDoor();

	virtual void Tick(float DeltaSeconds) override;

	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual float GetHoldDuration_Implementation(AActor* Interactor) const override;
	virtual void Interact_Implementation(AActor* Interactor) override;
	virtual FBuzArmsRequest GetArmsRequest_Implementation(AActor* Interactor) const override;
	virtual void SerializeSaveState(FArchive& Ar) override;

	UFUNCTION(BlueprintPure, Category = "Frozen Door")
	bool IsFrozen() const { return bFrozen; }

	/** Item poured on the ice (hot water). One is consumed; its ReplacementOnUse (the empty cup) goes back to the inventory. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Frozen Door")
	TObjectPtr<UBuzItemDefinition> ThawItem;

	/** Must be carried before the door can be worked on at all (the hand radio); empty means no requirement. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Frozen Door")
	TObjectPtr<UBuzItemDefinition> RequiredItem;

	/** Inner-voice line when the required item is missing. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Frozen Door")
	FName MissingItemLine = TEXT("Radio_Missing");

	/** Inner-voice line when Araz tries the frozen door without hot water. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Frozen Door")
	FName StuckLine = TEXT("Door_Stuck");

	/** Radio lines queued once after the ice has melted and the door opened (Broadcast 2: first time leaving the house). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Frozen Door")
	TArray<FName> LinesAfterOpen;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Frozen Door", meta = (ClampMin = "0.0"))
	float LinesDelaySeconds = 2.5f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Frozen Door", meta = (ClampMin = "0.0"))
	float ThawHoldSeconds = 2.5f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Frozen Door", meta = (ClampMin = "0.5"))
	float MeltSeconds = 4.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Frozen Door")
	bool bFrozen = true;

protected:
	virtual void BeginPlay() override;
	virtual void OnConstruction(const FTransform& Transform) override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Frozen Door")
	TObjectPtr<UStaticMeshComponent> IceEdge;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Frozen Door")
	TObjectPtr<UStaticMeshComponent> IceSill;

private:
	bool HasCarried(AActor* Interactor, const UBuzItemDefinition* Item) const;
	void Say(AActor* Interactor, FName Line);
	void ApplyIceScale(float Alpha);
	/** Swaps the gray-box cubes for SM_DoorIce_Edge/Sill when they exist (and sets the ice material). */
	void UseIceMeshes();

	/** Full-ice scale of each strip: the cube's stretch, or 1 for the modelled meshes. */
	FVector EdgeBaseScale = FVector(0.12f, 0.15f, 2.08f);
	FVector SillBaseScale = FVector(0.9f, 0.15f, 0.12f);
	void FinishThaw();
	void QueueAfterOpenLines();

	bool bMelting = false;
	float MeltTimer = 0.f;
	TWeakObjectPtr<AActor> Thawer;
	FTimerHandle LinesTimer;
};
