#pragma once

#include "CoreMinimal.h"
#include "Audio/BuzAudioTypes.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "BuzAudioLibrary.generated.h"

class UAudioComponent;

/**
 * Every game sound goes through here, so the mix is decided in one place: the cue table and base levels (DA_AudioSettings), the player's sliders
 * (UBuzGameUserSettings) and the world state (the storm intensity in the game state, whether the listener is indoors). Nothing keeps its own
 * copy of that state: each call reads it fresh (CLAUDE.md "tek kaynak").
 */
UCLASS()
class BUZULIYET_API UBuzAudioLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/** Category base level times the player's slider (master volume is applied by the audio device). */
	UFUNCTION(BlueprintPure, Category = "Audio")
	static float GetCategoryVolume(EBuzAudioCategory Category);

	/** 0-1 storm intensity (GameState.StormIntensity). */
	UFUNCTION(BlueprintPure, Category = "Audio", meta = (WorldContext = "WorldContext"))
	static float GetStormIntensity(const UObject* WorldContext);

	/** True while the player stands in a heated indoor volume. */
	UFUNCTION(BlueprintPure, Category = "Audio", meta = (WorldContext = "WorldContext"))
	static bool IsListenerIndoors(const UObject* WorldContext);

	/** A named cue at a place; the volume scale multiplies the cue's level (e.g. footstep strength). Returns null if the cue is unknown. */
	UFUNCTION(BlueprintCallable, Category = "Audio", meta = (WorldContext = "WorldContext"))
	static UAudioComponent* PlayCue(const UObject* WorldContext, FName CueName, FVector Location, float VolumeScale = 1.f);

	/** A named cue flat in the player's ears (UI, inner sounds, music). */
	UFUNCTION(BlueprintCallable, Category = "Audio", meta = (WorldContext = "WorldContext"))
	static UAudioComponent* PlayCue2D(const UObject* WorldContext, FName CueName, float VolumeScale = 1.f);

	/** A looping cue as a persistent component the caller keeps and updates with RefreshLoop. Starts silent; null if the cue is unknown. */
	UFUNCTION(BlueprintCallable, Category = "Audio", meta = (WorldContext = "WorldContext"))
	static UAudioComponent* StartLoop(const UObject* WorldContext, FName CueName);

	/** Like StartLoop, but a 3D loop riding on a component (a fire, a running engine); fades with distance through the default attenuation. */
	UFUNCTION(BlueprintCallable, Category = "Audio", meta = (WorldContext = "WorldContext"))
	static UAudioComponent* StartLoopAttached(const UObject* WorldContext, FName CueName, USceneComponent* Parent);

	/** Sets the loop's level to the cue and category level times Scale, with the storm and indoor behaviour of the cue; returns the level set (0 for an unknown cue). */
	UFUNCTION(BlueprintCallable, Category = "Audio", meta = (WorldContext = "WorldContext"))
	static float RefreshLoop(const UObject* WorldContext, UAudioComponent* Loop, FName CueName, float Scale = 1.f, float FadeSeconds = 0.25f);

	/** Level (before the cue's own) a sound of this kind should have right now: category level, storm muffle of muffled cues. */
	static float ComputeVolume(const UObject* WorldContext, const FBuzSoundCue& Cue, float VolumeScale);

private:
	static const FBuzSoundCue* FindCue(FName CueName);
	static USoundBase* PickSound(const FBuzSoundCue& Cue);
};
