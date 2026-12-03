#include "UI/BuzMenuWidget.h"

#include "Audio/BuzAudioLibrary.h"
#include "Blueprint/WidgetTree.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/Image.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Core/BuzGameInstance.h"
#include "Core/BuzuliyetPlayerController.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Save/BuzSaveSubsystem.h"
#include "UI/BuzSettingsWidget.h"
#include "UI/BuzCreditsWidget.h"
#include "UI/BuzSlotButton.h"
#include "UI/BuzText.h"
#include "UI/BuzUIStyle.h"

using BuzUI::WithAlpha;

void UBuzMenuWidget::NativeConstruct()
{
	Super::NativeConstruct();
	SetIsFocusable(true);
	Style = UBuzUIStyle::Get();

	if (TitleText)
	{
		FSlateFontInfo Logo = Style->DisplayFontInfo(TitleSize());
		Logo.LetterSpacing = 260;
		TitleText->SetFont(Logo);
		TitleText->SetColorAndOpacity(Style->Text);
		TitleText->SetShadowOffset(FVector2D(0.f, 2.f));
		TitleText->SetShadowColorAndOpacity(FLinearColor(0.f, 0.f, 0.f, 0.5f));
	}
	if (TaglineText)
	{
		FSlateFontInfo Tag = Style->DisplayFontInfo(17);
		Tag.LetterSpacing = 420;
		TaglineText->SetFont(Tag);
		TaglineText->SetColorAndOpacity(Style->Secondary);
	}
	if (HintText)
	{
		HintText->SetFont(Style->BodyFontInfo(15));
		HintText->SetColorAndOpacity(Style->Muted);
		HintText->SetText(BuzText::Get(TEXT("Menu_Hint")));
	}

	Entries.Reset();
	BuildEntries(Entries);
	MenuList->ClearChildren();
	Built.Reset();
	FButtonStyle Flat;
	Flat.Normal = UBuzUIStyle::RoundedBrush(FLinearColor::Transparent, FLinearColor::Transparent, 0.f, 0.f);
	Flat.Hovered = Flat.Normal;
	Flat.Pressed = Flat.Normal;
	Flat.NormalPadding = FMargin(0.f);
	Flat.PressedPadding = FMargin(0.f);
	FSlateFontInfo ItemFont = Style->DisplayFontInfo(30);
	ItemFont.LetterSpacing = 170;

	for (int32 Index = 0; Index < Entries.Num(); ++Index)
	{
		FEntry& E = Entries[Index];
		E.Button = WidgetTree->ConstructWidget<UBuzSlotButton>(UBuzSlotButton::StaticClass());
		E.Button->SetStyle(Flat);
		E.Button->Setup(Index, false);
		E.Button->OnSlotClicked.AddUniqueDynamic(this, &UBuzMenuWidget::HandleEntryClicked);
		E.Button->OnSlotHovered.AddUniqueDynamic(this, &UBuzMenuWidget::HandleEntryHovered);
		UHorizontalBox* Row = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
		E.Button->AddChild(Row);
		USizeBox* BarBox = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
		BarBox->SetWidthOverride(3.f);
		BarBox->SetHeightOverride(34.f);
		UHorizontalBoxSlot* BarSlot = Row->AddChildToHorizontalBox(BarBox);
		BarSlot->SetVerticalAlignment(VAlign_Center);
		E.Bar = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass());
		BarBox->AddChild(E.Bar);
		E.Label = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		E.Label->SetFont(ItemFont);
		E.Label->SetText(BuzText::Get(*E.TextKey.ToString()));
		UHorizontalBoxSlot* LabelSlot = Row->AddChildToHorizontalBox(E.Label);
		LabelSlot->SetPadding(FMargin(18.f, 0.f, 0.f, 0.f));
		LabelSlot->SetVerticalAlignment(VAlign_Center);
		UVerticalBoxSlot* EntrySlot = MenuList->AddChildToVerticalBox(E.Button);
		EntrySlot->SetPadding(FMargin(0.f, 5.f));
		EntrySlot->SetHorizontalAlignment(HAlign_Left);
		Built.Add(E.Button);
		Built.Add(Row);
		Built.Add(BarBox);
		Built.Add(E.Bar);
		Built.Add(E.Label);
	}

	Selected = 0;
	while (Entries.IsValidIndex(Selected) && !Entries[Selected].bEnabled)
	{
		++Selected;
	}
	Select(Selected);
}

