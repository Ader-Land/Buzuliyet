#include "UI/BuzSettingsWidget.h"

#include "Audio/BuzAudioLibrary.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/ButtonSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Core/BuzGameUserSettings.h"
#include "UI/BuzSlotButton.h"
#include "UI/BuzText.h"
#include "UI/BuzUIStyle.h"

namespace
{
	using BuzUI::WithAlpha;

	const TCHAR* QualityKeys[] = { TEXT("Set_Low"), TEXT("Set_Medium"), TEXT("Set_High"), TEXT("Set_Epic") };
	const TCHAR* WindowKeys[] = { TEXT("Set_Fullscreen"), TEXT("Set_Borderless"), TEXT("Set_Windowed") };
	const TCHAR* SizeKeys[] = { TEXT("Set_Small"), TEXT("Set_Normal"), TEXT("Set_Large") };
	const float SubtitleScales[] = { 0.85f, 1.f, 1.25f };
}

void UBuzSettingsWidget::NativeConstruct()
{
	Super::NativeConstruct();
	SetIsFocusable(true);
	Style = UBuzUIStyle::Get();

	Panel->SetBrush(UBuzUIStyle::RoundedBrush(WithAlpha(Style->Panel, 1.25f), WithAlpha(Style->Text, 0.12f), 1.f, 8.f));
	Panel->SetPadding(FMargin(40.f, 30.f));
	FSlateFontInfo Header = Style->DisplayFontInfo(26);
	Header.LetterSpacing = 220;
	TitleText->SetFont(Header);
	TitleText->SetColorAndOpacity(Style->Text);
	TitleText->SetText(BuzText::Get(TEXT("Set_Title")));
	if (HintText)
	{
		HintText->SetFont(Style->BodyFontInfo(15));
		HintText->SetColorAndOpacity(Style->Muted);
		HintText->SetText(BuzText::Get(TEXT("Set_Hint")));
	}

	Rows = {
		{ EBuzSetting::Quality, TEXT("Set_Quality"), 0, 3 },
		{ EBuzSetting::WindowMode, TEXT("Set_WindowMode"), 0, 2 },
		{ EBuzSetting::VSync, TEXT("Set_VSync"), 0, 1 },
		{ EBuzSetting::Volume, TEXT("Set_Volume"), 0, 10 },
		{ EBuzSetting::MusicVolume, TEXT("Set_MusicVolume"), 0, 10 },
		{ EBuzSetting::EffectsVolume, TEXT("Set_EffectsVolume"), 0, 10 },
		{ EBuzSetting::VoiceVolume, TEXT("Set_VoiceVolume"), 0, 10 },
		{ EBuzSetting::Sensitivity, TEXT("Set_Sensitivity"), 2, 30 },
		{ EBuzSetting::InvertY, TEXT("Set_InvertY"), 0, 1 },
		{ EBuzSetting::Subtitles, TEXT("Set_Subtitles"), 0, 2 },
	};

	FButtonStyle Flat;
	Flat.Normal = UBuzUIStyle::RoundedBrush(FLinearColor::Transparent, FLinearColor::Transparent, 0.f, 4.f);
	Flat.Hovered = UBuzUIStyle::RoundedBrush(WithAlpha(Style->Text, 0.05f), FLinearColor::Transparent, 0.f, 4.f);
	Flat.Pressed = Flat.Hovered;
	Flat.NormalPadding = FMargin(14.f, 8.f);
	Flat.PressedPadding = Flat.NormalPadding;
	FButtonStyle Arrow = Flat;
	Arrow.NormalPadding = FMargin(10.f, 2.f);
	Arrow.PressedPadding = Arrow.NormalPadding;

	RowList->ClearChildren();
	Built.Reset();
	for (int32 Index = 0; Index < Rows.Num(); ++Index)
	{
		FRow& R = Rows[Index];
		R.RowButton = WidgetTree->ConstructWidget<UBuzSlotButton>(UBuzSlotButton::StaticClass());
		R.RowButton->SetStyle(Flat);
		R.RowButton->Setup(Index, false);
		R.RowButton->OnSlotHovered.AddUniqueDynamic(this, &UBuzSettingsWidget::HandleRowHovered);
		UHorizontalBox* Line = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
		// buttons centre their content by default, which made every row's columns drift with its label length
		if (UButtonSlot* LineSlot = Cast<UButtonSlot>(R.RowButton->AddChild(Line)))
		{
			LineSlot->SetHorizontalAlignment(HAlign_Fill);
		}

		R.Label = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		R.Label->SetFont(Style->BodyFontInfo(20, TEXT("Medium")));
		R.Label->SetText(BuzText::Get(*R.LabelKey.ToString()));
		UHorizontalBoxSlot* LabelSlot = Line->AddChildToHorizontalBox(R.Label);
		LabelSlot->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
		LabelSlot->SetVerticalAlignment(VAlign_Center);

		auto MakeArrow = [&](bool bRight) -> UBuzSlotButton*
		{
			UBuzSlotButton* B = WidgetTree->ConstructWidget<UBuzSlotButton>(UBuzSlotButton::StaticClass());
			B->SetStyle(Arrow);
			B->Setup(Index, bRight);
			B->OnSlotClicked.AddUniqueDynamic(this, &UBuzSettingsWidget::HandleArrowClicked);
			UTextBlock* Glyph = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
			Glyph->SetFont(Style->DisplayFontInfo(20));
			Glyph->SetColorAndOpacity(Style->Warm);
			Glyph->SetText(FText::FromString(bRight ? TEXT(">") : TEXT("<")));
			B->AddChild(Glyph);
			Built.Add(B);
			Built.Add(Glyph);
			return B;
		};
		R.Left = MakeArrow(false);
		UHorizontalBoxSlot* LeftSlot = Line->AddChildToHorizontalBox(R.Left);
		LeftSlot->SetVerticalAlignment(VAlign_Center);
		LeftSlot->SetPadding(FMargin(40.f, 0.f, 0.f, 0.f));

		USizeBox* ValueBox = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
		ValueBox->SetWidthOverride(260.f);
		R.Value = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		R.Value->SetFont(Style->DisplayFontInfo(19));
		R.Value->SetJustification(ETextJustify::Center);
		ValueBox->AddChild(R.Value);
		UHorizontalBoxSlot* ValueSlot = Line->AddChildToHorizontalBox(ValueBox);
		ValueSlot->SetVerticalAlignment(VAlign_Center);

		R.Right = MakeArrow(true);
		Line->AddChildToHorizontalBox(R.Right)->SetVerticalAlignment(VAlign_Center);

		UVerticalBoxSlot* RowSlot = RowList->AddChildToVerticalBox(R.RowButton);
		RowSlot->SetPadding(FMargin(0.f, 2.f));
		RowSlot->SetHorizontalAlignment(HAlign_Fill);
		Built.Add(R.RowButton);
		Built.Add(Line);
		Built.Add(R.Label);
		Built.Add(ValueBox);
		Built.Add(R.Value);
	}
	Select(0);
}

