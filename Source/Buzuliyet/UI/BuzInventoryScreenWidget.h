#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Survival/BuzSurvivalTypes.h"
#include "BuzInventoryScreenWidget.generated.h"

class UBackgroundBlur;
class UBorder;
class UButton;
class UBuzSlotButton;
class UBuzUIStyle;
class UImage;
class UProgressBar;
class UTextBlock;
class UUniformGridPanel;

/**
 * Tab screen in the "ice and ember" style: worn clothing (2 x 2 around a silhouette), the inventory grid with icon tiles,
 * and a detail panel for the selection. The WBP only holds the named panels; tiles are built here so the slot count
 * follows the settings, and all colours, fonts and icons come from DA_UIStyle. Keyboard: arrows select, the interact key
 * or Enter uses, Esc closes.
 */
UCLASS(Abstract)
class BUZULIYET_API UBuzInventoryScreenWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Selects an inventory slot (bClothing false) or a worn clothing slot (bClothing true). */
	UFUNCTION(BlueprintCallable, Category = "Inventory")
	void SelectSlot(int32 Index, bool bClothing);

	/** Uses the selected inventory item, or takes off the selected clothing. */
	UFUNCTION(BlueprintCallable, Category = "Inventory")
	void ActivateSelection();

	/** Drops the selected inventory stack on the floor in front of the player (worn clothing is not dropped). */
	UFUNCTION(BlueprintCallable, Category = "Inventory")
	void DropSelection();

	void Refresh();

protected:
	virtual void NativeConstruct() override;
	virtual void NativeDestruct() override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;

	UPROPERTY(meta = (BindWidget)) TObjectPtr<UBackgroundBlur> Blur;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UImage> Shade;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UBorder> ClothingPanel;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UBorder> InventoryPanel;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UBorder> DetailPanel;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> ClothingTitleText;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> ProtectionText;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UImage> Silhouette;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UUniformGridPanel> ClothingGrid;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> TitleText;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> CapacityText;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UUniformGridPanel> InventoryGrid;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> FooterText;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> DetailHeaderText;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UImage> DetailIcon;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> DetailTitleText;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> DetailDescText;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> DetailBodyText;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UButton> ActionButton;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UBorder> ActionKeyFrame;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> ActionKey;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> ActionButtonText;

private:
	UFUNCTION()
	void HandleSlotClicked(int32 Index, bool bClothing);

	UFUNCTION()
	void HandleActionClicked();

	UFUNCTION()
	void HandleDataChanged();

	/** One tile: the button and the pieces drawn on it. */
	struct FTile
	{
		UBuzSlotButton* Button = nullptr;
		UImage* Icon = nullptr;
		UTextBlock* Count = nullptr;
		UTextBlock* Label = nullptr;   // clothing slot name
		UTextBlock* Note = nullptr;    // clothing protection
		UProgressBar* Charge = nullptr;
	};

	void ApplyStyle();
	void BuildTiles();
	FTile MakeTile(int32 Index, bool bClothing);
	void StyleTile(const FTile& Tile, bool bSelected);
	void MoveSelection(int32 DX, int32 DY);
	class ABuzuliyetCharacter* GetCharacter() const;

	/** Keeps the runtime-built widgets alive (FTile holds raw pointers into this set). */
	UPROPERTY(Transient) TArray<TObjectPtr<UWidget>> Built;
	UPROPERTY(Transient) TObjectPtr<const UBuzUIStyle> Style;

	TArray<FTile> InventoryTiles;
	TArray<FTile> ClothingTiles;
	int32 SelectedIndex = INDEX_NONE;
	bool bSelectedClothing = false;
};
