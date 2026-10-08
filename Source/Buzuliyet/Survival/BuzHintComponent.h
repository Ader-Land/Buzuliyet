#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BuzHintComponent.generated.h"

class UBuzSurvivalSettings;

/**
 * Tracks how long the player went without progress and raises a vague hint after the first delay and a
 * clearer one after the second (GDD: 90 s and 3 min). It never shows markers or maps.
 */
UCLASS(ClassGroup = (Survival), meta = (BlueprintSpawnableComponent))
class BUZULIYET_API UBuzHintComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UBuzHintComponent();

	void Initialize(UBuzSurvivalSettings* InSettings);

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Any step toward a goal (interaction, inventory change, clothing change) resets the idle timer. */
	UFUNCTION(BlueprintCallable, Category = "Hints")
	void NotifyProgress();

	/** Hint currently on screen, or empty. */
	UFUNCTION(BlueprintPure, Category = "Hints")
	FText GetActiveHint() const;

	UFUNCTION(BlueprintPure, Category = "Hints")
	float GetIdleSeconds() const { return IdleSeconds; }

	/** Debug: pretend the player has been idle for this many extra seconds. */
	UFUNCTION(BlueprintCallable, Category = "Hints")
	void AdvanceIdleForTesting(float Seconds);

private:
	UFUNCTION()
	void HandleProgress();

	void Raise(int32 Level);

	UPROPERTY(Transient)
	TObjectPtr<UBuzSurvivalSettings> Settings;

	float IdleSeconds = 0.f;
	int32 RaisedLevel = 0;
	int32 ActiveLevel = 0;
	float DisplayRemaining = 0.f;
};
