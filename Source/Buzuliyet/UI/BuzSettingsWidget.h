#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "BuzSettingsWidget.generated.h"

class UBorder;
class UBuzSlotButton;
class UBuzUIStyle;
class UTextBlock;
class UVerticalBox;

DECLARE_DYNAMIC_MULTICAST_DELEGATE(FBuzOnSettingsClosed);

UENUM()
enum class EBuzSetting : uint8
{
	Quality,
	WindowMode,
	VSync,
	Volume,
	MusicVolume,
	EffectsVolume,
	VoiceVolume,
	Sensitivity,
	InvertY,
	Subtitles
};

/**
 * Options screen (GDD "Menu ve ayarlar": sound, graphics, mouse sensitivity, subtitles). One row per option with
 * a value between two arrows; Up/Down choose the row, Left/Right change it, Esc saves and closes. Values live in
 * UBuzGameUserSettings and apply at once.
 */
UCLASS(Abstract)
class BUZULIYET_API UBuzSettingsWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	UPROPERTY(BlueprintAssignable, Category = "Settings")
	FBuzOnSettingsClosed OnClosed;

	UFUNCTION(BlueprintCallable, Category = "Settings")
	void Close();

protected:
	virtual void NativeConstruct() override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;

	UPROPERTY(meta = (BindWidget)) TObjectPtr<UBorder> Panel;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> TitleText;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UVerticalBox> RowList;
	UPROPERTY(meta = (BindWidgetOptional)) TObjectPtr<UTextBlock> HintText;

private:
	struct FRow
	{
		EBuzSetting Setting = EBuzSetting::Quality;
		FName LabelKey;
		int32 Min = 0;
		int32 Max = 1;
		UBuzSlotButton* RowButton = nullptr;
		UTextBlock* Label = nullptr;
		UTextBlock* Value = nullptr;
		UBuzSlotButton* Left = nullptr;
		UBuzSlotButton* Right = nullptr;
	};

	int32 GetValue(EBuzSetting Setting) const;
	void SetValue(EBuzSetting Setting, int32 Value);
	FText FormatValue(EBuzSetting Setting, int32 Value) const;
	void Change(int32 Row, int32 Delta);
	void Select(int32 Row);
	void RefreshRows();

	UFUNCTION()
	void HandleRowHovered(int32 Index, bool bUnused);

	UFUNCTION()
	void HandleArrowClicked(int32 Index, bool bRight);

	UPROPERTY(Transient) TArray<TObjectPtr<UWidget>> Built;
	UPROPERTY(Transient) TObjectPtr<const UBuzUIStyle> Style;

	TArray<FRow> Rows;
	int32 Selected = 0;
};