void UBuzMenuWidget::FocusMenu()
{
	SetVisibility(ESlateVisibility::Visible);
	SetKeyboardFocus();
}

void UBuzMenuWidget::Select(int32 Index)
{
	if (!Entries.IsValidIndex(Index) || !Entries[Index].bEnabled)
	{
		return;
	}
	if (Index != Selected)
	{
		UBuzAudioLibrary::PlayCue2D(this, TEXT("ui_select"));
	}
	Selected = Index;
	for (int32 I = 0; I < Entries.Num(); ++I)
	{
		const FEntry& E = Entries[I];
		const bool bOn = I == Selected;
		E.Bar->SetColorAndOpacity(bOn ? Style->Warm : FLinearColor::Transparent);
		E.Label->SetColorAndOpacity(!E.bEnabled ? WithAlpha(Style->Text, 0.28f) : (bOn ? Style->Text : WithAlpha(Style->Text, 0.62f)));
	}
}

void UBuzMenuWidget::HandleEntryHovered(int32 Index, bool bUnused)
{
	Select(Index);
}

void UBuzMenuWidget::HandleEntryClicked(int32 Index, bool bUnused)
{
	if (Entries.IsValidIndex(Index) && Entries[Index].bEnabled)
	{
		Select(Index);
		Activate(Entries[Index].Action);
	}
}

FReply UBuzMenuWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	const FKey Key = InKeyEvent.GetKey();
	auto Step = [this](int32 Dir)
	{
		for (int32 I = 1; I <= Entries.Num(); ++I)
		{
			const int32 Next = (Selected + Dir * I + Entries.Num()) % Entries.Num();
			if (Entries[Next].bEnabled)
			{
				Select(Next);
				return;
			}
		}
	};
	if (Key == EKeys::Up || Key == EKeys::W || Key == EKeys::Gamepad_DPad_Up) { Step(-1); return FReply::Handled(); }
	if (Key == EKeys::Down || Key == EKeys::S || Key == EKeys::Gamepad_DPad_Down) { Step(1); return FReply::Handled(); }
	if (Key == EKeys::Enter || Key == EKeys::SpaceBar || Key == EKeys::E || Key == EKeys::Gamepad_FaceButton_Bottom)
	{
		if (Entries.IsValidIndex(Selected))
		{
			Activate(Entries[Selected].Action);
		}
		return FReply::Handled();
	}
	if (Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Right || Key == EKeys::Gamepad_Special_Right)
	{
		OnBack();
		return FReply::Handled();
	}
	return Super::NativeOnKeyDown(InGeometry, InKeyEvent);
}

void UBuzMenuWidget::OpenSettings()
{
	UClass* SettingsClass = Style ? Style->SettingsClass.LoadSynchronous() : nullptr;
	if (!SettingsClass)
	{
		return;
	}
	Settings = CreateWidget<UBuzSettingsWidget>(GetOwningPlayer(), SettingsClass);
	if (Settings)
	{
		Settings->OnClosed.AddUniqueDynamic(this, &UBuzMenuWidget::HandleSettingsClosed);
		Settings->AddToViewport(GetOwningPlayer() ? 60 : 60);
		SetVisibility(ESlateVisibility::Collapsed);
		Settings->SetKeyboardFocus();
	}
}

void UBuzMenuWidget::HandleSettingsClosed()
{
	Settings = nullptr;
	FocusMenu();
}

void UBuzMenuWidget::OpenCredits()
{
	UClass* CreditsClass = Style ? Style->CreditsClass.LoadSynchronous() : nullptr;
	UBuzCreditsWidget* Credits = CreditsClass ? CreateWidget<UBuzCreditsWidget>(GetOwningPlayer(), CreditsClass) : nullptr;
	if (!Credits)
	{
		return;
	}
	Credits->bSkippable = true;
	Credits->OnFinished.AddUniqueDynamic(this, &UBuzMenuWidget::HandleCreditsFinished);
	Credits->AddToViewport(60);
	SetVisibility(ESlateVisibility::Collapsed);
	Credits->SetKeyboardFocus();
}

