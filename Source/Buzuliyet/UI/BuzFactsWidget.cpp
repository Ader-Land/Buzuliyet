#include "UI/BuzFactsWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "UI/BuzText.h"
#include "UI/BuzUIStyle.h"

using BuzUI::WithAlpha;

namespace
{
	// the whole screen fades in over the black the epilogue ended on
	constexpr float FactsFadeInSeconds = 2.f;
	constexpr float FactsContinueFadeSeconds = 1.f;
}

void UBuzFactsWidget::NativeConstruct()
{
	Super::NativeConstruct();
	SetIsFocusable(true);
	const UBuzUIStyle* Style = UBuzUIStyle::Get();
	MinSeconds = Style->FactsMinSeconds;

	Backdrop->SetBrushColor(FLinearColor::Black);
	Body->ClearChildren();

	FSlateFontInfo Title = Style->DisplayFontInfo(34);
	Title.LetterSpacing = 160;
	const FSlateFontInfo Text = Style->BodyFontInfo(20);
	const FLinearColor Ink = WithAlpha(Style->Text, 0.92f);

	AddText(TEXT("Facts_Title"), Title, Style->Text, 0.f);
	// the fiction is said first and set apart in the warm colour: the player must not leave thinking the frozen world was a forecast
	AddText(TEXT("Facts_Fiction"), Style->BodyFontInfo(22, TEXT("Italic")), Style->Warm, 34.f);
	AddText(TEXT("Facts_Real_1"), Text, Ink, 28.f);
	AddText(TEXT("Facts_Real_2"), Text, Ink, 12.f);
	AddText(TEXT("Facts_Real_3"), Text, Ink, 12.f);
	AddText(TEXT("Facts_Real_4"), Text, Ink, 12.f);
	AddText(TEXT("Facts_Action"), Style->BodyFontInfo(21, TEXT("Medium")), Style->Text, 28.f);
	AddText(TEXT("Facts_Sources"), Style->BodyFontInfo(15), Style->Muted, 28.f);
	ContinueText = AddText(TEXT("Menu_Continue"), Style->DisplayFontInfo(20), Style->Secondary, 40.f);
	ContinueText->SetRenderOpacity(0.f);

	SetRenderOpacity(0.f);
}

UTextBlock* UBuzFactsWidget::AddText(FName Key, const FSlateFontInfo& Font, const FLinearColor& Colour, float SpaceBefore)
{
	UTextBlock* Block = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
	Block->SetText(BuzText::Get(*Key.ToString()));
	Block->SetFont(Font);
	Block->SetColorAndOpacity(Colour);
	Block->SetAutoWrapText(true);
	if (UVerticalBoxSlot* BoxSlot = Body->AddChildToVerticalBox(Block))
	{
		BoxSlot->SetPadding(FMargin(0.f, SpaceBefore, 0.f, 0.f));
		BoxSlot->SetHorizontalAlignment(HAlign_Fill);
	}
	return Block;
}

void UBuzFactsWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	Elapsed += InDeltaTime;
	SetRenderOpacity(FMath::Clamp(Elapsed / FactsFadeInSeconds, 0.f, 1.f));
	if (ContinueText)
	{
		ContinueText->SetRenderOpacity(FMath::Clamp((Elapsed - MinSeconds) / FactsContinueFadeSeconds, 0.f, 1.f));
	}
}

void UBuzFactsWidget::Close()
{
	if (bClosed || !CanContinue())
	{
		return;
	}
	bClosed = true;
	RemoveFromParent();
	OnClosed.Broadcast();
}

FReply UBuzFactsWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	const FKey Key = InKeyEvent.GetKey();
	if (!InKeyEvent.IsRepeat() && (Key == EKeys::Enter || Key == EKeys::SpaceBar || Key == EKeys::E || Key == EKeys::Gamepad_FaceButton_Bottom))
	{
		Close();
	}
	// every key is swallowed: Esc must not open the pause menu over the last screen
	return FReply::Handled();
}

FReply UBuzFactsWidget::NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	Close();
	return FReply::Handled();
}
