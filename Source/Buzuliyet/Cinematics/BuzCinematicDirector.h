#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BuzCinematicDirector.generated.h"

class ALevelSequenceActor;
class UBuzCinematicDefinition;
class ULevelSequencePlayer;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FBuzCinematicSignature, FName, CinematicId);

/**
 * Plays the game's cinematics (GDD "Acilis sinematigi", "Final surus", "Final epilog sinematigi"). One director is placed in L_Town.
 * While a cinematic runs the player cannot move or look, the HUD shows only subtitles, the survival simulation and the weather clock stand still
 * and the player's own soundscape is silent. Cinematics cannot be skipped (decision 2026-12-03); Esc only pauses, and a paused world pauses
 * the sequence. When one ends its flags are set, the game is saved and play resumes (or the next cinematic starts).
 */
UCLASS()
class BUZULIYET_API ABuzCinematicDirector : public AActor
{
	GENERATED_BODY()

public:
	ABuzCinematicDirector();

	virtual void Tick(float DeltaSeconds) override;

	/** DA_Cine_* assets, looked up by their Id. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cinematic")
	TArray<TObjectPtr<UBuzCinematicDefinition>> Cinematics;

	/** Seconds of the fade-in when a film that ended on black hands back to play. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cinematic", meta = (ClampMin = "0.0"))
	float ReturnFadeSeconds = 1.5f;

	/** Starts a cinematic by id; false when it does not exist or another one is playing. */
	UFUNCTION(BlueprintCallable, Category = "Cinematic")
	bool PlayCinematic(FName Id);

	UFUNCTION(BlueprintPure, Category = "Cinematic")
	bool IsPlaying() const { return Active != nullptr || bFactsShowing; }

	UFUNCTION(BlueprintPure, Category = "Cinematic")
	FName GetActiveId() const;

	/** Seconds into the active cinematic (0 when none). */
	UFUNCTION(BlueprintPure, Category = "Cinematic")
	float GetActiveTime() const;

	/** Ends the active cinematic without its end effects (no flags, no save, no next cinematic): used when a save is loaded from the pause menu. */
	UFUNCTION(BlueprintCallable, Category = "Cinematic")
	void AbortActive();

	UPROPERTY(BlueprintAssignable, Category = "Cinematic")
	FBuzCinematicSignature OnCinematicStarted;

	UPROPERTY(BlueprintAssignable, Category = "Cinematic")
	FBuzCinematicSignature OnCinematicFinished;

	/** The director of the world, if one is placed. */
	static ABuzCinematicDirector* Find(const UObject* WorldContext);

	/** True while any cinematic plays (the HUD, the interaction and the hints read this). */
	static bool IsCinematicActive(const UObject* WorldContext);

private:
	UFUNCTION()
	void HandleSequenceFinished();

	UFUNCTION()
	void HandleFactsClosed();

	UFUNCTION()
	void HandleCreditsFinished();

	/** Opens the facts screen; false when it cannot be built (the caller goes on to the main menu). */
	bool OpenFacts();

	void EnterCinematicState(bool bEnter);
	void FireCue(int32 Index);
	void Finish(bool bApplyEndEffects);

	UPROPERTY(Transient)
	TObjectPtr<UBuzCinematicDefinition> Active;

	UPROPERTY(Transient)
	TObjectPtr<ULevelSequencePlayer> Player;

	UPROPERTY(Transient)
	TObjectPtr<ALevelSequenceActor> SequenceActor;

	/** Cue indices in time order and how many have fired. */
	TArray<int32> CueOrder;
	int32 NextCue = 0;

	/** The facts screen and then the credits are up after the epilogue: the cinematic state (no input, paused vitals, hidden meters) holds until they end. */
	bool bFactsShowing = false;
};
