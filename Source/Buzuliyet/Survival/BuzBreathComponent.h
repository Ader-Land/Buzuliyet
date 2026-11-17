#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BuzBreathComponent.generated.h"

class UBuzVitalsComponent;
class UCameraComponent;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;

/**
 * Visible breath vapour in cold air (GDD "Efektler": nefes buhari). A few soft translucent puffs leave the mouth on every
 * exhale and drift away in world space. Outdoors it is strongest; in an unheated room it is lighter; next to a lit fire it vanishes.
 * Placeholder look (translucent spheres); the final Niagara version comes with the effects pass.
 */
UCLASS(ClassGroup = (Survival), meta = (BlueprintSpawnableComponent))
class BUZULIYET_API UBuzBreathComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UBuzBreathComponent();

	void Initialize(UCameraComponent* InCamera, UBuzVitalsComponent* InVitals);

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Seconds between exhales in calm cold air. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Breath", meta = (ClampMin = "1.0"))
	float BreathPeriodSeconds = 3.6f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Breath", meta = (ClampMin = "0.2"))
	float PuffLifeSeconds = 1.9f;

	/** Strength used in an unheated room (outdoors is 1, next to a fire 0). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Breath", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float IndoorStrength = 0.55f;

	/** Mouth offset in camera space, cm (x forward, y right, z up). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Breath")
	FVector MouthOffset = FVector(22.f, 0.f, -11.f);

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Breath", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float PeakOpacity = 0.22f;

private:
	struct FPuff
	{
		TObjectPtr<UStaticMeshComponent> Mesh;
		TObjectPtr<UMaterialInstanceDynamic> Material;
		FVector Velocity = FVector::ZeroVector;
		float Age = 0.f;
		float Life = 0.f;
		float Strength = 0.f;
		bool bActive = false;
	};

	void Emit(float Strength, float Size);
	float ComputeStrength() const;

	TArray<FPuff> Puffs;
	float Clock = 0.f;
	float NextBreathAt = 1.5f;
	float SecondPuffAt = -1.f;
	float SecondStrength = 0.f;

	UPROPERTY(Transient)
	TObjectPtr<UCameraComponent> Camera;

	UPROPERTY(Transient)
	TObjectPtr<UBuzVitalsComponent> Vitals;
};
