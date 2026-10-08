#include "UI/BuzInventoryScreenWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Button.h"
#include "Components/TextBlock.h"
#include "Components/UniformGridPanel.h"
#include "Components/UniformGridSlot.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Core/BuzuliyetCharacter.h"
#include "Survival/BuzClothingComponent.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"
#include "UI/BuzSlotButton.h"
#include "UI/BuzText.h"

namespace
{
	const TCHAR* ClothingSlotKey(EBuzClothingSlot Slot)
	{
		switch (Slot)
		{
		case EBuzClothingSlot::Coat: return TEXT("Slot_Coat");
		case EBuzClothingSlot::Pants: return TEXT("Slot_Pants");
		case EBuzClothingSlot::Gloves: return TEXT("Slot_Gloves");
		default: return TEXT("Slot_HatBoots");
		}
	}

	constexpr int32 GridColumns = 5;
}

ABuzuliyetCharacter* UBuzInventoryScreenWidget::GetCharacter() const
{
	return Cast<ABuzuliyetCharacter>(GetOwningPlayerPawn());
}

void UBuzInventoryScreenWidget::NativeConstruct()
{
	Super::NativeConstruct();

	TitleText->SetText(BuzText::Get(TEXT("Inv_Title")));
	ClothingTitleText->SetText(BuzText::Get(TEXT("Inv_Clothing")));
	ActionButton->OnClicked.AddDynamic(this, &UBuzInventoryScreenWidget::HandleActionClicked);

	BuildSlotButtons();

	if (ABuzuliyetCharacter* Character = GetCharacter())
	{
		Character->GetInventory()->OnInventoryChanged.AddDynamic(this, &UBuzInventoryScreenWidget::HandleDataChanged);
		Character->GetClothing()->OnClothingChanged.AddDynamic(this, &UBuzInventoryScreenWidget::HandleDataChanged);
	}
	Refresh();
}

void UBuzInventoryScreenWidget::NativeDestruct()
{
	if (ABuzuliyetCharacter* Character = GetCharacter())
	{
		Character->GetInventory()->OnInventoryChanged.RemoveDynamic(this, &UBuzInventoryScreenWidget::HandleDataChanged);
		Character->GetClothing()->OnClothingChanged.RemoveDynamic(this, &UBuzInventoryScreenWidget::HandleDataChanged);
	}
	Super::NativeDestruct();
}

void UBuzInventoryScreenWidget::BuildSlotButtons()
{
	const ABuzuliyetCharacter* Character = GetCharacter();
	if (!Character)
	{
		return;
	}

	InventoryGrid->ClearChildren();
	ClothingList->ClearChildren();
	InventoryButtons.Reset();
	ClothingButtons.Reset();
	InventoryLabels.Reset();
	ClothingLabels.Reset();
	InventoryGrid->SetMinDesiredSlotWidth(150.f);
	InventoryGrid->SetMinDesiredSlotHeight(64.f);
	InventoryGrid->SetSlotPadding(FMargin(4.f));

	auto MakeButton = [this](int32 Index, bool bClothing, UTextBlock*& OutLabel) -> UBuzSlotButton*
	{
		UBuzSlotButton* Button = WidgetTree->ConstructWidget<UBuzSlotButton>(UBuzSlotButton::StaticClass());
		OutLabel = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		Button->AddChild(OutLabel);
		Button->Setup(Index, bClothing);
		Button->OnSlotClicked.AddDynamic(this, &UBuzInventoryScreenWidget::HandleSlotClicked);
		return Button;
	};

	const int32 SlotCount = Character->GetInventory()->GetSlotCount();
	for (int32 Index = 0; Index < SlotCount; ++Index)
	{
		UTextBlock* Label = nullptr;
		UBuzSlotButton* Button = MakeButton(Index, false, Label);
		InventoryButtons.Add(Button);
		InventoryLabels.Add(Label);
		if (UUniformGridSlot* GridSlot = InventoryGrid->AddChildToUniformGrid(Button, Index / GridColumns, Index % GridColumns))
		{
			GridSlot->SetHorizontalAlignment(HAlign_Fill);
			GridSlot->SetVerticalAlignment(VAlign_Fill);
		}
	}

	for (int32 Index = 0; Index < static_cast<int32>(EBuzClothingSlot::Count); ++Index)
	{
		UTextBlock* Label = nullptr;
		UBuzSlotButton* Button = MakeButton(Index, true, Label);
		ClothingButtons.Add(Button);
		ClothingLabels.Add(Label);
		if (UVerticalBoxSlot* BoxSlot = ClothingList->AddChildToVerticalBox(Button))
		{
			BoxSlot->SetPadding(FMargin(0.f, 0.f, 0.f, 6.f));
			BoxSlot->SetHorizontalAlignment(HAlign_Fill);
		}
	}
}

