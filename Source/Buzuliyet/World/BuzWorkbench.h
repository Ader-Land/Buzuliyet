#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "BuzWorkbench.generated.h"

class UBoxComponent;
class UBuzItemDefinition;

/**
 * The workshop bench where the ice-breaker blade is assembled (GDD "Parca toplama zinciri": the blade is two parts, body and connecting pin, joined
 * on the bench). Carrying both and holding the key turns them into the finished blade (the net slot count drops by one). With the body but without the
 * pin an inner-voice line says what is missing. Sets BladeAssembled. The bench itself is the level's workbench mesh; this actor is only the target.
 */
UCLASS()
class BUZULIYET_API ABuzWorkbench : public AActor, public IBuzInteractable
{
	GENERATED_BODY()

public:
	ABuzWorkbench();

	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual float GetHoldDuration_Implementation(AActor* Interactor) const override;
	virtual void Interact_Implementation(AActor* Interactor) override;
	virtual FBuzArmsRequest GetArmsRequest_Implementation(AActor* Interactor) const override;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Workbench")
	TObjectPtr<UBuzItemDefinition> BladeBody;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Workbench")
	TObjectPtr<UBuzItemDefinition> BladePin;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Workbench")
	TObjectPtr<UBuzItemDefinition> Blade;

	/** Seconds of holding to join the parts. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Workbench", meta = (ClampMin = "0.5"))
	float AssembleSeconds = 6.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Workbench")
	FName MissingPinLine = TEXT("Blade_NeedsPin");

protected:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Workbench")
	TObjectPtr<UBoxComponent> Target;

private:
	bool HasCarried(AActor* Interactor, const UBuzItemDefinition* Item) const;
};
