#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "Save/BuzSaveable.h"
#include "BuzFireSource.generated.h"

class UAudioComponent;
class UBuzItemDefinition;
class UBuzVitalsComponent;
class UMaterialInstanceDynamic;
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
	virtual FBuzArmsRequest GetArmsRequest_Implementation(AActor* Interactor) const override;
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

	/** The crackling loop while the fire burns (cue "fire_loop"); created on first light, silenced when it dies. */
	UPROPERTY(Transient)
	TObjectPtr<UAudioComponent> FireLoop;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fire", meta = (ClampMin = "0.0"))
	float FuelSeconds = 0.f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Fire")
	TArray<FBuzCookSlot> CookSlots;

	// ---- flame look: the light breathes and the stove's glow slit follows it
	/** How much the flame light wavers, as a fraction of its intensity. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fire|Look", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float FlickerAmount = 0.22f;

	/** Flicker rate (noise steps per second). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fire|Look", meta = (ClampMin = "0.1"))
	float FlickerSpeed = 5.f;

	/** The flame light sways this far (cm) around its rest spot, so shadows move. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fire|Look", meta = (ClampMin = "0.0"))
	float FlickerSway = 3.f;

	/** In the last seconds of fuel the flame sinks to this fraction of its strength. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fire|Look", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float LowFuelLight = 0.4f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fire|Look", meta = (ClampMin = "1.0"))
	float LowFuelSeconds = 40.f;

	/** Material slot of the mesh that glows while burning (its material needs a scalar parameter GlowIntensity). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fire|Look")
	FName GlowSlotName = TEXT("Light");

	/** Emissive multiplier of that slot at full flame. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fire|Look", meta = (ClampMin = "0.0"))
	float GlowIntensity = 8.f;

	virtual void BeginPlay() override;

private:
	EBuzFireAction DetermineAction(AActor* Interactor, UBuzItemDefinition** OutItem = nullptr) const;
	void SetBurning(bool bNewBurning);
	void TickCooking(float DeltaSeconds);
	void UpdateWarmed();
	void UpdateFlameLook(float DeltaSeconds);

	bool bBurning = false;
	float FlickerTime = 0.f;
	float RestIntensity = 0.f;
	FVector RestLightLocation = FVector::ZeroVector;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> GlowMaterial;
	TSet<TWeakObjectPtr<UBuzVitalsComponent>> Warmed;
};
