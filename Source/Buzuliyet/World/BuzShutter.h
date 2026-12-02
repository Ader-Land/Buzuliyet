#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "Save/BuzSaveable.h"
#include "BuzShutter.generated.h"

class UBoxComponent;
class UBuzItemDefinition;
class UStaticMeshComponent;

/**
 * The market's frozen roller shutter (GDD "Kapi problemleri": Market, two stages). Stage 1: the crowbar breaks the ice welding the bottom
 * bar to the ground (short hold). Stage 2: the jack lifts the shutter (a long hold; progress is kept when the key is let go, so the lift can be
 * resumed). Trying without the tool only triggers an inner-voice line. When the shutter is up, MarketOpened is set and the first step inside
 * plays Broadcast 3. The curtain's pivot is its top: lifting squashes it towards the housing (a real roller coils).
 */
UCLASS()
class BUZULIYET_API ABuzShutter : public AActor, public IBuzInteractable, public IBuzSaveable
{
	GENERATED_BODY()

public:
	ABuzShutter();

	virtual void Tick(float DeltaSeconds) override;
	virtual void OnConstruction(const FTransform& Transform) override;

	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual float GetHoldDuration_Implementation(AActor* Interactor) const override;
	virtual float GetHoldResumeFraction_Implementation(AActor* Interactor) const override;
	virtual void OnHoldTick_Implementation(AActor* Interactor, float DeltaSeconds) override;
	virtual void Interact_Implementation(AActor* Interactor) override;
	virtual FBuzArmsRequest GetArmsRequest_Implementation(AActor* Interactor) const override;
	virtual void SerializeSaveState(FArchive& Ar) override;

	UFUNCTION(BlueprintPure, Category = "Shutter")
	bool IsOpen() const { return bOpen; }

	UFUNCTION(BlueprintPure, Category = "Shutter")
	bool IsIceBroken() const { return bIceBroken; }

	/** 0 (down) to 1 (fully up). */
	UFUNCTION(BlueprintPure, Category = "Shutter")
	float GetLiftProgress() const { return LiftProgress; }

	/** Carried to break the ice (the crowbar). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Shutter")
	TObjectPtr<UBuzItemDefinition> BreakItem;

	/** Carried to lift the shutter (the jack). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Shutter")
	TObjectPtr<UBuzItemDefinition> LiftItem;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Shutter", meta = (ClampMin = "0.5"))
	float BreakHoldSeconds = 4.f;

	/** Seconds of holding for the whole lift (GDD: about 30-40). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Shutter", meta = (ClampMin = "1.0"))
	float LiftSeconds = 35.f;

	/** Curtain height fraction left when fully rolled up. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Shutter", meta = (ClampMin = "0.02", ClampMax = "0.5"))
	float RolledUpScale = 0.06f;

	/** The crowbar leaves the inventory once the ice is broken and the jack once the shutter is up (they are not needed again; frees slots). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Shutter")
	bool bConsumeTools = true;

	/** Inner voice when the player tries the frozen shutter without the crowbar / the lift without the jack. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Shutter")
	FName StuckLine = TEXT("Shutter_Stuck");

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Shutter")
	FName NeedsSupportLine = TEXT("Shutter_NeedsSupport");

	/** Lines queued once the first time the player steps inside after the shutter is up (inner voice, then Broadcast 3). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Shutter")
	TArray<FName> FirstEntryLines;

	/** Centre and half-size of the zone just inside the doorway (local cm) that counts as "stepped inside". */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Shutter")
	FVector EntryCentre = FVector(-200.f, 0.f, -100.f);

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Shutter")
	FVector EntryExtent = FVector(120.f, 140.f, 120.f);

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Shutter")
	TObjectPtr<UStaticMeshComponent> Curtain;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Shutter")
	TObjectPtr<UStaticMeshComponent> IceCrust;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Shutter")
	TObjectPtr<UStaticMeshComponent> Housing;

	/** Blocks the doorway while the shutter is down and takes the interaction ray. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Shutter")
	TObjectPtr<UBoxComponent> Block;

private:
	bool HasCarried(AActor* Interactor, const UBuzItemDefinition* Item) const;
	void Say(AActor* Interactor, FName Line);
	void ApplyState();
	void OpenFully(AActor* Interactor);
	void LoadMeshes();
	void ConsumeTool(AActor* Interactor, const UBuzItemDefinition* Item) const;

	bool bIceBroken = false;
	bool bOpen = false;
	float LiftProgress = 0.f;
	/** Seconds until the next jack clunk while the lift is held. */
	float JackSoundTimer = 0.f;
	bool bEntered = false;
	float EntryTimer = 0.f;
};
