#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BuzVitalsComponent.generated.h"

class UBuzSurvivalSettings;

UENUM(BlueprintType)
enum class EBuzMeter : uint8
{
	Heat,
	Hunger,
	Thirst,
	Fatigue
};

/** Result of the heat calculation, exposed for debugging and UI feedback. */
USTRUCT(BlueprintType)
struct FBuzHeatBreakdown
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly) bool bNearFire = false;
	UPROPERTY(BlueprintReadOnly) bool bIndoors = false;
	UPROPERTY(BlueprintReadOnly) float BaseLossPerMinute = 0.f;
	UPROPERTY(BlueprintReadOnly) float ClothingFactor = 1.f;
	UPROPERTY(BlueprintReadOnly) float NightFactor = 1.f;
	UPROPERTY(BlueprintReadOnly) float StormFactor = 1.f;
	UPROPERTY(BlueprintReadOnly) float StarvationFactor = 1.f;
	UPROPERTY(BlueprintReadOnly) float FatigueFactor = 1.f;
	/** Signed change per minute: negative while cooling, positive near fire. */
	UPROPERTY(BlueprintReadOnly) float RatePerMinute = 0.f;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE(FBuzOnDeath);

/**
 * Owns the four survival meters (heat, hunger, thirst, fatigue) and simulates them each tick.
 * Heat rule: base loss x (1 - clothing) x night x storm x starvation x fatigue (see GDD "Isi hesaplama kurali").
 */
UCLASS(ClassGroup = (Survival), meta = (BlueprintSpawnableComponent))
class BUZULIYET_API UBuzVitalsComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UBuzVitalsComponent();

	/** Must be called once by the owner before the first tick. */
	void Initialize(UBuzSurvivalSettings* InSettings);

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	UFUNCTION(BlueprintPure, Category = "Survival")
	float GetMeter(EBuzMeter Meter) const;

	UFUNCTION(BlueprintCallable, Category = "Survival")
	void SetMeter(EBuzMeter Meter, float NewValue);

	UFUNCTION(BlueprintCallable, Category = "Survival")
	void AddToMeter(EBuzMeter Meter, float Delta);

	/** 0 = no protection, 1 = full protection. Driven by the clothing component. */
	UFUNCTION(BlueprintCallable, Category = "Survival")
	void SetClothingProtection(float Protection01);

	UFUNCTION(BlueprintPure, Category = "Survival")
	float GetClothingProtection() const { return ClothingProtection; }

	/** Overlap-counted so nested or adjacent volumes work. */
	void AddIndoorOverlap();
	void RemoveIndoorOverlap();
	void AddFireOverlap();
	void RemoveFireOverlap();

	UFUNCTION(BlueprintPure, Category = "Survival")
	bool IsIndoors() const { return IndoorOverlaps > 0; }

	UFUNCTION(BlueprintPure, Category = "Survival")
	bool IsNearFire() const { return FireOverlaps > 0; }

	UFUNCTION(BlueprintPure, Category = "Survival")
	bool IsDead() const { return bDead; }

	/** Movement multiplier from fatigue. */
	UFUNCTION(BlueprintPure, Category = "Survival")
	float GetSpeedMultiplier() const;

	UFUNCTION(BlueprintPure, Category = "Survival")
	FBuzHeatBreakdown ComputeHeatBreakdown() const;

	/** Sets all four meters from a save and clears the dead flag. */
	void RestoreMeters(float InHeat, float InHunger, float InThirst, float InFatigue);

	/** Restores all meters to full and clears the dead flag (used by respawn). */
	UFUNCTION(BlueprintCallable, Category = "Survival")
	void ResetMeters();

	UPROPERTY(BlueprintAssignable, Category = "Survival")
	FBuzOnDeath OnDeath;

	/** Debug: simulation speed multiplier for fast testing. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Debug")
	float SimulationSpeed = 1.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Debug")
	bool bShowDebug = false;

	/** Freezes the meter simulation (used while sleeping so the night is not counted twice). */
	UPROPERTY(BlueprintReadWrite, Category = "Survival")
	bool bSimulationPaused = false;

protected:
	UPROPERTY(Transient)
	TObjectPtr<UBuzSurvivalSettings> Settings;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Survival")
	float Heat = 100.f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Survival")
	float Hunger = 100.f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Survival")
	float Thirst = 100.f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Survival")
	float Fatigue = 100.f;

	float ClothingProtection = 0.f;
	int32 IndoorOverlaps = 0;
	int32 FireOverlaps = 0;
	bool bDead = false;

private:
	float& MeterRef(EBuzMeter Meter);
	void DrawDebug(const FBuzHeatBreakdown& Breakdown) const;
};
