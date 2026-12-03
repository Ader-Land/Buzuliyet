#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "BuzFactsWidget.generated.h"

class UBorder;
class UTextBlock;
class UVerticalBox;

DECLARE_DYNAMIC_MULTICAST_DELEGATE(FBuzOnFactsClosed);

/**
 * The "Gercek ve kurgu" screen after the epilogue (GDD "Gercek ve kurgu ekrani"): what was fiction, what is real (with its sources), what can be
 * done. It cannot be skipped: the continue line appears only after DA_UIStyle.FactsMinSeconds; then Enter, Space, E, a click or the gamepad's
 * bottom face button closes it. All text is ST_UI (Facts_*); WBP_Facts is only the layout (a full-screen Backdrop and the Body column).
 */
UCLASS(Abstract)
class BUZULIYET_API UBuzFactsWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	UFUNCTION(BlueprintCallable, Category = "Facts")
	void Close();

	UFUNCTION(BlueprintPure, Category = "Facts")
	bool CanContinue() const { return Elapsed >= MinSeconds; }

	UPROPERTY(BlueprintAssignable, Category = "Facts")
	FBuzOnFactsClosed OnClosed;

protected:
	virtual void NativeConstruct() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;
	virtual FReply NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;

	UPROPERTY(meta = (BindWidget)) TObjectPtr<UBorder> Backdrop;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UVerticalBox> Body;

private:
	UTextBlock* AddText(FName Key, const FSlateFontInfo& Font, const FLinearColor& Colour, float SpaceBefore);

	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> ContinueText;

	float Elapsed = 0.f;
	float MinSeconds = 30.f;
	bool bClosed = false;
};
