#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "Save/BuzSaveable.h"
#include "BuzFuelTank.generated.h"

class UBuzItemDefinition;
class UStaticMeshComponent;

/**
 * The market storeroom's fuel tank (GDD "Parca toplama zinciri": fuel is drawn from the tank into a jerrycan). Holding the interaction key
 * with the empty can swaps it for a full one (the fuel part of the vehicle repair). The tank holds one can's worth; without a can an inner
 * voice line explains the problem without telling the solution.
 */
UCLASS()
class BUZULIYET_API ABuzFuelTank : public AActor, public IBuzInteractable, public IBuzSaveable
{
	GENERATED_BODY()

public:
	ABuzFuelTank();

	virtual void OnConstruction(const FTransform& Transform) override;

	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual float GetHoldDuration_Implementation(AActor* Interactor) const override;
	virtual void Interact_Implementation(AActor* Interactor) override;
	virtual FBuzArmsRequest GetArmsRequest_Implementation(AActor* Interactor) const override;
	virtual void SerializeSaveState(FArchive& Ar) override;

	UFUNCTION(BlueprintPure, Category = "Fuel")
	bool IsDrained() const { return bDrained; }

	/** Carried to be filled. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fuel")
	TObjectPtr<UBuzItemDefinition> EmptyCan;

	/** Given in exchange for the empty can. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fuel")
	TObjectPtr<UBuzItemDefinition> FullCan;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fuel", meta = (ClampMin = "0.5"))
	float FillSeconds = 6.f;

	/** Inner voice when the tank is tried without a can. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fuel")
	FName NeedsCanLine = TEXT("Tank_NeedsCan");

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Fuel")
	TObjectPtr<UStaticMeshComponent> Mesh;

private:
	bool HasCarried(AActor* Interactor, const UBuzItemDefinition* Item) const;
	void LoadMesh();

	bool bDrained = false;
};
