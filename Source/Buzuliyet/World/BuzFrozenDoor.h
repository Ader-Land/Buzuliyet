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

	/** Heat mode (the family house door, GDD "Kapi problemleri"): hot water does nothing; the ice melts while a burning fire source stands
	 *  within ThawRadius of the door for HeatThawSeconds. The progress is kept (and shown as the ice thinning) and slowly lost while no fire burns. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Frozen Door|Heat")
	bool bHeatThaw = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Frozen Door|Heat", meta = (ClampMin = "1.0"))
	float HeatThawSeconds = 45.f;

	/** Distance in cm between the door and a burning fire source that counts as heating the ice. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Frozen Door|Heat", meta = (ClampMin = "50.0"))
	float ThawRadius = 250.f;

	/** Progress lost per second without a fire, as a fraction of the gain rate. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Frozen Door|Heat", meta = (ClampMin = "0.0"))
	float HeatLossRatio = 0.4f;

	/** Story flag set when the ice has melted (empty means none). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Frozen Door")
	FName FlagOnOpen;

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
	void PollHeat();

	FTimerHandle HeatTimer;
	float HeatProgress = 0.f;

	bool bMelting = false;
	float MeltTimer = 0.f;
	TWeakObjectPtr<AActor> Thawer;
	FTimerHandle LinesTimer;
};
