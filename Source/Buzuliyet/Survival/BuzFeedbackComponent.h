#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BuzFeedbackComponent.generated.h"

class UBuzSurvivalSettings;
class UBuzVitalsComponent;
class UCameraComponent;
class UMaterialInstanceDynamic;

/**
 * Turns meter values into screen feedback on the player camera: cold tint and darkened edges,
 * shivering, desaturation when starving, and heavy eyes when tired. All levels are 0-1.
 */
UCLASS(ClassGroup = (Survival), meta = (BlueprintSpawnableComponent))
class BUZULIYET_API UBuzFeedbackComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UBuzFeedbackComponent();

	void Initialize(UBuzSurvivalSettings* InSettings, UCameraComponent* InCamera, UBuzVitalsComponent* InVitals);

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	UFUNCTION(BlueprintPure, Category = "Feedback")
	float GetColdLevel() const { return ColdLevel; }

	UFUNCTION(BlueprintPure, Category = "Feedback")
	float GetStarveLevel() const { return StarveLevel; }

	UFUNCTION(BlueprintPure, Category = "Feedback")
	float GetFatigueLevel() const { return FatigueLevel; }

	/** Peak camera shake in degrees; 0 when warm. */
	UFUNCTION(BlueprintPure, Category = "Feedback")
	float GetShiverDegrees() const { return ShiverDegrees; }

private:
	UPROPERTY(Transient)
	TObjectPtr<UBuzSurvivalSettings> Settings;

	UPROPERTY(Transient)
	TObjectPtr<UCameraComponent> Camera;

	UPROPERTY(Transient)
	TObjectPtr<UBuzVitalsComponent> Vitals;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> FrostMaterial;

	float ColdLevel = 0.f;
	float StarveLevel = 0.f;
	float FatigueLevel = 0.f;
	float ShiverDegrees = 0.f;
	float Clock = 0.f;
};
