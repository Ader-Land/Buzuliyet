#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "BuzuliyetPlayerController.generated.h"

class UBuzHudWidget;
class UBuzInventoryScreenWidget;
class UBuzMenuWidget;
class UBuzNoteWidget;
class UInputAction;

UCLASS()
class BUZULIYET_API ABuzuliyetPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	virtual void BeginPlay() override;
	virtual void SetupInputComponent() override;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "UI")
	TSubclassOf<UBuzHudWidget> HudWidgetClass;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "UI")
	TSubclassOf<UBuzInventoryScreenWidget> InventoryWidgetClass;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> InventoryAction;

	/** Opens or closes the Tab screen. The game keeps running while it is open. */
	UFUNCTION(BlueprintCallable, Category = "UI")
	void ToggleInventory();

	UFUNCTION(BlueprintPure, Category = "UI")
	bool IsInventoryOpen() const { return bInventoryOpen; }

	/** Esc: opens or closes the pause menu (closes the Tab screen first when it is open). The world pauses. */
	UFUNCTION(BlueprintCallable, Category = "UI")
	void SetPauseMenuOpen(bool bOpen);

	UFUNCTION(BlueprintPure, Category = "UI")
	bool IsPauseMenuOpen() const { return bPauseOpen; }

	/** Shows a written note (ST_UI keys). The world keeps running; Araz stands still and does not look around until the note is put down. */
	UFUNCTION(BlueprintCallable, Category = "UI")
	void OpenNote(FName TitleKey, FName BodyKey);

	UFUNCTION(BlueprintPure, Category = "UI")
	bool IsNoteOpen() const { return Note != nullptr; }

	/** IA_Pause (Esc / gamepad menu); loaded by path when not set. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> PauseAction;

	/** Toggle the on-screen survival debug readout. */
	UFUNCTION(Exec)
	void BuzDebug();

	/** BuzClothing 0.64 : set clothing protection (0-1) for testing. */
	UFUNCTION(Exec)
	void BuzClothing(float Protection01);

	/** BuzTime 13.5 : set the in-game clock (0-24). */
	UFUNCTION(Exec)
	void BuzTime(float Hour);

	/** BuzTimeSpeed 10 : run the clock and the storm timer faster. */
	UFUNCTION(Exec)
	void BuzTimeSpeed(float Scale);

	/** BuzStorm 0.0 - 1.0 holds the storm at that intensity; a negative value returns to the schedule. */
	UFUNCTION(Exec)
	void BuzStorm(float Intensity01);

	/** BuzStormNow : start a storm immediately. */
	UFUNCTION(Exec)
	void BuzStormNow();

	/** BuzStormEnd : end the current storm. */
	UFUNCTION(Exec)
	void BuzStormEnd();

	/** BuzWeather : toggle the on-screen time and storm readout. */
	UFUNCTION(Exec)
	void BuzWeather();

	/** BuzMeter Heat|Hunger|Thirst|Fatigue 0-100 */
	UFUNCTION(Exec)
	void BuzMeter(const FString& MeterName, float Value);

	/** BuzSimSpeed 5 : run the survival simulation faster for testing. */
	UFUNCTION(Exec)
	void BuzSimSpeed(float Speed);

	/** BuzFire 1/0 : pretend to stand next to a fire. */
	UFUNCTION(Exec)
	void BuzFire(int32 bOn);

	/** BuzFlag Midpoint : set a story flag for testing; BuzFlag alone lists the flags. */
	UFUNCTION(Exec)
	void BuzFlag(const FString& FlagName);

	/** BuzCinematic Opening|FinalDrive|Epilogue : play a cinematic (testing; players cannot skip or start them). */
	UFUNCTION(Exec)
	void BuzCinematic(const FString& Id);

	/** BuzLook 1 15 : show the town sunny (0-1) at an hour (negative: the game clock), as the cinematics do (testing only). */
	UFUNCTION(Exec)
	void BuzLook(float Sunny01, float Hour = -1.f);

	/** BuzCinematicStop : end the playing cinematic without its end effects (testing only). */
	UFUNCTION(Exec)
	void BuzCinematicStop();

	/** BuzSave : write the save slot now. */
	UFUNCTION(Exec)
	void BuzSave();

	/** BuzLoad : restore the save slot now. */
	UFUNCTION(Exec)
	void BuzLoad();

private:
	UPROPERTY()
	TObjectPtr<UBuzHudWidget> Hud;

	UPROPERTY()
	TObjectPtr<UBuzInventoryScreenWidget> InventoryScreen;

	bool bInventoryOpen = false;
	bool bPauseOpen = false;

	UPROPERTY()
	TObjectPtr<UBuzMenuWidget> PauseMenu;

	UPROPERTY()
	TObjectPtr<UBuzNoteWidget> Note;

	UFUNCTION()
	void HandleNoteClosed();

	void HandlePausePressed();

	class UBuzVitalsComponent* GetVitals() const;
	int32 FakeFireOverlaps = 0;
};
