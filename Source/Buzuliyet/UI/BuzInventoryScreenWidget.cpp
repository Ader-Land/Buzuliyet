#include "UI/BuzInventoryScreenWidget.h"

#include "Audio/BuzAudioLibrary.h"
#include "Blueprint/WidgetTree.h"
#include "Components/BackgroundBlur.h"
#include "Components/Border.h"
#include "Components/Button.h"
#include "Components/Image.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/ProgressBar.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Components/UniformGridPanel.h"
#include "Components/UniformGridSlot.h"
#include "Core/BuzuliyetCharacter.h"
#include "Core/BuzuliyetPlayerController.h"
#include "Engine/Texture2D.h"
#include "Survival/BuzClothingComponent.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"
#include "Survival/BuzVitalsComponent.h"
#include "UI/BuzSlotButton.h"
#include "UI/BuzText.h"
#include "UI/BuzUIStyle.h"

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
	constexpr float TileSize = 96.f;
	constexpr float ClothingTileSize = 118.f;

	using BuzUI::WithAlpha;
}

ABuzuliyetCharacter* UBuzInventoryScreenWidget::GetCharacter() const
{
	return Cast<ABuzuliyetCharacter>(GetOwningPlayerPawn());
}

void UBuzInventoryScreenWidget::NativeConstruct()
{
	Super::NativeConstruct();
	SetIsFocusable(true);
	ApplyStyle();
	ActionButton->OnClicked.AddUniqueDynamic(this, &UBuzInventoryScreenWidget::HandleActionClicked);
	BuildTiles();

	if (ABuzuliyetCharacter* Character = GetCharacter())
	{
		Character->GetInventory()->OnInventoryChanged.AddUniqueDynamic(this, &UBuzInventoryScreenWidget::HandleDataChanged);
		Character->GetClothing()->OnClothingChanged.AddUniqueDynamic(this, &UBuzInventoryScreenWidget::HandleDataChanged);
		// open on the first item so the detail panel is never empty
		const TArray<FBuzInventorySlot>& Slots = Character->GetInventory()->GetSlots();
		for (int32 Index = 0; Index < Slots.Num(); ++Index)
		{
			if (!Slots[Index].IsEmpty())
			{
				SelectedIndex = Index;
				break;
			}
		}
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

void UBuzInventoryScreenWidget::ApplyStyle()
{
	Style = UBuzUIStyle::Get();

	Blur->SetBlurStrength(9.f);
	Shade->SetColorAndOpacity(FLinearColor(0.02f, 0.03f, 0.045f, 0.45f));
	for (UBorder* Panel : { ClothingPanel.Get(), InventoryPanel.Get(), DetailPanel.Get() })
	{
		Panel->SetBrush(UBuzUIStyle::RoundedBrush(Style->Panel, WithAlpha(Style->Text, 0.12f), 1.f, 8.f));
		Panel->SetPadding(FMargin(26.f, 22.f));
	}

	FSlateFontInfo Header = Style->DisplayFontInfo(17);
	Header.LetterSpacing = 180;
	for (UTextBlock* T : { ClothingTitleText.Get(), TitleText.Get(), DetailHeaderText.Get() })
	{
		T->SetFont(Header);
		T->SetColorAndOpacity(Style->Secondary);
	}
	for (UTextBlock* T : { ProtectionText.Get(), CapacityText.Get(), FooterText.Get() })
	{
		T->SetFont(Style->BodyFontInfo(14));
		T->SetColorAndOpacity(Style->Muted);
	}
	ClothingTitleText->SetText(BuzText::Get(TEXT("Inv_Clothing")));
	TitleText->SetText(BuzText::Get(TEXT("Inv_Title")));
	DetailHeaderText->SetText(BuzText::Get(TEXT("Inv_Selected")));

	if (UTexture2D* Person = LoadObject<UTexture2D>(nullptr, TEXT("/Game/Buzuliyet/UI/Icons/T_Icon_Person.T_Icon_Person"), nullptr, LOAD_NoWarn))
	{
		Silhouette->SetBrushFromTexture(Person, false);
	}
	Silhouette->SetColorAndOpacity(WithAlpha(Style->Text, 0.06f));

	DetailIcon->SetColorAndOpacity(Style->Text);
	DetailTitleText->SetFont(Style->DisplayFontInfo(30));
	DetailTitleText->SetColorAndOpacity(Style->Text);
	DetailDescText->SetFont(Style->BodyFontInfo(17, TEXT("Italic")));
	DetailDescText->SetColorAndOpacity(WithAlpha(Style->Text, 0.8f));
	DetailDescText->SetAutoWrapText(false);
	DetailDescText->SetWrapTextAt(330.f);
	DetailBodyText->SetFont(Style->BodyFontInfo(17, TEXT("Medium")));
	DetailBodyText->SetColorAndOpacity(Style->Secondary);
	DetailBodyText->SetLineHeightPercentage(1.35f);

	// one ember-outlined action button with the real key on it
	FButtonStyle Button;
	Button.Normal = UBuzUIStyle::RoundedBrush(WithAlpha(Style->Warm, 0.08f), Style->Warm, 1.f, 5.f);
	Button.Hovered = UBuzUIStyle::RoundedBrush(WithAlpha(Style->Warm, 0.18f), Style->Warm, 1.5f, 5.f);
	Button.Pressed = UBuzUIStyle::RoundedBrush(WithAlpha(Style->Warm, 0.28f), Style->Warm, 1.5f, 5.f);
	Button.NormalPadding = FMargin(14.f, 8.f);
	Button.PressedPadding = FMargin(14.f, 9.f, 14.f, 7.f);
	ActionButton->SetStyle(Button);
	ActionKeyFrame->SetBrush(UBuzUIStyle::RoundedBrush(WithAlpha(Style->Panel, 0.8f), WithAlpha(Style->Warm, 0.8f), 1.f, 4.f));
	ActionKeyFrame->SetPadding(FMargin(7.f, 1.f, 7.f, 2.f));
	ActionKey->SetFont(Style->DisplayFontInfo(Style->KeyFontSize));
	ActionKey->SetColorAndOpacity(Style->Warm);
	FSlateFontInfo ActionFont = Style->DisplayFontInfo(16);
	ActionFont.LetterSpacing = 140;
	ActionButtonText->SetFont(ActionFont);
	ActionButtonText->SetColorAndOpacity(Style->Warm);
}

UBuzInventoryScreenWidget::FTile UBuzInventoryScreenWidget::MakeTile(int32 Index, bool bClothing)
{
	FTile Tile;
	Tile.Button = WidgetTree->ConstructWidget<UBuzSlotButton>(UBuzSlotButton::StaticClass());
	Tile.Button->Setup(Index, bClothing);
	Tile.Button->OnSlotClicked.AddUniqueDynamic(this, &UBuzInventoryScreenWidget::HandleSlotClicked);
	Built.Add(Tile.Button);

	UOverlay* Stack = WidgetTree->ConstructWidget<UOverlay>(UOverlay::StaticClass());
	Tile.Button->AddChild(Stack);
	Built.Add(Stack);

	const float Size = bClothing ? ClothingTileSize : TileSize;
	USizeBox* Frame = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	Frame->SetWidthOverride(Size - 18.f);
	Frame->SetHeightOverride(Size - 18.f);
	UOverlaySlot* FrameSlot = Stack->AddChildToOverlay(Frame);
	FrameSlot->SetHorizontalAlignment(HAlign_Center);
	FrameSlot->SetVerticalAlignment(VAlign_Center);
	Built.Add(Frame);

	USizeBox* IconBox = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	IconBox->SetWidthOverride(bClothing ? 52.f : 50.f);
	IconBox->SetHeightOverride(bClothing ? 52.f : 50.f);
	UOverlaySlot* IconSlot = Stack->AddChildToOverlay(IconBox);
	IconSlot->SetHorizontalAlignment(HAlign_Center);
	IconSlot->SetVerticalAlignment(VAlign_Center);
	Tile.Icon = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass());
	Tile.Icon->SetColorAndOpacity(Style->Text);
	IconBox->AddChild(Tile.Icon);
	Built.Add(IconBox);
	Built.Add(Tile.Icon);

	Tile.Count = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
	Tile.Count->SetFont(Style->DisplayFontInfo(16));
	Tile.Count->SetColorAndOpacity(Style->Text);
	UOverlaySlot* CountSlot = Stack->AddChildToOverlay(Tile.Count);
	CountSlot->SetHorizontalAlignment(HAlign_Right);
	CountSlot->SetVerticalAlignment(VAlign_Bottom);
	CountSlot->SetPadding(FMargin(0.f, 0.f, 2.f, 0.f));
	Built.Add(Tile.Count);

	Tile.Charge = WidgetTree->ConstructWidget<UProgressBar>(UProgressBar::StaticClass());
	FProgressBarStyle Bar;
	Bar.BackgroundImage = UBuzUIStyle::RoundedBrush(WithAlpha(Style->Text, 0.12f), FLinearColor::Transparent, 0.f, 2.f);
	Bar.FillImage = UBuzUIStyle::RoundedBrush(Style->Warm, FLinearColor::Transparent, 0.f, 2.f);
	Tile.Charge->SetWidgetStyle(Bar);
	Tile.Charge->SetFillColorAndOpacity(FLinearColor::White);
	UOverlaySlot* ChargeSlot = Stack->AddChildToOverlay(Tile.Charge);
	ChargeSlot->SetHorizontalAlignment(HAlign_Fill);
	ChargeSlot->SetVerticalAlignment(VAlign_Bottom);
	ChargeSlot->SetPadding(FMargin(10.f, 0.f, 10.f, 3.f));
	Tile.Charge->SetRenderScale(FVector2D(1.f, 0.25f));
	Built.Add(Tile.Charge);

	if (bClothing)
	{
		Tile.Label = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		FSlateFontInfo LabelFont = Style->DisplayFontInfo(12);
		LabelFont.LetterSpacing = 120;
		Tile.Label->SetFont(LabelFont);
		Tile.Label->SetColorAndOpacity(Style->Muted);
		Tile.Label->SetText(BuzText::Get(ClothingSlotKey(static_cast<EBuzClothingSlot>(Index))));
		UOverlaySlot* LabelSlot = Stack->AddChildToOverlay(Tile.Label);
		LabelSlot->SetHorizontalAlignment(HAlign_Left);
		LabelSlot->SetVerticalAlignment(VAlign_Top);
		Built.Add(Tile.Label);

		Tile.Note = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		Tile.Note->SetFont(Style->BodyFontInfo(14, TEXT("Medium")));
		Tile.Note->SetColorAndOpacity(Style->Secondary);
		UOverlaySlot* NoteSlot = Stack->AddChildToOverlay(Tile.Note);
		NoteSlot->SetHorizontalAlignment(HAlign_Left);
		NoteSlot->SetVerticalAlignment(VAlign_Bottom);
		Built.Add(Tile.Note);
	}
	return Tile;
}

void UBuzInventoryScreenWidget::BuildTiles()
{
	const ABuzuliyetCharacter* Character = GetCharacter();
	if (!Character)
	{
		return;
	}
	InventoryGrid->ClearChildren();
	ClothingGrid->ClearChildren();
	InventoryTiles.Reset();
	ClothingTiles.Reset();
	Built.Reset();
	InventoryGrid->SetMinDesiredSlotWidth(TileSize);
	InventoryGrid->SetMinDesiredSlotHeight(TileSize);
	InventoryGrid->SetSlotPadding(FMargin(5.f));
	ClothingGrid->SetMinDesiredSlotWidth(ClothingTileSize);
	ClothingGrid->SetMinDesiredSlotHeight(ClothingTileSize);
	ClothingGrid->SetSlotPadding(FMargin(7.f));

	const int32 SlotCount = Character->GetInventory()->GetSlotCount();
	for (int32 Index = 0; Index < SlotCount; ++Index)
	{
		FTile Tile = MakeTile(Index, false);
		InventoryGrid->AddChildToUniformGrid(Tile.Button, Index / GridColumns, Index % GridColumns);
		InventoryTiles.Add(Tile);
	}
	for (int32 Index = 0; Index < static_cast<int32>(EBuzClothingSlot::Count); ++Index)
	{
		FTile Tile = MakeTile(Index, true);
		ClothingGrid->AddChildToUniformGrid(Tile.Button, Index / 2, Index % 2);
		ClothingTiles.Add(Tile);
	}
}

void UBuzInventoryScreenWidget::StyleTile(const FTile& Tile, bool bSelected)
{
	FButtonStyle S;
	const FLinearColor Fill = WithAlpha(Style->Text, 0.04f);
	if (bSelected)
	{
		S.Normal = UBuzUIStyle::RoundedBrush(WithAlpha(Style->Warm, 0.12f), Style->Warm, 1.5f, 6.f);
		S.Hovered = S.Normal;
		S.Pressed = UBuzUIStyle::RoundedBrush(WithAlpha(Style->Warm, 0.2f), Style->Warm, 1.5f, 6.f);
	}
	else
	{
		S.Normal = UBuzUIStyle::RoundedBrush(Fill, WithAlpha(Style->Text, 0.1f), 1.f, 6.f);
		S.Hovered = UBuzUIStyle::RoundedBrush(WithAlpha(Style->Text, 0.08f), WithAlpha(Style->Text, 0.3f), 1.f, 6.f);
		S.Pressed = UBuzUIStyle::RoundedBrush(WithAlpha(Style->Text, 0.12f), WithAlpha(Style->Text, 0.4f), 1.f, 6.f);
	}
	S.NormalPadding = FMargin(8.f);
	S.PressedPadding = FMargin(8.f);
	Tile.Button->SetStyle(S);
}

void UBuzInventoryScreenWidget::Refresh()
{
	const ABuzuliyetCharacter* Character = GetCharacter();
	if (!Character || !Style)
	{
		return;
	}

	const TArray<FBuzInventorySlot>& Slots = Character->GetInventory()->GetSlots();
	int32 Used = 0;
	for (int32 Index = 0; Index < InventoryTiles.Num(); ++Index)
	{
		const FTile& Tile = InventoryTiles[Index];
		const FBuzInventorySlot& InvSlot = Slots.IsValidIndex(Index) ? Slots[Index] : FBuzInventorySlot();
		const bool bFull = !InvSlot.IsEmpty();
		Used += bFull ? 1 : 0;
		Tile.Icon->SetVisibility(bFull && InvSlot.Item->Icon ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
		if (bFull && InvSlot.Item->Icon)
		{
			Tile.Icon->SetBrushFromTexture(InvSlot.Item->Icon, false);
		}
		Tile.Count->SetText(bFull && InvSlot.Count > 1 ? FText::AsNumber(InvSlot.Count) : FText::GetEmpty());
		const bool bCharges = bFull && InvSlot.Item->MaxCharges > 0;
		Tile.Charge->SetVisibility(bCharges ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
		if (bCharges)
		{
			Tile.Charge->SetPercent(FMath::Clamp(static_cast<float>(InvSlot.Charges) / InvSlot.Item->MaxCharges, 0.f, 1.f));
		}
		Tile.Button->SetToolTipText(bFull ? InvSlot.Item->GetDisplayName() : FText::GetEmpty());
		StyleTile(Tile, !bSelectedClothing && Index == SelectedIndex);
	}
	CapacityText->SetText(FText::Format(BuzText::Get(TEXT("Inv_Capacity")), FText::AsNumber(Used), FText::AsNumber(InventoryTiles.Num())));

	for (int32 Index = 0; Index < ClothingTiles.Num(); ++Index)
	{
		const FTile& Tile = ClothingTiles[Index];
		const UBuzItemDefinition* Worn = Character->GetClothing()->GetWorn(static_cast<EBuzClothingSlot>(Index));
		Tile.Icon->SetVisibility(Worn && Worn->Icon ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
		if (Worn && Worn->Icon)
		{
			Tile.Icon->SetBrushFromTexture(Worn->Icon, false);
		}
		Tile.Note->SetText(Worn ? FText::Format(BuzText::Get(TEXT("Inv_Percent")), FText::AsNumber(FMath::RoundToInt(Worn->ClothingProtection * 100.f))) : FText::GetEmpty());
		Tile.Count->SetText(FText::GetEmpty());
		Tile.Charge->SetVisibility(ESlateVisibility::Collapsed);
		StyleTile(Tile, bSelectedClothing && Index == SelectedIndex);
	}
	const float Protection = Character->GetVitals() ? Character->GetVitals()->GetClothingProtection() : 0.f;
	ProtectionText->SetText(FText::Format(BuzText::Get(TEXT("Inv_TotalProtection")), FText::AsNumber(FMath::RoundToInt(Protection * 100.f))));

	// selection details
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

	TArray<FText> Lines;
	if (Item)
	{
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
	DetailIcon->SetVisibility(Item && Item->Icon ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Hidden);
	if (Item && Item->Icon)
	{
		DetailIcon->SetBrushFromTexture(Item->Icon, false);
	}
	// an empty selection reads as a quiet line, not as a headline
	DetailTitleText->SetText(Item ? Item->GetDisplayName() : FText::GetEmpty());
	DetailDescText->SetText(!Item ? BuzText::Get(TEXT("Inv_Empty"))
		: (!Item->DescriptionKey.IsNone() ? BuzText::Get(*Item->DescriptionKey.ToString()) : FText::GetEmpty()));
	DetailBodyText->SetText(FText::Join(FText::FromString(TEXT("\n")), Lines));
	ActionButtonText->SetText(ActionText);
	ActionButton->SetVisibility(ActionText.IsEmpty() ? ESlateVisibility::Collapsed : ESlateVisibility::Visible);
	ActionKey->SetText(UBuzUIStyle::KeyLabel(GetOwningPlayer(), Character->GetInteractAction()));
	FooterText->SetText(BuzText::Get(TEXT("Inv_Footer")));
}

void UBuzInventoryScreenWidget::SelectSlot(int32 Index, bool bClothing)
{
	if (Index != SelectedIndex || bClothing != bSelectedClothing)
	{
		UBuzAudioLibrary::PlayCue2D(this, TEXT("ui_select"));
	}
	SelectedIndex = Index;
	bSelectedClothing = bClothing;
	Refresh();
}

void UBuzInventoryScreenWidget::MoveSelection(int32 DX, int32 DY)
{
	if (SelectedIndex == INDEX_NONE)
	{
		SelectSlot(0, false);
		return;
	}
	if (bSelectedClothing)
	{
		const int32 Col = SelectedIndex % 2 + DX;
		const int32 Row = SelectedIndex / 2 + DY;
		if (Col > 1)
		{
			SelectSlot(FMath::Clamp(Row, 0, 1) * GridColumns, false);   // step right into the inventory grid
			return;
		}
		SelectSlot(FMath::Clamp(Row, 0, 1) * 2 + FMath::Clamp(Col, 0, 1), true);
		return;
	}
	const int32 Col = SelectedIndex % GridColumns + DX;
	const int32 Row = SelectedIndex / GridColumns + DY;
	if (Col < 0)
	{
		SelectSlot(FMath::Clamp(Row, 0, 1) * 2 + 1, true);              // step left into the clothing grid
		return;
	}
	const int32 Rows = FMath::DivideAndRoundUp(InventoryTiles.Num(), GridColumns);
	const int32 Next = FMath::Clamp(Row, 0, Rows - 1) * GridColumns + FMath::Clamp(Col, 0, GridColumns - 1);
	SelectSlot(FMath::Clamp(Next, 0, InventoryTiles.Num() - 1), false);
}

FReply UBuzInventoryScreenWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	const FKey Key = InKeyEvent.GetKey();
	if (Key == EKeys::Left || Key == EKeys::A || Key == EKeys::Gamepad_DPad_Left) { MoveSelection(-1, 0); return FReply::Handled(); }
	if (Key == EKeys::Right || Key == EKeys::D || Key == EKeys::Gamepad_DPad_Right) { MoveSelection(1, 0); return FReply::Handled(); }
	if (Key == EKeys::Up || Key == EKeys::W || Key == EKeys::Gamepad_DPad_Up) { MoveSelection(0, -1); return FReply::Handled(); }
	if (Key == EKeys::Down || Key == EKeys::S || Key == EKeys::Gamepad_DPad_Down) { MoveSelection(0, 1); return FReply::Handled(); }
	if (Key == EKeys::Enter || Key == EKeys::E || Key == EKeys::Gamepad_FaceButton_Bottom) { ActivateSelection(); return FReply::Handled(); }
	if (Key == EKeys::G || Key == EKeys::Gamepad_FaceButton_Left) { DropSelection(); return FReply::Handled(); }
	if (Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Right)
	{
		if (ABuzuliyetPlayerController* PC = Cast<ABuzuliyetPlayerController>(GetOwningPlayer()))
		{
			PC->ToggleInventory();
		}
		return FReply::Handled();
	}
	return Super::NativeOnKeyDown(InGeometry, InKeyEvent);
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
		UBuzAudioLibrary::PlayCue2D(this, TEXT("ui_click"));
	}
	else
	{
		const bool bUsed = Character->GetInventory()->UseItem(SelectedIndex);
		UBuzAudioLibrary::PlayCue2D(this, bUsed ? TEXT("ui_click") : TEXT("ui_error"));
	}
	Refresh();
}

void UBuzInventoryScreenWidget::DropSelection()
{
	ABuzuliyetCharacter* Character = GetCharacter();
	if (!Character || SelectedIndex == INDEX_NONE || bSelectedClothing)
	{
		return;
	}
	Character->GetInventory()->DropSlot(SelectedIndex);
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
