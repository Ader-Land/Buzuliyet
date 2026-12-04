#include "UI/BuzCreditsWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "UI/BuzText.h"
#include "UI/BuzUIStyle.h"

using BuzUI::WithAlpha;

namespace
{
	constexpr float CreditsFadeInSeconds = 1.5f;
	constexpr float CreditsFadeOutSeconds = 1.5f;
}

void UBuzCreditsWidget::NativeConstruct()
{
	Super::NativeConstruct();
	SetIsFocusable(true);
	const UBuzUIStyle* Style = UBuzUIStyle::Get();

	Backdrop->SetBrushColor(FLinearColor::Black);
	Body->ClearChildren();

	FSlateFontInfo Logo = Style->DisplayFontInfo(64);
	Logo.LetterSpacing = 220;
	FSlateFontInfo Heading = Style->DisplayFontInfo(22);
	Heading.LetterSpacing = 180;
	const FSlateFontInfo Line = Style->BodyFontInfo(20);
	const FSlateFontInfo Small = Style->BodyFontInfo(16);
	const FLinearColor Ink = WithAlpha(Style->Text, 0.9f);

	AddText(TEXT("Menu_Title"), Logo, Style->Text, 0.f);
	AddText(TEXT("Credits_Developer"), Style->DisplayFontInfo(24), Style->Warm, 26.f);

	AddText(TEXT("Credits_ToolsTitle"), Heading, Style->Secondary, 110.f);
	AddText(TEXT("Credits_Engine"), Line, Ink, 18.f);
	AddText(TEXT("Credits_Blender"), Line, Ink, 8.f);

	AddText(TEXT("Credits_AssetsTitle"), Heading, Style->Secondary, 90.f);
	for (const TCHAR* Key : { TEXT("Credits_Sound"), TEXT("Credits_Music"), TEXT("Credits_Icons"), TEXT("Credits_Fonts") })
	{
		AddText(Key, Line, Ink, Key == FString(TEXT("Credits_Sound")) ? 18.f : 8.f);
	}

	AddText(TEXT("Credits_SourcesTitle"), Heading, Style->Secondary, 90.f);
	for (int32 Index = 1; Index <= 5; ++Index)
	{
		AddText(*FString::Printf(TEXT("Credits_Source_%d"), Index), Small, Ink, Index == 1 ? 18.f : 10.f);
	}

	AddText(TEXT("Credits_Unreal"), Small, Style->Muted, 90.f);
	LastLine = AddText(TEXT("Credits_Thanks"), Style->DisplayFontInfo(30), Style->Text, 160.f);

	// hidden until the first tick knows the screen and the column heights and places the column below the screen
	Column->SetRenderOpacity(0.f);
	SetRenderOpacity(0.f);
}

UTextBlock* UBuzCreditsWidget::AddText(FName Key, const FSlateFontInfo& Font, const FLinearColor& Colour, float SpaceBefore)
{
	UTextBlock* Block = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
	Block->SetText(BuzText::Get(*Key.ToString()));
	Block->SetFont(Font);
	Block->SetColorAndOpacity(Colour);
	Block->SetJustification(ETextJustify::Center);
	Block->SetAutoWrapText(true);
	if (UVerticalBoxSlot* BoxSlot = Body->AddChildToVerticalBox(Block))
	{
		BoxSlot->SetPadding(FMargin(0.f, SpaceBefore, 0.f, 0.f));
		BoxSlot->SetHorizontalAlignment(HAlign_Fill);
	}
	return Block;
}

void UBuzCreditsWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	if (bFinished)
	{
		return;
	}
	const UBuzUIStyle* Style = UBuzUIStyle::Get();
	const float ScreenH = MyGeometry.GetLocalSize().Y;
	const float ColumnH = Column->GetDesiredSize().Y;
	if (ScreenH <= 1.f || ColumnH <= 1.f)
	{
		return;
	}
	if (!bStarted)
	{
		// the column starts just below the bottom edge
		bStarted = true;
		Offset = ScreenH;
		Column->SetRenderOpacity(1.f);
	}

	// the roll stops when the last line ("thank you") sits in the middle of the screen
	const float LastH = LastLine ? LastLine->GetDesiredSize().Y : 0.f;
	const float StopOffset = ScreenH * 0.5f - ColumnH + LastH * 0.5f;
	if (Offset > StopOffset)
	{
		Offset = FMath::Max(StopOffset, Offset - Style->CreditsScrollSpeed * InDeltaTime);
		SetRenderOpacity(FMath::Min(1.f, GetRenderOpacity() + InDeltaTime / CreditsFadeInSeconds));
	}
	else
	{
		HoldElapsed += InDeltaTime;
		const float FadeStart = Style->CreditsEndHoldSeconds;
		SetRenderOpacity(FMath::Clamp(1.f - (HoldElapsed - FadeStart) / CreditsFadeOutSeconds, 0.f, 1.f));
		if (HoldElapsed >= FadeStart + CreditsFadeOutSeconds)
		{
			Finish();
			return;
		}
	}
	Column->SetRenderTranslation(FVector2D(0.f, Offset));
}

void UBuzCreditsWidget::Finish()
{
	if (bFinished)
	{
		return;
	}
	bFinished = true;
	RemoveFromParent();
	OnFinished.Broadcast();
}

FReply UBuzCreditsWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	const FKey Key = InKeyEvent.GetKey();
	if (bSkippable && !InKeyEvent.IsRepeat()
		&& (Key == EKeys::Escape || Key == EKeys::Enter || Key == EKeys::SpaceBar || Key == EKeys::E
			|| Key == EKeys::Gamepad_FaceButton_Bottom || Key == EKeys::Gamepad_FaceButton_Right || Key == EKeys::Gamepad_Special_Right))
	{
		Finish();
	}
	// every key is swallowed: at the end of the game Esc must not open the pause menu over the roll
	return FReply::Handled();
}

FReply UBuzCreditsWidget::NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	if (bSkippable)
	{
		Finish();
	}
	return FReply::Handled();
}
