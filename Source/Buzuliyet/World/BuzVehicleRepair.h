#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "Save/BuzSaveable.h"
#include "BuzVehicleRepair.generated.h"

class UBuzItemDefinition;
class UStaticMeshComponent;

/**
 * The half-finished tractor in the workshop (GDD "Parca takibi": the battery, the fuel and the ice-breaker blade are carried in the inventory, one
 * slot each, until they are fitted). Holding the key with a part in hand fits it (the part leaves the inventory and appears on the tractor, an inner-voice
 * line confirms). Once all three are on, VehicleReady is set. Then the finale (GDD "Final surus"): holding the key on the tractor cranks the engine
 * (it coughs twice, "Hadi... hadi."), it catches ("Calisti. Bitirdim Usta.") and a moment later the FinalDrive cinematic takes over. The state is saved.
 */
UCLASS()
class BUZULIYET_API ABuzVehicleRepair : public AActor, public IBuzInteractable, public IBuzSaveable
{
	GENERATED_BODY()

public:
	ABuzVehicleRepair();

	virtual void OnConstruction(const FTransform& Transform) override;

	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual float GetHoldDuration_Implementation(AActor* Interactor) const override;
	virtual void OnHoldTick_Implementation(AActor* Interactor, float DeltaSeconds) override;
	virtual void OnHoldCancelled_Implementation(AActor* Interactor) override;
	virtual void Interact_Implementation(AActor* Interactor) override;
	virtual FBuzArmsRequest GetArmsRequest_Implementation(AActor* Interactor) const override;
	virtual void SerializeSaveState(FArchive& Ar) override;

	/** The charged battery. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Repair")
	TObjectPtr<UBuzItemDefinition> BatteryItem;

	/** The full jerrycan. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Repair")
	TObjectPtr<UBuzItemDefinition> FuelItem;

	/** The finished ice-breaker blade. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Repair")
	TObjectPtr<UBuzItemDefinition> BladeItem;

	/** Seconds of holding to fit one part. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Repair", meta = (ClampMin = "0.0"))
	float FitSeconds = 2.5f;

	/** Seconds of holding the start key once the tractor is whole (the only player action of the finale). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Finale", meta = (ClampMin = "0.5"))
	float StartSeconds = 4.5f;

	/** Moments of the hold (seconds) where the engine coughs and dies again. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Finale")
	TArray<float> CoughTimes = { 0.9f, 2.6f };

	/** Seconds between the engine catching and the cinematic taking over (the "Calisti" line plays in it). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Finale", meta = (ClampMin = "0.0"))
	float CinematicDelay = 3.2f;

	/** Id of the finale cinematic (ABuzCinematicDirector). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Finale")
	FName FinaleCinematic = TEXT("FinalDrive");

	UFUNCTION(BlueprintPure, Category = "Repair")
	bool IsComplete() const { return bBattery && bFuel && bBlade; }

	UFUNCTION(BlueprintPure, Category = "Repair")
	bool HasBattery() const { return bBattery; }

	UFUNCTION(BlueprintPure, Category = "Repair")
	bool HasFuel() const { return bFuel; }

	UFUNCTION(BlueprintPure, Category = "Repair")
	bool HasBlade() const { return bBlade; }

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Repair")
	TObjectPtr<UStaticMeshComponent> Body;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Repair")
	TObjectPtr<UStaticMeshComponent> BatteryMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Repair")
	TObjectPtr<UStaticMeshComponent> FuelMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Repair")
	TObjectPtr<UStaticMeshComponent> BladeMesh;

private:
	/** The part this interactor would fit next (battery, then fuel, then blade), or null. */
	const UBuzItemDefinition* NextPart(AActor* Interactor) const;
	bool HasCarried(AActor* Interactor, const UBuzItemDefinition* Item) const;
	void LoadMeshes();
	void ApplyState();

	void Cough();
	void StartFinale();

	bool bBattery = false;
	bool bFuel = false;
	bool bBlade = false;

	/** The engine has caught; the finale is on its way (not saved: a load before the film starts the hold again). */
	bool bRunning = false;
	float HoldElapsed = 0.f;
	int32 CoughsDone = 0;
	FTimerHandle FinaleTimer;

	UPROPERTY(Transient)
	TObjectPtr<class UAudioComponent> EngineLoop;
};
