#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "Save/BuzSaveable.h"
#include "BuzGenerator.generated.h"

class UAudioComponent;
class UBoxComponent;
class UBuzItemDefinition;
class UPointLightComponent;
class UStaticMeshComponent;

UENUM(BlueprintType)
enum class EBuzGeneratorPart : uint8
{
	/** The electrical panel: the blown fuse is replaced (step 1), then the main switch is thrown (step 2). */
	Panel,
	/** The engine: the starter is held (step 3); the cold engine refuses the first tries. */
	Engine
};

/**
 * The hospital generator (GDD "Kapi problemleri": Hastane, elektrik, uc adim). Two instances share the work: the Panel (fuse, switch) and the
 * Engine (starter). The engine only starts once the panel is ready; otherwise an inner-voice line says what is missing. In the cold the first
 * attempts fail (the number of starts needed, 2-3, is drawn once and saved). When it runs, the GeneratorOn story flag is set (power for the doors
 * and the charger, heat for the building through ABuzIndoorVolume.WarmFlag).
 */
UCLASS()
class BUZULIYET_API ABuzGenerator : public AActor, public IBuzInteractable, public IBuzSaveable
{
	GENERATED_BODY()

public:
	ABuzGenerator();

	virtual void OnConstruction(const FTransform& Transform) override;

	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual float GetHoldDuration_Implementation(AActor* Interactor) const override;
	virtual void Interact_Implementation(AActor* Interactor) override;
	virtual FBuzArmsRequest GetArmsRequest_Implementation(AActor* Interactor) const override;
	virtual void SerializeSaveState(FArchive& Ar) override;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Generator")
	EBuzGeneratorPart Part = EBuzGeneratorPart::Panel;

	/** The panel this engine belongs to (Engine only). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Generator")
	TObjectPtr<ABuzGenerator> PanelActor;

	/** Carried to replace the blown fuse (Panel only). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Generator")
	TObjectPtr<UBuzItemDefinition> FuseItem;

	/** Seconds the starter key is held per attempt. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Generator", meta = (ClampMin = "0.5"))
	float StartHoldSeconds = 3.f;

	/** Attempts needed before the cold engine runs: drawn from MinAttempts..MaxAttempts once and saved (GDD: starts on the 2nd or 3rd try). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Generator", meta = (ClampMin = "1"))
	int32 MinAttempts = 2;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Generator", meta = (ClampMin = "1"))
	int32 MaxAttempts = 3;

	UFUNCTION(BlueprintPure, Category = "Generator")
	bool IsFuseFitted() const { return bFuseFitted; }

	UFUNCTION(BlueprintPure, Category = "Generator")
	bool IsSwitchOn() const { return bSwitchOn; }

	UFUNCTION(BlueprintPure, Category = "Generator")
	bool IsRunning() const { return bRunning; }

	UFUNCTION(BlueprintPure, Category = "Generator")
	int32 GetAttempts() const { return Attempts; }

protected:
	virtual void BeginPlay() override;

	/** Interaction target around the part (no mesh of its own: the shed model carries the geometry). */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Generator")
	TObjectPtr<UBoxComponent> Target;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Generator")
	TObjectPtr<UStaticMeshComponent> FuseMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Generator")
	TObjectPtr<UStaticMeshComponent> LeverMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Generator")
	TObjectPtr<UPointLightComponent> IndicatorLight;

private:
	bool HasCarried(AActor* Interactor, const UBuzItemDefinition* Item) const;
	void Say(AActor* Interactor, FName Line) const;
	void LoadMeshes();
	void ApplyState();
	bool PanelReady() const;
	/** The panel whose fuse and switch state the engine reads (the panel itself for a panel). */
	const ABuzGenerator* GetPanel() const;

	bool bFuseFitted = false;
	bool bSwitchOn = false;
	bool bRunning = false;

	/** The engine's running loop (cue "generator_run"); only the engine part makes it. */
	UPROPERTY(Transient)
	TObjectPtr<UAudioComponent> RunLoop;
	int32 Attempts = 0;
	int32 RequiredAttempts = 0;
};