void UBuzInventoryScreenWidget::Refresh()
{
	const ABuzuliyetCharacter* Character = GetCharacter();
	if (!Character)
	{
		return;
	}

	const TArray<FBuzInventorySlot>& Slots = Character->GetInventory()->GetSlots();
	for (int32 Index = 0; Index < InventoryLabels.Num(); ++Index)
	{
		const FBuzInventorySlot& InvSlot = Slots.IsValidIndex(Index) ? Slots[Index] : FBuzInventorySlot();
		FText Text = BuzText::Get(TEXT("Inv_Empty"));
		if (!InvSlot.IsEmpty())
		{
			Text = InvSlot.Count > 1 ? FText::Format(BuzText::Get(TEXT("Inv_Stack")), InvSlot.Item->GetDisplayName(), FText::AsNumber(InvSlot.Count))
									 : InvSlot.Item->GetDisplayName();
		}
		InventoryLabels[Index]->SetText(Text);
	}

	for (int32 Index = 0; Index < ClothingLabels.Num(); ++Index)
	{
		const EBuzClothingSlot WornSlot = static_cast<EBuzClothingSlot>(Index);
		const UBuzItemDefinition* Worn = Character->GetClothing()->GetWorn(WornSlot);
		ClothingLabels[Index]->SetText(FText::Format(BuzText::Get(TEXT("Inv_ClothingSlot")), BuzText::Get(ClothingSlotKey(WornSlot)),
			Worn ? Worn->GetDisplayName() : BuzText::Get(TEXT("Inv_Empty"))));
	}

	// Selection details.
	const UBuzItemDefinition* Item = nullptr;
	int32 Charges = 0;
	FText ActionText = FText::GetEmpty();
	if (bSelectedClothing)
	{
		Item = Character->GetClothing()->GetWorn(static_cast<EBuzClothingSlot>(FMath::Max(0, SelectedIndex)));
		if (Item)
		{
			ActionText = BuzText::Get(TEXT("Inv_Unequip"));
		}
	}
	else if (Slots.IsValidIndex(SelectedIndex) && !Slots[SelectedIndex].IsEmpty())
	{
		Item = Slots[SelectedIndex].Item;
		Charges = Slots[SelectedIndex].Charges;
		switch (Item->ItemType)
		{
		case EBuzItemType::Food:
		case EBuzItemType::Drink:
			ActionText = Item->CookResult ? FText::GetEmpty() : BuzText::Get(TEXT("Inv_Use"));
			break;
		case EBuzItemType::Clothing:
			ActionText = BuzText::Get(TEXT("Inv_Equip"));
			break;
		case EBuzItemType::Deployable:
			ActionText = BuzText::Get(TEXT("Inv_Place"));
			break;
		default:
			break;
		}
	}

	FText Title = FText::GetEmpty();
	TArray<FText> Lines;
	if (Item)
	{
		Title = Item->GetDisplayName();
		if (Item->ItemType == EBuzItemType::Clothing)
		{
			Lines.Add(FText::Format(BuzText::Get(TEXT("Inv_Protection")), FText::AsNumber(FMath::RoundToInt(Item->ClothingProtection * 100.f))));
		}
		if (Item->HungerRestore > 0.f)
		{
			Lines.Add(FText::Format(BuzText::Get(TEXT("Inv_Hunger")), FText::AsNumber(FMath::RoundToInt(Item->HungerRestore))));
		}
		if (Item->ThirstRestore > 0.f)
		{
			Lines.Add(FText::Format(BuzText::Get(TEXT("Inv_Thirst")), FText::AsNumber(FMath::RoundToInt(Item->ThirstRestore))));
		}
		if (Item->CookResult)
		{
			Lines.Add(BuzText::Get(TEXT("Inv_NeedsHeat")));
		}
		if (Item->MaxCharges > 0 && Item->ItemType != EBuzItemType::Deployable)
		{
			Lines.Add(FText::Format(BuzText::Get(TEXT("Inv_Charges")), FText::AsNumber(Charges)));
		}
		if (Item->ItemType == EBuzItemType::Deployable)
		{
			Lines.Add(FText::Format(BuzText::Get(TEXT("Inv_Fuel")), FText::AsNumber(FMath::RoundToInt(Charges / 60.f))));
		}
	}
	DetailTitleText->SetText(Title);
	DetailBodyText->SetText(FText::Join(FText::FromString(TEXT("\n")), Lines));
	ActionButtonText->SetText(ActionText);
	ActionButton->SetVisibility(ActionText.IsEmpty() ? ESlateVisibility::Collapsed : ESlateVisibility::Visible);
}

void UBuzInventoryScreenWidget::SelectSlot(int32 Index, bool bClothing)
{
	SelectedIndex = Index;
	bSelectedClothing = bClothing;
	Refresh();
}

void UBuzInventoryScreenWidget::ActivateSelection()
{
	ABuzuliyetCharacter* Character = GetCharacter();
	if (!Character || SelectedIndex == INDEX_NONE)
	{
		return;
	}

	if (bSelectedClothing)
	{
		Character->GetClothing()->Unequip(static_cast<EBuzClothingSlot>(SelectedIndex));
	}
	else
	{
		Character->GetInventory()->UseItem(SelectedIndex);
	}
	Refresh();
}

void UBuzInventoryScreenWidget::HandleSlotClicked(int32 Index, bool bClothing)
{
	SelectSlot(Index, bClothing);
}

void UBuzInventoryScreenWidget::HandleActionClicked()
{
	ActivateSelection();
}

void UBuzInventoryScreenWidget::HandleDataChanged()
{
	Refresh();
}
