#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "BuzCinematicDefinition.generated.h"

class ULevelSequence;

/** What a timed cue does when the sequence reaches it. */
UENUM(BlueprintType)
enum class EBuzCinematicCueType : uint8
{
	/** Queues a DT_VoiceLines row (Name); the subtitle comes from ST_UI like every other line. */
	Line,
	/** Starts a music cue (Name) with a fade-in of Value seconds. */
	Music,
	/** Fades the music out over Value seconds. */
	StopMusic,
	/** Plays a 2D sound cue (Name) from DA_AudioSettings. */
	Sound,
	/** Sets a story flag (Name). */
	Flag,
	/** Fades the picture to black over Value seconds. */
	FadeOut,
	/** Fades the picture in from black over Value seconds. */
	FadeIn
};

USTRUCT(BlueprintType)
struct FBuzCinematicCue
{
	GENERATED_BODY()

	/** Seconds from the start of the sequence. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cue", meta = (ClampMin = "0.0"))
	float Time = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cue")
	EBuzCinematicCueType Type = EBuzCinematicCueType::Line;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cue")
	FName Name;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cue")
	float Value = 0.f;
};

/**
 * One cinematic (DA_Cine_*): the Level Sequence that carries the cameras and the moving figures, plus the timed cues for lines, music, sounds and
 * flags. The lines' text stays in ST_UI; only their timing lives here, so a scripted setup can rebuild a cinematic's cues without touching Sequencer.
 */
UCLASS(BlueprintType)
class BUZULIYET_API UBuzCinematicDefinition : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	/** Id used to play it (Opening, FinalDrive, Epilogue). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cinematic")
	FName Id;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cinematic")
	TSoftObjectPtr<ULevelSequence> Sequence;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cinematic")
	TArray<FBuzCinematicCue> Cues;

	/** Story flags set when the cinematic ends. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cinematic")
	TArray<FName> FlagsOnFinish;

	/** Writes the save slot when it ends (after the flags). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cinematic")
	bool bSaveOnFinish = true;

	/** The opening: Araz's wake-up (broadcast 1, the fade from black) waits until it ends. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cinematic")
	bool bHoldsWakeUp = false;

	/** Played right after this one ends (the finale runs into the epilogue); None returns to play. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cinematic")
	FName NextCinematic;

	/** Ends the session in the main menu instead of returning to play (the epilogue). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cinematic")
	bool bReturnToMainMenu = false;

	/** Shows the "Gercek ve kurgu" screen (UBuzFactsWidget) after the film, still in the cinematic state; the main menu follows when it is closed. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cinematic")
	bool bShowFactsOnFinish = false;
};
