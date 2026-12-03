#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Engine/DataAsset.h"
#include "Fonts/SlateFontInfo.h"
#include "Styling/SlateBrush.h"
#include "BuzUIStyle.generated.h"

class UFont;
class UMaterialInterface;
class UTexture2D;
class UUserWidget;

namespace BuzUI
{
	/** The colour with its alpha scaled (shared here: per-file copies clash in unity builds). */
	inline FLinearColor WithAlpha(FLinearColor C, float A)
	{
		C.A *= A;
		return C;
	}
}

/**
 * The look of every screen ("ice and ember"): colours, fonts, icons and the HUD visibility rules, in one data asset
 * (DA_UIStyle) so the art pass never touches code. Widgets read it through Get().
 */
UCLASS(BlueprintType)
class BUZULIYET_API UBuzUIStyle : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	UBuzUIStyle();

	/** DA_UIStyle, or built-in defaults when the asset is missing. */
	static const UBuzUIStyle* Get();

	/** Rounded panel/tile brush: fill, 1-2 px outline, corner radius in px. */
	static FSlateBrush RoundedBrush(const FLinearColor& Fill, const FLinearColor& Outline, float OutlineWidth, float Radius);

	/** Display name of the keyboard key bound to an input action (falls back to the first key), for on-screen key caps. */
	static FText KeyLabel(const class APlayerController* PC, const class UInputAction* Action);

	FSlateFontInfo DisplayFontInfo(int32 Size, FName Typeface = TEXT("Regular")) const;
	FSlateFontInfo BodyFontInfo(int32 Size, FName Typeface = TEXT("Regular")) const;

	// ---- colours
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Colour") FLinearColor Panel;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Colour") FLinearColor Text;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Colour") FLinearColor Secondary;
	/** Subtitle tint of the mother's and father's voices in the recorded message. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Colour") FLinearColor MotherColor = FLinearColor(0.91f, 0.64f, 0.35f);
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Colour") FLinearColor FatherColor = FLinearColor(0.78f, 0.84f, 0.90f);
	/** Subtitle tint of the townspeople's recordings (a tired, dusty tone apart from the family's). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Colour") FLinearColor TownspersonColor = FLinearColor(0.80f, 0.76f, 0.66f);
	/** The written notes: the paper and the ink on it. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Colour") FLinearColor NotePaper = FLinearColor(0.86f, 0.82f, 0.72f, 0.97f);
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Colour") FLinearColor NoteInk = FLinearColor(0.10f, 0.10f, 0.13f);
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Colour") FLinearColor Muted;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Colour") FLinearColor Warm;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Colour") FLinearColor Danger;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Colour") FLinearColor HeatColor;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Colour") FLinearColor HungerColor;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Colour") FLinearColor ThirstColor;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Colour") FLinearColor FatigueColor;
	/** Unfilled part of a meter ring. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Colour") FLinearColor RingTrack;

	// ---- fonts (OFL: Oswald for headings and labels, Barlow for running text)
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Font") TObjectPtr<UFont> DisplayFont;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Font") TObjectPtr<UFont> BodyFont;

	// ---- materials
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Material") TObjectPtr<UMaterialInterface> RingMaterial;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Material") TObjectPtr<UMaterialInterface> ScrimMaterial;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Material") TObjectPtr<UMaterialInterface> FrostMaterial;

	// ---- screens
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Screen") TSoftClassPtr<UUserWidget> MainMenuClass;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Screen") TSoftClassPtr<UUserWidget> PauseMenuClass;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Screen") TSoftClassPtr<UUserWidget> SettingsClass;
	/** The reading screen of the written notes (WBP_Note). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Screen") TSoftClassPtr<UUserWidget> NoteClass;
	/** The "Gercek ve kurgu" screen after the epilogue (WBP_Facts). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Screen") TSoftClassPtr<UUserWidget> FactsClass;
	/** The facts screen cannot be left before this (reading time); then the continue button appears. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Screen", meta = (ClampMin = "0.0")) float FactsMinSeconds = 30.f;
	/** The credits roll (WBP_Credits): after the facts screen at the end of the game, and from the main menu. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Screen") TSoftClassPtr<UUserWidget> CreditsClass;
	/** Scroll speed of the credits, slate units per second. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Screen", meta = (ClampMin = "1.0")) float CreditsScrollSpeed = 45.f;
	/** How long the last credits line stays in the middle before the fade. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Screen", meta = (ClampMin = "0.0")) float CreditsEndHoldSeconds = 4.f;

	// ---- icons (game-icons.net, CC BY 3.0)
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Icon") TObjectPtr<UTexture2D> HeatIcon;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Icon") TObjectPtr<UTexture2D> HungerIcon;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Icon") TObjectPtr<UTexture2D> ThirstIcon;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Icon") TObjectPtr<UTexture2D> FatigueIcon;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Icon") TObjectPtr<UTexture2D> RadioIcon;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Icon") TObjectPtr<UTexture2D> SaveIcon;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Icon") TObjectPtr<UTexture2D> TrendUpIcon;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Icon") TObjectPtr<UTexture2D> TrendDownIcon;

	// ---- HUD rules (GDD "Arayuz": meters fade away while full and steady)
	/** A meter stays visible while its value (0-1) is below this. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "HUD", meta = (ClampMin = "0.0", ClampMax = "1.0")) float VitalVisibleBelow = 0.6f;
	/** A meter shows while it changes faster than this many points per minute. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "HUD", meta = (ClampMin = "0.0")) float VitalShowRatePerMinute = 3.f;
	/** Below this the ring turns to the danger colour and pulses. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "HUD", meta = (ClampMin = "0.0", ClampMax = "1.0")) float VitalCriticalBelow = 0.25f;
	/** Seconds a meter lingers after the reason to show it is gone. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "HUD", meta = (ClampMin = "0.0")) float VitalLingerSeconds = 4.f;
	/** Seconds all meters show after the game starts. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "HUD", meta = (ClampMin = "0.0")) float VitalStartupSeconds = 6.f;
	/** Heat change (points per minute) that shows the warming/cooling arrow. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "HUD", meta = (ClampMin = "0.0")) float HeatTrendRatePerMinute = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "HUD", meta = (ClampMin = "0.01")) float FadeSeconds = 0.4f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "HUD", meta = (ClampMin = "0.01")) float SubtitleFadeSeconds = 0.25f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "HUD", meta = (ClampMin = "0.1")) float SaveToastSeconds = 2.5f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "HUD") int32 PromptFontSize = 18;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "HUD") int32 KeyFontSize = 14;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "HUD") int32 SubtitleFontSize = 24;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "HUD") int32 ToastFontSize = 15;

	/** Edge frost on screen at full cold (0-1 of the post-process amount). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Screen", meta = (ClampMin = "0.0", ClampMax = "1.0")) float FrostAtFullCold = 0.55f;
};
