#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BuzHintComponent.generated.h"

class UBuzSurvivalSettings;

/**
 * Tracks how long the player went without progress and, after the first delay and again after the second (GDD: 90 s and 3 min), lets Araz think
 * a vague and then a clearer hint aloud (DT_VoiceLines rows Hint_<Step>_1 / _2). The step comes from the story flags, the single source of progress;
 * the hint never appears as screen text and never shows a marker or a map.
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

	UFUNCTION(BlueprintPure, Category = "Hints")
	float GetIdleSeconds() const { return IdleSeconds; }

	/** The step the story waits for now ("Home", "Market", ... or empty when nothing is pending); decides which hint lines are said. */
	UFUNCTION(BlueprintPure, Category = "Hints")
	FName GetPendingStep() const;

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
};
