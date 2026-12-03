#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "BuzNarrationTypes.generated.h"

class USoundBase;

UENUM(BlueprintType)
enum class EBuzVoiceKind : uint8
{
	/** Araz's own thoughts. */
	InnerVoice,
	/** Heard through the hand radio (adds the static layer and a speaker prefix on the subtitle). */
	Radio,
	/** A recording played from a device (the parents' voice message): faint tape hiss, the subtitle is tinted by the speaker. */
	Recording,
	/** Spoken aloud in a cinematic (Araz, the parents, the townspeople): upright subtitle tinted by the speaker, no hiss. */
	Dialogue
};

/** Who speaks a Recording line; picks the subtitle colour (DA_UIStyle MotherColor / FatherColor / TownspersonColor). */
UENUM(BlueprintType)
enum class EBuzVoiceSpeaker : uint8
{
	None,
	Mother,
	Father,
	/** The townspeople's recordings (the grocer, a customer, the doctor, the nurse, the mechanic). */
	Townsperson,
	/** Araz speaking aloud (cinematic dialogue); his thoughts stay InnerVoice. */
	Araz,
	/** The epilogue narrator. */
	Narrator
};

/** One spoken line: DT_VoiceLines row. The row name is an English id; the text itself lives in ST_UI under TextKey. */
USTRUCT(BlueprintType)
struct FBuzVoiceLineRow : public FTableRowBase
{
	GENERATED_BODY()

	/** Key of the Turkish subtitle in ST_UI. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice")
	FName TextKey;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice")
	EBuzVoiceKind Kind = EBuzVoiceKind::InnerVoice;

	/** For Recording and Dialogue lines. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice")
	EBuzVoiceSpeaker Speaker = EBuzVoiceSpeaker::None;

	/** How long the line stays on screen (becomes the clip length when real voice-over exists). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice", meta = (ClampMin = "0.5"))
	float Seconds = 3.f;

	/** Silence before the next queued line. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice", meta = (ClampMin = "0.0"))
	float GapAfter = 0.5f;

	/** Optional voice-over; placeholder lines stay silent (the radio static comes from the component). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice")
	TSoftObjectPtr<USoundBase> Sound;
};
