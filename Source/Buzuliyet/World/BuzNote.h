#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "BuzNote.generated.h"

class UStaticMeshComponent;

/**
 * A written note left behind by a townsperson (GDD "Yazili notlar": the grocer's ledger, the doctor's report, the mechanic's notebook). "Oku"
 * opens the reading screen (ABuzuliyetPlayerController::OpenNote) with the title and text from ST_UI. It takes no inventory slot and can be
 * read again; the mesh is set per note in the level (place_notes_recordings.py).
 */
UCLASS()
class BUZULIYET_API ABuzNote : public AActor, public IBuzInteractable
{
	GENERATED_BODY()

public:
	ABuzNote();

	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual void Interact_Implementation(AActor* Interactor) override;

	/** ST_UI key of the title shown at the top of the sheet. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Note")
	FName TitleKey;

	/** ST_UI key of the text. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Note")
	FName BodyKey;

protected:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Note")
	TObjectPtr<UStaticMeshComponent> Mesh;
};
