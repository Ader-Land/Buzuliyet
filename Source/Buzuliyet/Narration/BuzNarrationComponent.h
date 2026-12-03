#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Narration/BuzNarrationTypes.h"
#include "BuzNarrationComponent.generated.h"

class UAudioComponent;
class UBuzItemDefinition;
class UDataTable;
class USoundBase;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FBuzVoiceLineSignature, FName, LineId);

/**
 * Plays Araz's inner voice and the hand-radio broadcasts as timed subtitle lines (GDD "Anlatim: ic ses ve el radyosu").
 * Lines come from DT_VoiceLines by row name, are queued one after another and, when marked "once", never repeat
 * (the played set is saved). Real voice-over replaces the silent placeholders in Phase 7; the radio static layer already works.
 */
UCLASS(ClassGroup = (Narration), meta = (BlueprintSpawnableComponent))
class BUZULIYET_API UBuzNarrationComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UBuzNarrationComponent();

	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Queues one line. With bOnce a line that already played (this run or an earlier save) is skipped. */
	UFUNCTION(BlueprintCallable, Category = "Narration")
	void QueueLine(FName LineId, bool bOnce = true);

	UFUNCTION(BlueprintCallable, Category = "Narration")
	void QueueLines(const TArray<FName>& LineIds, bool bOnce = true);

	/** Drops everything queued and stops the current line. */
	UFUNCTION(BlueprintCallable, Category = "Narration")
	void ClearAll();

	UFUNCTION(BlueprintPure, Category = "Narration")
	bool IsSpeaking() const { return bSpeaking; }

	UFUNCTION(BlueprintPure, Category = "Narration")
	bool HasPlayed(FName LineId) const { return Played.Contains(LineId); }

	/**
	 * The hand radio's switch (GDD: carried, can be switched off, switches itself on at the broadcast moments). Switching off cuts the broadcast
	 * that is playing (its remaining lines are dropped); the next broadcast turns the radio on again by itself. Only works while the radio is carried.
	 */
	UFUNCTION(BlueprintCallable, Category = "Narration")
	void ToggleRadio();

	UFUNCTION(BlueprintPure, Category = "Narration")
	bool IsRadioOn() const { return bRadioOn; }

	/** True when Araz carries the hand radio. */
	UFUNCTION(BlueprintPure, Category = "Narration")
	bool IsCarryingRadio() const;

	/** True when the line is waiting in the queue or is the one on air (callers that re-check a state every moment use it to not stack the same line). */
	UFUNCTION(BlueprintPure, Category = "Narration")
	bool IsLineQueued(FName LineId) const
	{
		return (bSpeaking && CurrentLine == LineId) || Queue.ContainsByPredicate([LineId](const FQueued& Item) { return Item.Id == LineId; });
	}

	/** Subtitle of the current line (empty between lines). */
	UFUNCTION(BlueprintPure, Category = "Narration")
	FText GetSubtitle() const;

	UFUNCTION(BlueprintPure, Category = "Narration")
	EBuzVoiceKind GetSubtitleKind() const { return CurrentKind; }

	UFUNCTION(BlueprintPure, Category = "Narration")
	EBuzVoiceSpeaker GetSubtitleSpeaker() const { return CurrentSpeaker; }

	/** Id of the line on screen, or None. */
	UFUNCTION(BlueprintPure, Category = "Narration")
	FName GetCurrentLineId() const { return bSpeaking ? CurrentLine : NAME_None; }

	/**
	 * Holds the wake-up (broadcast 1, the first thought, the fade from black) while the opening cinematic plays; releasing it starts the
	 * wake-up from the beginning as if the game had just started.
	 */
	UFUNCTION(BlueprintCallable, Category = "Narration")
	void SetWakeHeld(bool bHeld);

	/** Save support. */
	TArray<FName> GetPlayedLines() const { return Played.Array(); }
	void SetPlayedLines(const TArray<FName>& Lines);

	UPROPERTY(BlueprintAssignable, Category = "Narration")
	FBuzVoiceLineSignature OnLineStarted;

	UPROPERTY(BlueprintAssignable, Category = "Narration")
	FBuzVoiceLineSignature OnLineFinished;

	/** DT_VoiceLines. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Narration")
	TObjectPtr<UDataTable> VoiceLines;

	/** Looping crackle under radio lines (placeholder until Phase 7). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Narration")
	TObjectPtr<USoundBase> RadioStaticSound;

	/** Lines queued when a new game starts, in order (the wake-up: radio broadcast 1 with the first inner thought). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Narration")
	TArray<FName> WakeSequence;

	/** Seconds after the start before the wake sequence begins. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Narration", meta = (ClampMin = "0.0"))
	float WakeDelaySeconds = 2.5f;

	/** Seconds the screen takes to fade in from black at a fresh start (0 disables). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Narration", meta = (ClampMin = "0.0"))
	float WakeFadeSeconds = 3.5f;

	/** Inner-voice line said once Araz has been awake a while (the first chill); empty disables it. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Narration")
	FName ColdLine;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Narration", meta = (ClampMin = "0.0"))
	float ColdLineAfterSeconds = 55.f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Narration", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float RadioStaticVolume = 0.35f;

	/** Broadcast 4: queued once when the first storm warning starts (about 30 s before the storm). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Narration")
	FName StormWarningLine;

	/** Broadcast 6: queued when the exit flag is set (the live rescue signal of the finale). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Narration")
	FName ExitLine;

private:
	UFUNCTION()
	void HandleStoryFlag(FName Flag);

	bool bRadioOn = true;
	bool bStoryBound = false;
	bool bStormLineQueued = false;
	UPROPERTY(Transient)
	TObjectPtr<UBuzItemDefinition> RadioItem;

	float StaticVolumeNow(EBuzVoiceKind Kind) const;
	float VoiceVolumeNow(EBuzVoiceKind Kind) const;
	void StartNext();
	void FinishCurrent();

	struct FQueued
	{
		FName Id;
		bool bOnce = true;
	};

	TArray<FQueued> Queue;
	TSet<FName> Played;

	bool bSpeaking = false;
	FName CurrentLine;
	FText CurrentText;
	EBuzVoiceKind CurrentKind = EBuzVoiceKind::InnerVoice;
	EBuzVoiceSpeaker CurrentSpeaker = EBuzVoiceSpeaker::None;
	float LineRemaining = 0.f;
	float GapRemaining = 0.f;
	float PendingGap = 0.f;

	float WakeTimer = 0.f;
	bool bWakeQueued = false;
	bool bWakeHeld = false;
	float AwakeSeconds = 0.f;
	bool bColdQueued = false;

	UPROPERTY(Transient)
	TObjectPtr<UAudioComponent> StaticLoop;

	UPROPERTY(Transient)
	TObjectPtr<UAudioComponent> VoiceAudio;
};
