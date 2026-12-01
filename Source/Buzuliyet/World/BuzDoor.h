#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "Save/BuzSaveable.h"
#include "BuzDoor.generated.h"

class UStaticMeshComponent;

/**
 * A hinged door leaf. The actor origin is the hinge; the mesh extends along local +X from it, so yaw 0 is closed.
 * It swings away from whoever opens it. A locked door stays shut until something calls SetLocked(false)
 * (frozen doors and keyed doors are driven from the region logic, not from here).
 */
UCLASS()
class BUZULIYET_API ABuzDoor : public AActor, public IBuzInteractable, public IBuzSaveable
{
	GENERATED_BODY()

public:
	ABuzDoor();

	virtual void Tick(float DeltaSeconds) override;

	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual void Interact_Implementation(AActor* Interactor) override;
	virtual void SerializeSaveState(FArchive& Ar) override;

	UFUNCTION(BlueprintPure, Category = "Door")
	bool IsOpen() const { return bOpen; }

	UFUNCTION(BlueprintPure, Category = "Door")
	bool IsLocked() const { return bLocked; }

	UFUNCTION(BlueprintCallable, Category = "Door")
	void SetLocked(bool bNewLocked) { bLocked = bNewLocked; }

	/** Opens away from FromActor (or in the default direction when null). */
	UFUNCTION(BlueprintCallable, Category = "Door")
	void Open(AActor* FromActor);

	UFUNCTION(BlueprintCallable, Category = "Door")
	void Close();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Door", meta = (ClampMin = "10.0", ClampMax = "170.0"))
	float OpenAngleDegrees = 100.f;

	/** Degrees per second the leaf turns. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Door", meta = (ClampMin = "10.0"))
	float SwingSpeed = 160.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Door")
	bool bLocked = false;

	/** Starting state; also what a save made before any change restores. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Door")
	bool bStartsOpen = false;

	/** Inner-voice line when a locked door is tried (empty: silent). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Door")
	FName LockedLine;

	/** Swing direction used when opened without an interactor: +1 or -1. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Door")
	float DefaultSwingSign = 1.f;

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Door")
	TObjectPtr<UStaticMeshComponent> Leaf;

private:
	void SetOpenImmediately(bool bNewOpen);

	bool bOpen = false;
	float TargetYaw = 0.f;
	float SwingSign = 1.f;
};
