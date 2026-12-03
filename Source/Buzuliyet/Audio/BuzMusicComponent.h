#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BuzMusicComponent.generated.h"

class UAudioComponent;

/**
 * The game's three pieces of music (GDD "Muzik tetikleri"; silence is the rule, music comes only at the critical moments): the empty house after
 * the parents' message (MessageHeard) that fades slowly once Araz leaves (Midpoint), and the finale when the way out opens (ExitOpen) that lasts
 * into the epilogue. The opening piece belongs to the opening cinematic (Phase 8), which calls PlayMusic. The story flags in the game state are
 * the only trigger; while someone speaks (inner voice, radio, a recording) the music steps back. Cues: music_opening, music_empty_house, music_final.
 */
UCLASS(ClassGroup = (Audio), meta = (BlueprintSpawnableComponent))
class BUZULIYET_API UBuzMusicComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UBuzMusicComponent();

	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Starts a music cue from its beginning (the one playing fades out). */
	UFUNCTION(BlueprintCallable, Category = "Music")
	void PlayMusic(FName CueName, float FadeInSeconds = 2.f);

	/** Fades the music out. */
	UFUNCTION(BlueprintCallable, Category = "Music")
	void StopMusic(float FadeOutSeconds = 3.f);

	/** Cue playing now (None when silent). */
	UFUNCTION(BlueprintPure, Category = "Music")
	FName GetCurrentMusic() const { return CurrentCue; }

	/** Debug/test: the level last set ("music_empty_house 0.42 ducked"). */
	UFUNCTION(BlueprintPure, Category = "Music")
	FString GetDebugState() const;

	/** Share of the music left while someone speaks. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Music", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float DuckScale = 0.4f;

	/** Seconds the empty-house piece takes to die away after Araz leaves the house. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Music", meta = (ClampMin = "0.0"))
	float MidpointFadeSeconds = 12.f;

private:
	UFUNCTION()
	void HandleStoryFlag(FName Flag);

	UPROPERTY(Transient)
	TObjectPtr<UAudioComponent> Current;

	FName CurrentCue;
	float FadeInLeft = 0.f;
	float LastLevel = 0.f;
	float SinceApply = 0.f;
	float PendingFade = 0.f;
	bool bDucked = false;
	bool bBound = false;
};