void UBuzMenuWidget::HandleCreditsFinished()
{
	FocusMenu();
}

void UBuzMenuWidget::Activate(EBuzMenuAction Action)
{
	UBuzAudioLibrary::PlayCue2D(this, TEXT("ui_click"));
	UBuzGameInstance* GI = Cast<UBuzGameInstance>(GetGameInstance());
	ABuzuliyetPlayerController* PC = Cast<ABuzuliyetPlayerController>(GetOwningPlayer());
	switch (Action)
	{
	case EBuzMenuAction::Continue:
		if (GI) { GI->ContinueGame(); }
		break;
	case EBuzMenuAction::NewGame:
		if (GI) { GI->StartNewGame(); }
		break;
	case EBuzMenuAction::Settings:
		OpenSettings();
		break;
	case EBuzMenuAction::Credits:
		OpenCredits();
		break;
	case EBuzMenuAction::Quit:
		UKismetSystemLibrary::QuitGame(this, GetOwningPlayer(), EQuitPreference::Quit, false);
		break;
	case EBuzMenuAction::Resume:
		if (PC) { PC->SetPauseMenuOpen(false); }
		break;
	case EBuzMenuAction::LoadLast:
		if (PC) { PC->SetPauseMenuOpen(false); }
		if (UBuzSaveSubsystem* Save = GetGameInstance()->GetSubsystem<UBuzSaveSubsystem>())
		{
			Save->LoadGame();
		}
		break;
	case EBuzMenuAction::MainMenu:
		if (PC) { PC->SetPauseMenuOpen(false); }
		if (GI) { GI->ReturnToMainMenu(); }
		break;
	}
}

void UBuzMainMenuWidget::BuildEntries(TArray<FEntry>& Out) const
{
	const UBuzSaveSubsystem* Save = GetGameInstance() ? GetGameInstance()->GetSubsystem<UBuzSaveSubsystem>() : nullptr;
	const bool bHasSave = Save && Save->HasSave();
	Out.Add({ TEXT("Menu_Continue"), EBuzMenuAction::Continue, bHasSave });
	Out.Add({ TEXT("Menu_NewGame"), EBuzMenuAction::NewGame, true });
	Out.Add({ TEXT("Menu_Settings"), EBuzMenuAction::Settings, true });
	Out.Add({ TEXT("Menu_Credits"), EBuzMenuAction::Credits, true });
	Out.Add({ TEXT("Menu_Quit"), EBuzMenuAction::Quit, true });
	if (TitleText)
	{
		TitleText->SetText(BuzText::Get(TEXT("Menu_Title")));
	}
	if (TaglineText)
	{
		TaglineText->SetText(BuzText::Get(TEXT("Menu_Tagline")));
	}
}

void UBuzPauseMenuWidget::BuildEntries(TArray<FEntry>& Out) const
{
	const UBuzSaveSubsystem* Save = GetGameInstance() ? GetGameInstance()->GetSubsystem<UBuzSaveSubsystem>() : nullptr;
	Out.Add({ TEXT("Menu_Resume"), EBuzMenuAction::Resume, true });
	Out.Add({ TEXT("Menu_Settings"), EBuzMenuAction::Settings, true });
	Out.Add({ TEXT("Menu_LoadLast"), EBuzMenuAction::LoadLast, Save && Save->HasSave() });
	Out.Add({ TEXT("Menu_MainMenu"), EBuzMenuAction::MainMenu, true });
	Out.Add({ TEXT("Menu_Quit"), EBuzMenuAction::Quit, true });
	if (TitleText)
	{
		TitleText->SetText(BuzText::Get(TEXT("Menu_Paused")));
	}
}

void UBuzPauseMenuWidget::OnBack()
{
	if (ABuzuliyetPlayerController* PC = Cast<ABuzuliyetPlayerController>(GetOwningPlayer()))
	{
		PC->SetPauseMenuOpen(false);
	}
}