int32 UBuzSettingsWidget::GetValue(EBuzSetting Setting) const
{
	const UBuzGameUserSettings* S = UBuzGameUserSettings::Get();
	if (!S)
	{
		return 0;
	}
	switch (Setting)
	{
	case EBuzSetting::Quality: { const int32 L = S->GetOverallScalabilityLevel(); return L < 0 ? 2 : FMath::Clamp(L, 0, 3); }
	case EBuzSetting::WindowMode: return FMath::Clamp(static_cast<int32>(S->GetFullscreenMode()), 0, 2);
	case EBuzSetting::VSync: return S->IsVSyncEnabled() ? 1 : 0;
	case EBuzSetting::Volume: return FMath::RoundToInt(S->MasterVolume * 10.f);
	case EBuzSetting::MusicVolume: return FMath::RoundToInt(S->MusicVolume * 10.f);
	case EBuzSetting::EffectsVolume: return FMath::RoundToInt(S->EffectsVolume * 10.f);
	case EBuzSetting::VoiceVolume: return FMath::RoundToInt(S->VoiceVolume * 10.f);
	case EBuzSetting::Sensitivity: return FMath::RoundToInt(S->LookSensitivity * 10.f);
	case EBuzSetting::InvertY: return S->bInvertLookY ? 1 : 0;
	case EBuzSetting::Subtitles: return S->SubtitleScale < 0.95f ? 0 : (S->SubtitleScale > 1.1f ? 2 : 1);
	}
	return 0;
}

void UBuzSettingsWidget::SetValue(EBuzSetting Setting, int32 Value)
{
	UBuzGameUserSettings* S = UBuzGameUserSettings::Get();
	if (!S)
	{
		return;
	}
	switch (Setting)
	{
	case EBuzSetting::Quality: S->SetOverallScalabilityLevel(Value); break;
	case EBuzSetting::WindowMode: S->SetFullscreenMode(static_cast<EWindowMode::Type>(Value)); break;
	case EBuzSetting::VSync: S->SetVSyncEnabled(Value != 0); break;
	case EBuzSetting::Volume: S->MasterVolume = Value / 10.f; break;
	case EBuzSetting::MusicVolume: S->MusicVolume = Value / 10.f; break;
	case EBuzSetting::EffectsVolume: S->EffectsVolume = Value / 10.f; break;
	case EBuzSetting::VoiceVolume: S->VoiceVolume = Value / 10.f; break;
	case EBuzSetting::Sensitivity: S->LookSensitivity = Value / 10.f; break;
	case EBuzSetting::InvertY: S->bInvertLookY = Value != 0; break;
	case EBuzSetting::Subtitles: S->SubtitleScale = SubtitleScales[FMath::Clamp(Value, 0, 2)]; break;
	}
	S->ApplySettings(false);
}

