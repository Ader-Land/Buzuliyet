#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "BuzAudioTypes.generated.h"

class USoundAttenuation;
class USoundBase;

/** The mix categories (GDD "Ses karisimi": silence-heavy mix, the storm muffles). The player's volume sliders act on these. */
UENUM(BlueprintType)
enum class EBuzAudioCategory : uint8
{
	/** Wind, snow, room tone, ice creaks, footsteps and breath: the world's own sound (slider: effects). */
	Ambience,
	/** Doors, shutters, fire, machines, pickups (slider: effects). */
	Effects,
	/** Inner voice, recordings (slider: voice). */
	Voice,
	/** The hand radio and its static (slider: voice). */
	Radio,
	/** The three music tracks (slider: music). */
	Music
};

/** One named sound: actors only know the cue name, the data lives in DA_AudioSettings so levels and volumes are tuned in one place. */
USTRUCT(BlueprintType)
struct FBuzSoundCue
{
	GENERATED_BODY()

	/** The sound; when Variations is not empty one of them is picked at random instead. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cue")
	TObjectPtr<USoundBase> Sound;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cue")
	TArray<TObjectPtr<USoundBase>> Variations;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cue")
	EBuzAudioCategory Category = EBuzAudioCategory::Effects;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cue", meta = (ClampMin = "0.0", ClampMax = "4.0"))
	float Volume = 1.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cue", meta = (ClampMin = "0.1", ClampMax = "4.0"))
	float PitchMin = 1.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cue", meta = (ClampMin = "0.1", ClampMax = "4.0"))
	float PitchMax = 1.f;

	/** Played at a place (falls off with distance) or flat in the player's ears. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cue")
	bool bSpatial = true;

	/** The storm drowns it (footsteps, doors): multiplied by StormMuffleMultiplier at full storm. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cue")
	bool bMuffledByStorm = false;

	/** Gets the indoor low-pass when the listener is inside (outdoor sounds heard through walls). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cue")
	bool bMuffledIndoors = false;
};

/**
 * The audio data: the cue table, category base levels and the storm / indoor behaviour. One asset (DA_AudioSettings) so the mix is
 * adjusted in one place on the target PC. The player's own sliders (UBuzGameUserSettings) multiply on top.
 */
UCLASS(BlueprintType)
class BUZULIYET_API UBuzAudioSettings : public UDataAsset
{
	GENERATED_BODY()

public:
	/** DA_AudioSettings (a default object when it does not exist yet). */
	static const UBuzAudioSettings* Get();

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cues")
	TMap<FName, FBuzSoundCue> Cues;

	/** Base level per category before the player's slider. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mix", meta = (ClampMin = "0.0", ClampMax = "2.0"))
	float AmbienceLevel = 0.8f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mix", meta = (ClampMin = "0.0", ClampMax = "2.0"))
	float EffectsLevel = 1.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mix", meta = (ClampMin = "0.0", ClampMax = "2.0"))
	float VoiceLevel = 1.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mix", meta = (ClampMin = "0.0", ClampMax = "2.0"))
	float RadioLevel = 0.9f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mix", meta = (ClampMin = "0.0", ClampMax = "2.0"))
	float MusicLevel = 0.7f;

	/** Radio volume left at full storm (GDD: the radio drops by about 60%). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Storm", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float StormRadioMultiplier = 0.4f;

	/** Static volume multiplier at full storm (the crackle grows while the voice shrinks). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Storm", meta = (ClampMin = "1.0", ClampMax = "4.0"))
	float StormStaticMultiplier = 2.f;

	/** Level left for muffled cues (footsteps) at full storm (GDD: drowned by the wind). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Storm", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float StormMuffleMultiplier = 0.3f;

	/** Low-pass frequency (Hz) for outdoor sounds heard from inside. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Indoor", meta = (ClampMin = "200.0"))
	float IndoorLowPassHz = 900.f;

	/** Low-pass frequency (Hz) that gives the radio its thin, telephone-like tone. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio", meta = (ClampMin = "500.0"))
	float RadioLowPassHz = 3200.f;

	/** Falloff for spatial cues. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cues")
	TObjectPtr<USoundAttenuation> DefaultAttenuation;
};
