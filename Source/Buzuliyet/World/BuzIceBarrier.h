#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "Save/BuzSaveable.h"
#include "BuzIceBarrier.generated.h"

class UBuzItemDefinition;
class UStaticMeshComponent;

/**
 * A heap of ice that closes a road until it is cleared (GDD: the workshop and exit road open after the
 * midpoint). Whatever clears it calls Open(); the state is saved with the game.
 */
UCLASS()
class BUZULIYET_API ABuzIceBarrier : public AActor, public IBuzSaveable, public IBuzInteractable
{
	GENERATED_BODY()

public:
	ABuzIceBarrier();

	virtual void SerializeSaveState(FArchive& Ar) override;

	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual float GetHoldDuration_Implementation(AActor* Interactor) const override;
	virtual void Interact_Implementation(AActor* Interactor) override;
	virtual FBuzArmsRequest GetArmsRequest_Implementation(AActor* Interactor) const override;

	/** Whether a tool can clear it at all. The exit wall stays false: only the finale (Phase 8) opens it. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Barrier")
	bool bClearableWithTool = false;

	/** Carried to dig it out (the father's pickaxe). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Barrier")
	TObjectPtr<UBuzItemDefinition> ToolItem;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Barrier", meta = (ClampMin = "0.5"))
	float DigSeconds = 8.f;

	/** The tool leaves the inventory once the heap is cleared (it is not needed again; frees a slot for the vehicle parts). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Barrier")
	bool bConsumeTool = true;

	/** Story flag that must be set before the heap can be cleared (the midpoint); empty means none. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Barrier")
	FName RequiredFlag;

	/** Story flag set once it is cleared; empty means none. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Barrier")
	FName FlagOnOpen;

	/** Inner voice when it is tried without the tool (or before the midpoint). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Barrier")
	FName NeedsToolLine = TEXT("Barrier_NeedsTool");

	UFUNCTION(BlueprintPure, Category = "Barrier")
	bool IsOpen() const { return bOpen; }

	/** Removes the barrier: it disappears and stops blocking. */
	UFUNCTION(BlueprintCallable, Category = "Barrier")
	void Open();

	/** Closes it again (used when a save made before the barrier opened is loaded). */
	UFUNCTION(BlueprintCallable, Category = "Barrier")
	void Close();

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Barrier")
	TObjectPtr<UStaticMeshComponent> Mesh;

private:
	void ApplyState();
	bool HasTool(AActor* Interactor) const;
	bool FlagReady() const;

	bool bOpen = false;
};
