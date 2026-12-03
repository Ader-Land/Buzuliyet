#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "BuzMenuWidget.generated.h"

class UBuzSettingsWidget;
class UBuzSlotButton;
class UBuzUIStyle;
class UImage;
class UTextBlock;
class UVerticalBox;

UENUM()
enum class EBuzMenuAction : uint8
{
	Continue,
	NewGame,
	Settings,
	Quit,
	Resume,
	LoadLast,
	MainMenu,
	Credits
};

/**
 * A vertical list of large words with an ember bar beside the chosen one (main menu and pause menu share it).
 * Mouse hover or Up/Down chooses, click/Enter acts, Esc goes back. Entries are built here; WBPs only lay out the
 * named widgets, and the look comes from DA_UIStyle.
 */
UCLASS(Abstract)
class BUZULIYET_API UBuzMenuWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Brings keyboard focus back after a sub-screen closes. */
	void FocusMenu();

protected:
	struct FEntry
	{
		FName TextKey;
		EBuzMenuAction Action = EBuzMenuAction::Quit;
		bool bEnabled = true;
		UBuzSlotButton* Button = nullptr;
		UImage* Bar = nullptr;
		UTextBlock* Label = nullptr;
	};

	virtual void NativeConstruct() override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;

	/** Subclasses list their entries (text key, action, enabled). */
	virtual void BuildEntries(TArray<FEntry>& Out) const PURE_VIRTUAL(UBuzMenuWidget::BuildEntries, );
	/** Esc / gamepad back. */
	virtual void OnBack() {}
	/** The title screen's logo is larger than the pause heading. */
	virtual int32 TitleSize() const { return 76; }

	void Activate(EBuzMenuAction Action);
	void Select(int32 Index);
	void OpenSettings();

	UFUNCTION()
	void HandleEntryClicked(int32 Index, bool bUnused);

	UFUNCTION()
	void HandleEntryHovered(int32 Index, bool bUnused);

	UFUNCTION()
	void HandleSettingsClosed();

	void OpenCredits();

	UFUNCTION()
	void HandleCreditsFinished();

	UPROPERTY(meta = (BindWidget)) TObjectPtr<UVerticalBox> MenuList;
	UPROPERTY(meta = (BindWidgetOptional)) TObjectPtr<UTextBlock> TitleText;
	UPROPERTY(meta = (BindWidgetOptional)) TObjectPtr<UTextBlock> TaglineText;
	UPROPERTY(meta = (BindWidgetOptional)) TObjectPtr<UTextBlock> HintText;
	UPROPERTY(meta = (BindWidgetOptional)) TObjectPtr<UImage> Backdrop;

	UPROPERTY(Transient) TArray<TObjectPtr<UWidget>> Built;
	UPROPERTY(Transient) TObjectPtr<const UBuzUIStyle> Style;
	UPROPERTY(Transient) TObjectPtr<UBuzSettingsWidget> Settings;

	TArray<FEntry> Entries;
	int32 Selected = 0;
};

/** Title screen: Devam (when a save exists), Yeni oyun, Ayarlar, Emegi gecenler, Cikis. */
UCLASS(Abstract)
class BUZULIYET_API UBuzMainMenuWidget : public UBuzMenuWidget
{
	GENERATED_BODY()

protected:
	virtual void BuildEntries(TArray<FEntry>& Out) const override;
};

/** Esc in game: Devam et, Ayarlar, Son kayda don, Ana menu, Cikis. The world is paused while it is open. */
UCLASS(Abstract)
class BUZULIYET_API UBuzPauseMenuWidget : public UBuzMenuWidget
{
	GENERATED_BODY()

protected:
	virtual void BuildEntries(TArray<FEntry>& Out) const override;
	virtual void OnBack() override;
	virtual int32 TitleSize() const override { return 48; }
};
