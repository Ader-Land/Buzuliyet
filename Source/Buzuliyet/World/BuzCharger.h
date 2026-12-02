#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "Save/BuzSaveable.h"
#include "BuzCharger.generated.h"

class UAudioComponent;
class UBuzItemDefinition;
class UPointLightComponent;
class UStaticMeshComponent;

/**
 * The hospital's battery charger (GDD "Parca toplama zinciri": the battery is charged about 60 s once the generator runs; meanwhile the player
 * warms up in the hospital or listens to a recording). The flat battery is clamped on, the charge runs while PowerFlag is set, then the charged
 * battery can be taken (it sets BatteryCharged). Charging is saved, so leaving and coming back keeps the progress.
 */
UCLASS()
class BUZULIYET_API ABuzCharger : public AActor, public IBuzInteractable, public IBuzSaveable
{
	GENERATED_BODY()

public:
	ABuzCharger();

	virtual void Tick(float DeltaSeconds) override;
	virtual void OnConstruction(const FTransform& Transform) override;

	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual void Interact_Implementation(AActor* Interactor) override;
	virtual FBuzArmsRequest GetArmsRequest_Implementation(AActor* Interactor) const override;
	virtual void SerializeSaveState(FArchive& Ar) override;

	/** The flat battery taken from the player. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Charger")
	TObjectPtr<UBuzItemDefinition> FlatBattery;

	/** The charged battery handed back. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Charger")
	TObjectPtr<UBuzItemDefinition> ChargedBattery;

	/** Seconds of power the charge needs (GDD: about 60). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Charger", meta = (ClampMin = "1.0"))
	float ChargeSeconds = 60.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Charger")
	FName PowerFlag = TEXT("GeneratorOn");

	UFUNCTION(BlueprintPure, Category = "Charger")
	bool IsCharging() const { return bHasBattery && !bDone; }

	UFUNCTION(BlueprintPure, Category = "Charger")
	bool IsDone() const { return bDone; }

	/** 0..1 */
	UFUNCTION(BlueprintPure, Category = "Charger")
	float GetChargeFraction() const { return FMath::Clamp(Charged / FMath::Max(ChargeSeconds, 1.f), 0.f, 1.f); }

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Charger")
	TObjectPtr<UStaticMeshComponent> Body;

	/** The battery standing on the charger while it charges. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Charger")
	TObjectPtr<UStaticMeshComponent> BatteryMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Charger")
	TObjectPtr<UPointLightComponent> StatusLight;

private:
	bool IsPowered() const;
	bool HasCarried(AActor* Interactor, const UBuzItemDefinition* Item) const;
	void Say(AActor* Interactor, FName Line) const;
	void LoadMeshes();
	void ApplyState();

	bool bHasBattery = false;
	bool bDone = false;
	float Charged = 0.f;

	/** The hum while a battery is really charging (cue "charger_hum"); silent otherwise. */
	UPROPERTY(Transient)
	TObjectPtr<UAudioComponent> HumLoop;
	bool bHumOn = false;
};
