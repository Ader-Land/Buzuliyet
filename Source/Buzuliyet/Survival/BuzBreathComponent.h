#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BuzBreathComponent.generated.h"

class UBuzVitalsComponent;
class UCameraComponent;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;

/**
 * Visible breath vapour in cold air (GDD "Efektler": nefes buhari). Every exhale releases a few soft wisps (camera-facing
 * cards with M_BreathPuff: noisy, soft-edged, depth-faded) that leave the mouth, slow down, rise, swell and fade in world
 * space. Outdoors it is strongest; in an unheated room it is lighter; next to a lit fire it vanishes.
 * (The first version used translucent spheres, which read as a hard white ball.)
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

	/** Peak opacity of one wisp; an exhale stacks WispsPerBreath of them. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Breath", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float PeakOpacity = 0.16f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Breath", meta = (ClampMin = "1", ClampMax = "6"))
	int32 WispsPerBreath = 3;

	/** Wisp size (cm) as it leaves the mouth and when it has fully spread. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Breath", meta = (ClampMin = "1.0"))
	float StartSize = 10.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Breath", meta = (ClampMin = "1.0"))
	float EndSize = 48.f;

private:
	struct FPuff
	{
		TObjectPtr<UStaticMeshComponent> Mesh;
		TObjectPtr<UMaterialInstanceDynamic> Material;
		FVector Velocity = FVector::ZeroVector;
		float Age = 0.f;
		float Life = 0.f;
		float Strength = 0.f;
		float SizeScale = 1.f;
		float Spin = 0.f;
		float SpinRate = 0.f;
		bool bActive = false;
	};

	void Emit(float Strength, float SizeScale);
	void FaceCamera(FPuff& Puff, float SizeCm) const;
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
