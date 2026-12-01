#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "BuzHudWidget.generated.h"

class UBorder;
class UImage;
class UInputAction;
class UMaterialInstanceDynamic;
class UTextBlock;
class UTexture2D;
class UBuzUIStyle;

/**
 * In-game HUD in the "ice and ember" style. Mostly invisible: the four meter rings fade in only while a value changes,
 * runs low or the Tab screen is open; a dot marks the aim and grows into a hold ring; prompts carry the real key;
 * subtitles and hints share one fading strip; a toast confirms saves. WBP_Hud only lays the widgets out (names below);
 * colours, fonts, icons and materials come from DA_UIStyle at construction.
 */
UCLASS(Abstract)
class BUZULIYET_API UBuzHudWidget : public UUserWidget
{
	GENERATED_BODY()

protected:
	virtual void NativeConstruct() override;
	virtual void NativeDestruct() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

	// meters
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UWidget> HeatBox;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UImage> HeatRing;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UImage> HeatIcon;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UImage> HeatTrend;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UWidget> HungerBox;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UImage> HungerRing;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UImage> HungerIcon;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UWidget> ThirstBox;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UImage> ThirstRing;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UImage> ThirstIcon;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UWidget> FatigueBox;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UImage> FatigueRing;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UImage> FatigueIcon;

	// aim, hold and prompts
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UImage> CrossDot;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UImage> HoldRing;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UWidget> PromptRow;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UBorder> PromptKeyFrame;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> PromptKey;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> PromptText;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UWidget> SecondaryRow;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UBorder> SecondaryKeyFrame;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> SecondaryKey;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> SecondaryPromptText;

	// subtitles, hints and the save toast
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UBorder> SubtitleBox;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UImage> SubtitleIcon;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> SubtitleText;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UWidget> SaveToast;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UImage> SaveToastIcon;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> SaveToastText;

private:
	struct FVitalView
	{
		UWidget* Box = nullptr;
		UImage* Ring = nullptr;
		UMaterialInstanceDynamic* RingMaterial = nullptr;
		FLinearColor Color;
		float Shown = 0.f;        // current opacity
		float Linger = 0.f;       // seconds left before fading
		float LastValue = -1.f;
		float Rate = 0.f;         // smoothed points per minute
	};

	void ApplyStyle();
	void SetupVital(FVitalView& View, UWidget* Box, UImage* Ring, UImage* Icon, UTexture2D* IconTexture, const FLinearColor& Color);
	void TickVital(FVitalView& View, float Value, float ExternalRate, bool bForce, float Dt);
	void StyleKeyFrame(UBorder* Frame, UTextBlock* Key);
	FText KeyLabelFor(const UInputAction* Action) const;
	void TickSubtitle(float Dt);

	UFUNCTION()
	void HandleGameSaved();

	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Materials;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> HoldMaterial;
	UPROPERTY(Transient) TObjectPtr<const UBuzUIStyle> Style;

	FVitalView Heat, Hunger, Thirst, Fatigue;
	float Clock = 0.f;
	float SubtitleAlpha = 0.f;
	FText ShownSubtitle;
	/** Look of the subtitle on screen: kind and speaker, so a change of either restyles it. */
	int32 ShownSubtitleStyle = -1;
	float ToastRemaining = 0.f;
	float KeyRefresh = 0.f;
	FText InteractKeyText;
	FText SecondaryKeyText;
	float DotScale = 1.f;
};
