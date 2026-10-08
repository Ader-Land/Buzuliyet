#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "Save/BuzSaveable.h"
#include "BuzFireSource.generated.h"

class UBuzItemDefinition;
class UBuzVitalsComponent;
class UPointLightComponent;
class USphereComponent;
class UStaticMeshComponent;

/** Where a fire may burn. Stoves need a closed room; gas stoves also work in wind shelters (e.g. a doorway). */
UENUM(BlueprintType)
enum class EBuzFireShelterRule : uint8
{
	RequiresIndoors,
	RequiresShelter
};

enum class EBuzFireAction : uint8
{
	None,
	Collect,
	Light,
	Cook,
	AddFuel
};

/** One item being heated on a fire. */
USTRUCT(BlueprintType)
struct FBuzCookSlot
{
	GENERATED_BODY()

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly)
	TObjectPtr<UBuzItemDefinition> Source = nullptr;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly)
	float Elapsed = 0.f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly)
	bool bDone = false;

	bool IsFree() const { return Source == nullptr; }
};

/**
 * A stationary fire (stove). Players add fuel items and light it with a lighter. While burning it heats
 * players inside its radius; unsheltered fires go out.
 */
UCLASS()
class BUZULIYET_API ABuzFireSource : public AActor, public IBuzInteractable, public IBuzSaveable
{
	GENERATED_BODY()

public:
	ABuzFireSource();

	virtual void Tick(float DeltaSeconds) override;

	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual float GetHoldDuration_Implementation(AActor* Interactor) const override;
	virtual void Interact_Implementation(AActor* Interactor) override;
	virtual bool CanSecondaryInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetSecondaryLabel_Implementation(AActor* Interactor) const override;
	virtual void SecondaryInteract_Implementation(AActor* Interactor) override;

	virtual void SerializeSaveState(FArchive& Ar) override;

	UFUNCTION(BlueprintPure, Category = "Fire")
	bool IsBurning() const { return bBurning; }

	UFUNCTION(BlueprintPure, Category = "Fire")
	float GetFuelSeconds() const { return FuelSeconds; }

	UFUNCTION(BlueprintCallable, Category = "Fire")
	void SetFuelSeconds(float NewFuelSeconds);

	UFUNCTION(BlueprintPure, Category = "Fire")
	bool IsSheltered() const;

	UFUNCTION(BlueprintPure, Category = "Fire")
	const TArray<FBuzCookSlot>& GetCookSlots() const { return CookSlots; }

	/** Extinguishes the fire; heat to players inside the radius stops immediately. */
	UFUNCTION(BlueprintCallable, Category = "Fire")
	void Extinguish();

	/** Starts burning when fuel exists and the location is sheltered. */
	UFUNCTION(BlueprintCallable, Category = "Fire")
	bool Ignite();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fire")
	EBuzFireShelterRule ShelterRule = EBuzFireShelterRule::RequiresIndoors;

	/** Radius within which the fire warms the player. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fire", meta = (ClampMin = "50.0"))
	float HeatRadius = 300.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fire", meta = (ClampMin = "1.0"))
	float MaxFuelSeconds = 1080.f;

	/** Seconds the key must be held to light the fire. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fire", meta = (ClampMin = "0.0"))
	float LightHoldSeconds = 1.f;

	/** Saves the game when the player presses the secondary key next to this burning fire. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fire")
	bool bIsSavePoint = false;

	/** Portable stoves can be picked back up with the secondary key. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fire")
	TObjectPtr<UBuzItemDefinition> PackedItem;

	/** How many items can be cooked at once (GDD: 2). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fire", meta = (ClampMin = "0"))
	int32 CookSlotCount = 2;

	/** Items this fire accepts as fuel. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fire")
	TArray<TObjectPtr<UBuzItemDefinition>> AcceptedFuel;

	/** Item that must be in the inventory (one charge is spent) to light the fire. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fire")
	TObjectPtr<UBuzItemDefinition> LighterItem;

protected:
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Fire")
	TObjectPtr<UStaticMeshComponent> Mesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Fire")
	TObjectPtr<USphereComponent> HeatSphere;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Fire")
	TObjectPtr<UPointLightComponent> FlameLight;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fire", meta = (ClampMin = "0.0"))
	float FuelSeconds = 0.f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Fire")
	TArray<FBuzCookSlot> CookSlots;

	UFUNCTION()
	void OnHeatBeginOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor, UPrimitiveComponent* OtherComp,
		int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);

	UFUNCTION()
	void OnHeatEndOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor, UPrimitiveComponent* OtherComp,
		int32 OtherBodyIndex);

	virtual void BeginPlay() override;

private:
	EBuzFireAction DetermineAction(AActor* Interactor, UBuzItemDefinition** OutItem = nullptr) const;
	void SetBurning(bool bNewBurning);
	void TickCooking(float DeltaSeconds);

	bool bBurning = false;
	TSet<TWeakObjectPtr<UBuzVitalsComponent>> Warmed;
};
