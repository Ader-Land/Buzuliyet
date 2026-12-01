#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "BuzVoiceRecorder.generated.h"

class UBuzNarrationComponent;
class UStaticMeshComponent;

/**
 * The father's old voice recorder in the empty family house (GDD "Boş ev"): "Dinle" plays the parents' recorded message as Recording lines
 * (subtitles tinted by speaker, a faint hiss under them; real voice-over comes in Phase 7). It takes no inventory slot and the player may walk
 * and look around meanwhile. When the last line has finished the MessageHeard story flag is set; the message can be played again.
 */
UCLASS()
class BUZULIYET_API ABuzVoiceRecorder : public AActor, public IBuzInteractable
{
	GENERATED_BODY()

public:
	ABuzVoiceRecorder();

	virtual void OnConstruction(const FTransform& Transform) override;

	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual void Interact_Implementation(AActor* Interactor) override;

	/** DT_VoiceLines rows played in order. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Recorder")
	TArray<FName> MessageLines;

	/** Story flag set once the whole message has been heard. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Recorder")
	FName FlagWhenHeard = TEXT("MessageHeard");

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Recorder")
	TObjectPtr<UStaticMeshComponent> Mesh;

private:
	UFUNCTION()
	void HandleLineFinished(FName LineId);

	void LoadMesh();

	TWeakObjectPtr<UBuzNarrationComponent> BoundNarration;
	bool bPlaying = false;
};
