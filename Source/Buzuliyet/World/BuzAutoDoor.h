#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "BuzAutoDoor.generated.h"

class UStaticMeshComponent;

/**
 * The hospital's automatic sliding door (GDD "Kapi problemleri": Hastane). Two leaves slide apart when the player is near, but only while the
 * PowerFlag story flag is set (the generator runs). Without power the leaves stay shut and trying the door only brings the inner-voice line.
 * The state is derived from the flag and the player's position, so nothing needs saving. The actor origin is the centre of the opening at floor
 * level; the leaves extend along local X (each as wide as half the opening).
 */
UCLASS()
class BUZULIYET_API ABuzAutoDoor : public AActor, public IBuzInteractable
{
	GENERATED_BODY()

public:
	ABuzAutoDoor();

	virtual void Tick(float DeltaSeconds) override;
	virtual void OnConstruction(const FTransform& Transform) override;

	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual void Interact_Implementation(AActor* Interactor) override;

	/** Story flag that powers the door. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Auto Door")
	FName PowerFlag = TEXT("GeneratorOn");

	/** The player this close (cm, to the door centre) opens it. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Auto Door", meta = (ClampMin = "50.0"))
	float OpenDistance = 300.f;

	/** Width of the whole opening in cm; each leaf covers half. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Auto Door", meta = (ClampMin = "60.0"))
	float OpeningWidth = 200.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Auto Door", meta = (ClampMin = "10.0"))
	float SlideSpeed = 140.f;

	/** Inner voice when the unpowered door is tried. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Auto Door")
	FName NoPowerLine = TEXT("Hospital_NoPower");

	/** 0 closed, 1 fully open. */
	UFUNCTION(BlueprintPure, Category = "Auto Door")
	float GetOpenAlpha() const { return OpenAlpha; }

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Auto Door")
	TObjectPtr<UStaticMeshComponent> LeftLeaf;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Auto Door")
	TObjectPtr<UStaticMeshComponent> RightLeaf;

private:
	bool IsPowered() const;
	void ApplyLeaves();
	void LoadMeshes();

	float OpenAlpha = 0.f;
	/** The slide target last announced with a sound, so a sound plays once per opening and per closing. */
	float AnnouncedTarget = 0.f;
};
