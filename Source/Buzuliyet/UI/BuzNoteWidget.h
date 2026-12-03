#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "BuzNoteWidget.generated.h"

class UBorder;
class UTextBlock;

DECLARE_DYNAMIC_MULTICAST_DELEGATE(FBuzOnNoteClosed);

/**
 * Reading screen of a written note (GDD "Yazili notlar"): a sheet of paper with a title and the handwritten text, both from ST_UI. The world keeps
 * running (no pause) but Araz stands still while he reads; Esc, E, Enter or the gamepad's face buttons put the note down. WBP_Note is only the
 * layout; the look comes from DA_UIStyle (NotePaper, NoteInk).
 */
UCLASS(Abstract)
class BUZULIYET_API UBuzNoteWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Fills the sheet (ST_UI keys). */
	void SetNote(FName TitleKey, FName BodyKey);

	UFUNCTION(BlueprintCallable, Category = "Note")
	void Close();

	UPROPERTY(BlueprintAssignable, Category = "Note")
	FBuzOnNoteClosed OnClosed;

protected:
	virtual void NativeConstruct() override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;
	virtual FReply NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;

	UPROPERTY(meta = (BindWidget)) TObjectPtr<UBorder> Panel;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> TitleText;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> BodyText;
	UPROPERTY(meta = (BindWidgetOptional)) TObjectPtr<UTextBlock> HintText;

private:
	bool bClosed = false;
};
