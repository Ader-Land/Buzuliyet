#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "Save/BuzSaveable.h"
#include "BuzGarageDoor.generated.h"

class UStaticMeshComponent;

/**
 * The workshop's main garage door (GDD "Kapi problemleri": Tamirhane, kesif ve tirmanma). It is frozen shut from outside: trying it only brings the
 * inner-voice line. It is opened from inside by the hand chain (ABuzGarageChain), which raises the door as its progress grows. The actor origin is
 * the bottom centre of the door; the mesh faces +X (the outside). Lifting is saved.
 */
UCLASS()
class BUZULIYET_API ABuzGarageDoor : public AActor, public IBuzInteractable, public IBuzSaveable
{
	GENERATED_BODY()

public:
	ABuzGarageDoor();

	virtual void OnConstruction(const FTransform& Transform) override;

	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual void Interact_Implementation(AActor* Interactor) override;
	virtual void SerializeSaveState(FArchive& Ar) override;

	/** 0 shut, 1 fully raised. */
	UFUNCTION(BlueprintCallable, Category = "Garage Door")
	void SetLift(float NewLift);

	UFUNCTION(BlueprintPure, Category = "Garage Door")
	float GetLift() const { return Lift; }

	UFUNCTION(BlueprintPure, Category = "Garage Door")
	bool IsOpen() const { return Lift >= 0.999f; }

	/** Height the door travels when fully raised (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Garage Door", meta = (ClampMin = "100.0"))
	float LiftHeight = 330.f;

	/** Inner voice when the frozen door is tried from outside. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Garage Door")
	FName FrozenLine = TEXT("Workshop_GarageFrozen");

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Garage Door")
	TObjectPtr<UStaticMeshComponent> Panel;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Garage Door")
	TObjectPtr<UStaticMeshComponent> Ice;

private:
	void LoadMeshes();
	void ApplyState();
	bool IsOutside(const AActor* Actor) const;

	float Lift = 0.f;
};
