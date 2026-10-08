#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Survival/BuzSurvivalTypes.h"
#include "BuzInventoryScreenWidget.generated.h"

class UButton;
class UBuzSlotButton;
class UTextBlock;
class UUniformGridPanel;
class UVerticalBox;

/**
 * Tab screen: inventory grid and clothing slots on one screen. The WBP only holds the named containers;
 * the slot buttons are created here so the slot count always follows the settings.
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

	void Refresh();

protected:
	virtual void NativeConstruct() override;
	virtual void NativeDestruct() override;

	UPROPERTY(meta = (BindWidget)) TObjectPtr<UUniformGridPanel> InventoryGrid;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UVerticalBox> ClothingList;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> TitleText;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> ClothingTitleText;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> DetailTitleText;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> DetailBodyText;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UButton> ActionButton;
	UPROPERTY(meta = (BindWidget)) TObjectPtr<UTextBlock> ActionButtonText;

private:
	UFUNCTION()
	void HandleSlotClicked(int32 Index, bool bClothing);

	UFUNCTION()
	void HandleActionClicked();

	UFUNCTION()
	void HandleDataChanged();

	void BuildSlotButtons();
	class ABuzuliyetCharacter* GetCharacter() const;

	UPROPERTY()
	TArray<TObjectPtr<UBuzSlotButton>> InventoryButtons;

	UPROPERTY()
	TArray<TObjectPtr<UBuzSlotButton>> ClothingButtons;

	UPROPERTY()
	TArray<TObjectPtr<UTextBlock>> InventoryLabels;

	UPROPERTY()
	TArray<TObjectPtr<UTextBlock>> ClothingLabels;

	int32 SelectedIndex = INDEX_NONE;
	bool bSelectedClothing = false;
};
