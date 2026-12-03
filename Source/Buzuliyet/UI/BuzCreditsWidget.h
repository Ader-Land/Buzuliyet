#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "BuzCreditsWidget.generated.h"

class UBorder;
class USizeBox;
class UTextBlock;
class UVerticalBox;

DECLARE_DYNAMIC_MULTICAST_DELEGATE(FBuzOnCreditsFinished);

/**
 * The credits (ST_UI Credits_*): a slow upward scroll on black, the last line stopping in the middle, then a fade. At the end of the game they
 * follow the facts screen and cannot be skipped; from the main menu (bSkippable) Esc, Enter, a click or the gamepad's face buttons close them.
 * WBP_Credits is only the layout: a full-screen Backdrop and a Column (a size box on the canvas, top centre, auto size) holding Body.
 * Speed and the final hold come from DA_UIStyle.
 */
UCLASS(Abstract)
class BUZULIYET_API UBuzCreditsWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Set before the widget is added: the main menu's credits can be closed, the end of the game's cannot. */
	UPROPERTY(BlueprintReadWrite, Category = "Credits")
	bool bSkippable = false;

	UFUNCTION(BlueprintCallable, Category = "Credits")
	void Finish();

	/** Broadcast once, when the scroll and the fade are over or a skippable roll is closed. */
	UPROPERTY(BlueprintAssignable, Category = "Credits")
	FBuzOnCreditsFinished OnFinished;

protected:
	virtual void NativeConstruct() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;
	virtual FReply NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;

	UPROPERTY(meta = (BindWidget)) TObjectPtr<UBorder> Backdrop;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<USizeBox> Column;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UVerticalBox> Body;

private:
	UTextBlock* AddText(FName Key, const FSlateFontInfo& Font, const FLinearColor& Colour, float SpaceBefore);

	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> LastLine;

	float Offset = 0.f;
	float HoldElapsed = 0.f;
	bool bStarted = false;
	bool bFinished = false;
};
