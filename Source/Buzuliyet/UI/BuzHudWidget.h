#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "BuzHudWidget.generated.h"

class UProgressBar;
class UTextBlock;

/**
 * In-game HUD: four meter bars and the interaction prompt with its hold progress.
 * The WBP only has to contain widgets with the names below; all values are driven from C++.
 */
UCLASS(Abstract)
class BUZULIYET_API UBuzHudWidget : public UUserWidget
{
	GENERATED_BODY()

protected:
	virtual void NativeConstruct() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

	UPROPERTY(meta = (BindWidget)) TObjectPtr<UProgressBar> HeatBar;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UProgressBar> HungerBar;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UProgressBar> ThirstBar;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UProgressBar> FatigueBar;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> PromptText;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> SecondaryPromptText;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UProgressBar> HoldBar;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> HintText;
	/** Inner-voice and radio subtitles (bottom centre, above the prompt). */
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> SubtitleText;
};