FText UBuzSettingsWidget::FormatValue(EBuzSetting Setting, int32 Value) const
{
	switch (Setting)
	{
	case EBuzSetting::Quality: return BuzText::Get(QualityKeys[FMath::Clamp(Value, 0, 3)]);
	case EBuzSetting::WindowMode: return BuzText::Get(WindowKeys[FMath::Clamp(Value, 0, 2)]);
	case EBuzSetting::VSync:
	case EBuzSetting::InvertY: return BuzText::Get(Value ? TEXT("Set_On") : TEXT("Set_Off"));
	case EBuzSetting::Volume:
	case EBuzSetting::MusicVolume:
	case EBuzSetting::EffectsVolume:
	case EBuzSetting::VoiceVolume: return FText::Format(BuzText::Get(TEXT("Inv_Percent")), FText::AsNumber(Value * 10));
	case EBuzSetting::Sensitivity:
	{
		FNumberFormattingOptions One;
		One.MinimumFractionalDigits = 1;
		One.MaximumFractionalDigits = 1;
		return FText::AsNumber(Value / 10.f, &One);
	}
	case EBuzSetting::Subtitles: return BuzText::Get(SizeKeys[FMath::Clamp(Value, 0, 2)]);
	}
	return FText::GetEmpty();
}

void UBuzSettingsWidget::RefreshRows()
{
	for (int32 Index = 0; Index < Rows.Num(); ++Index)
	{
		const FRow& R = Rows[Index];
		const bool bOn = Index == Selected;
		const int32 V = GetValue(R.Setting);
		R.Value->SetText(FormatValue(R.Setting, V));
		R.Value->SetColorAndOpacity(bOn ? Style->Warm : Style->Text);
		R.Label->SetColorAndOpacity(bOn ? Style->Text : WithAlpha(Style->Text, 0.65f));
		R.Left->SetRenderOpacity(bOn && V > R.Min ? 1.f : 0.25f);
		R.Right->SetRenderOpacity(bOn && V < R.Max ? 1.f : 0.25f);
	}
}

void UBuzSettingsWidget::Select(int32 Row)
{
	if (FMath::Clamp(Row, 0, Rows.Num() - 1) != Selected)
	{
		UBuzAudioLibrary::PlayCue2D(this, TEXT("ui_select"));
	}
	Selected =FMath::Clamp(Row, 0, Rows.Num() - 1);
	RefreshRows();
}

void UBuzSettingsWidget::Change(int32 Row, int32 Delta)
{
	if (!Rows.IsValidIndex(Row))
	{
		return;
	}
	const FRow& R = Rows[Row];
	const int32 Before = GetValue(R.Setting);
	SetValue(R.Setting, FMath::Clamp(Before + Delta, R.Min, R.Max));
	if (GetValue(R.Setting) != Before)
	{
		UBuzAudioLibrary::PlayCue2D(this, TEXT("ui_click"));
	}
	Select(Row);
}

void UBuzSettingsWidget::HandleRowHovered(int32 Index, bool bUnused)
{
	Select(Index);
}

void UBuzSettingsWidget::HandleArrowClicked(int32 Index, bool bRight)
{
	Change(Index, bRight ? 1 : -1);
}

FReply UBuzSettingsWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	const FKey Key = InKeyEvent.GetKey();
	if (Key == EKeys::Up || Key == EKeys::W || Key == EKeys::Gamepad_DPad_Up) { Select(Selected - 1); return FReply::Handled(); }
	if (Key == EKeys::Down || Key == EKeys::S || Key == EKeys::Gamepad_DPad_Down) { Select(Selected + 1); return FReply::Handled(); }
	if (Key == EKeys::Left || Key == EKeys::A || Key == EKeys::Gamepad_DPad_Left) { Change(Selected, -1); return FReply::Handled(); }
	if (Key == EKeys::Right || Key == EKeys::D || Key == EKeys::Gamepad_DPad_Right) { Change(Selected, 1); return FReply::Handled(); }
	if (Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Right || Key == EKeys::Gamepad_Special_Right) { Close(); return FReply::Handled(); }
	return Super::NativeOnKeyDown(InGeometry, InKeyEvent);
}

void UBuzSettingsWidget::Close()
{
	if (UBuzGameUserSettings* S = UBuzGameUserSettings::Get())
	{
		S->SaveSettings();
	}
	UBuzAudioLibrary::PlayCue2D(this, TEXT("ui_back"));
	RemoveFromParent();
	OnClosed.Broadcast();
}
