#pragma once

#include "CoreMinimal.h"
#include "Components/SceneComponent.h"
#include "Interaction/BuzArmsTypes.h"
#include "BuzFPArmsComponent.generated.h"

class UAnimSequence;
class UBuzFPArmsSettings;
class UCameraComponent;
class USkeletalMeshComponent;
class UStaticMeshComponent;

/**
 * Araz's first-person arms. Hidden until an action plays: the interaction component asks the focused object for an
 * FBuzArmsRequest and calls PlayAction; inventory use (eat/drink) calls it too. Sleeves and hands follow the worn coat and
 * gloves; while a radio broadcast plays and Araz carries the radio, it rests at the left screen edge.
 * Uses UE first-person rendering (scaled towards the camera) so reaching hands never cut into walls.
 */
UCLASS(ClassGroup = (Buzuliyet), meta = (BlueprintSpawnableComponent))
class BUZULIYET_API UBuzFPArmsComponent : public USceneComponent
{
	GENERATED_BODY()

public:
	UBuzFPArmsComponent();

	/** Builds the meshes under the camera and hooks the clothing. Call once from the character's BeginPlay. */
	void Initialize(UCameraComponent* InCamera);

	/** Plays an action (None is ignored). Interrupts whatever the arms were doing. */
	UFUNCTION(BlueprintCallable, Category = "Arms")
	void PlayAction(FBuzArmsRequest Request);

	/** Cuts the current action short (a hold that was let go). */
	UFUNCTION(BlueprintCallable, Category = "Arms")
	void StopAction();

	UFUNCTION(BlueprintPure, Category = "Arms")
	bool IsBusy() const { return CurrentAction != EBuzArmsAction::None; }

	/** Finds the arms on an actor and plays a request; a no-op when the actor has none. */
	static void PlayOn(AActor* Actor, const FBuzArmsRequest& Request);

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	enum class ERadioState : uint8 { Off, Raising, Holding, Lowering };

	void PlaceRadio(float Alpha);

	UFUNCTION()
	void RefreshClothing();

	void ShowArms(bool bShow);
	void Play(UAnimSequence* Anim, bool bLoop, float Rate = 1.f);
	void ShowItem(UStaticMesh* Mesh, FName Socket);
	bool WantsRadio() const;
	void UpdateRadio(float DeltaTime);

	UPROPERTY(Transient)
	TObjectPtr<const UBuzFPArmsSettings> Settings;

	UPROPERTY(Transient)
	TObjectPtr<UCameraComponent> Camera;

	UPROPERTY(Transient)
	TObjectPtr<USkeletalMeshComponent> Arms;

	UPROPERTY(Transient)
	TObjectPtr<USkeletalMeshComponent> Hands;

	UPROPERTY(Transient)
	TObjectPtr<UStaticMeshComponent> HeldItem;

	UPROPERTY(Transient)
	TObjectPtr<UStaticMesh> PendingItem;

	EBuzArmsAction CurrentAction = EBuzArmsAction::None;
	float ActionTime = 0.f;
	float ActionLength = 0.f;
	FName PendingSocket;

	ERadioState Radio = ERadioState::Off;
	float RadioTime = 0.f;
	float RadioAlpha = 0.f;
};
