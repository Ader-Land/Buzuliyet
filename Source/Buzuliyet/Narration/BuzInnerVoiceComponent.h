#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BuzInnerVoiceComponent.generated.h"

class UBuzInventoryComponent;
class UBuzItemDefinition;
class UBuzNarrationComponent;
class UBuzSurvivalSettings;
class UBuzVitalsComponent;

/**
 * Araz's inner voice about his own state and the moments of the day (GDD "Anlatim"): the cold and its thresholds, hunger, thirst and fatigue,
 * nightfall, the storm warning and the storm, the first fire, the first hot can, the first piece of clothing, the nearly empty lighter, the charged
 * battery and the full fuel can, and the resolve after the midpoint. It only watches the single sources (vitals, inventory, game state) and queues
 * DT_VoiceLines rows on the narration component; every line is "once", so the played set keeps it from nagging. Place-bound thoughts (the square,
 * the hospital, the workshop) are ABuzStoryTrigger zones in the level. Thresholds come from DA_SurvivalSettings ("Inner Voice").
 */
UCLASS(ClassGroup = (Narration), meta = (BlueprintSpawnableComponent))
class BUZULIYET_API UBuzInnerVoiceComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UBuzInnerVoiceComponent();

	void Initialize(UBuzSurvivalSettings* InSettings);

	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Seconds between two looks at the world state. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Inner Voice", meta = (ClampMin = "0.1"))
	float CheckInterval = 0.5f;

private:
	UFUNCTION()
	void HandleInventoryChanged();

	UFUNCTION()
	void HandleStoryFlag(FName Flag);

	void Check();
	void Say(FName Line, float DelaySeconds = 0.f);

	UPROPERTY(Transient)
	TObjectPtr<UBuzSurvivalSettings> Settings;

	UPROPERTY(Transient)
	TObjectPtr<UBuzItemDefinition> HotCanItem;
	UPROPERTY(Transient)
	TObjectPtr<UBuzItemDefinition> ChargedBatteryItem;
	UPROPERTY(Transient)
	TObjectPtr<UBuzItemDefinition> FullFuelItem;
	UPROPERTY(Transient)
	TObjectPtr<UBuzItemDefinition> LighterItem;

	struct FPending
	{
		FName Line;
		float Remaining = 0.f;
	};
	TArray<FPending> Pending;

	float CheckTimer = 0.f;
	bool bBound = false;
	bool bWasCold = false;
	bool bInventoryDirty = true;
};
