#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "BuzuliyetCharacter.generated.h"

class UBuzClothingComponent;
class UBuzFeedbackComponent;
class UBuzHintComponent;
class UBuzInteractionComponent;
class UBuzInventoryComponent;
class UBuzSleepComponent;
class UBuzSurvivalSettings;
class UBuzVitalsComponent;
class UCameraComponent;
class UInputMappingContext;
class UInputAction;
struct FInputActionValue;

/** First-person player character (Araz). */
UCLASS()
class BUZULIYET_API ABuzuliyetCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	ABuzuliyetCharacter();

	UBuzVitalsComponent* GetVitals() const { return Vitals; }
	UBuzInventoryComponent* GetInventory() const { return Inventory; }
	UBuzClothingComponent* GetClothing() const { return Clothing; }
	UBuzInteractionComponent* GetInteraction() const { return Interaction; }
	UBuzSleepComponent* GetSleep() const { return Sleep; }
	UBuzHintComponent* GetHints() const { return Hints; }
	UBuzFeedbackComponent* GetFeedback() const { return Feedback; }

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void PawnClientRestart() override;
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;

	void Move(const FInputActionValue& Value);
	void Look(const FInputActionValue& Value);
	void InteractPressed();
	void InteractReleased();
	void SecondaryInteractPressed();

	UFUNCTION()
	void HandlePlayerDeath();

	UFUNCTION()
	void HandleSlept();

	void RespawnFromCheckpoint();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
	TObjectPtr<UCameraComponent> FirstPersonCamera;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Survival")
	TObjectPtr<UBuzVitalsComponent> Vitals;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Survival")
	TObjectPtr<UBuzInventoryComponent> Inventory;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Survival")
	TObjectPtr<UBuzClothingComponent> Clothing;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Interaction")
	TObjectPtr<UBuzInteractionComponent> Interaction;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Survival")
	TObjectPtr<UBuzSleepComponent> Sleep;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Survival")
	TObjectPtr<UBuzHintComponent> Hints;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Survival")
	TObjectPtr<UBuzFeedbackComponent> Feedback;

	/** Tunable survival numbers (DA_SurvivalSettings). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Survival")
	TObjectPtr<UBuzSurvivalSettings> SurvivalSettings;

	FTimerHandle RespawnTimer;
	FTransform InitialTransform;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputMappingContext> DefaultMappingContext;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> MoveAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> LookAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> InteractAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> SecondaryInteractAction;
};
