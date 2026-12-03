#include "UI/BuzNoteWidget.h"

#include "Audio/BuzAudioLibrary.h"
#include "Components/Border.h"
#include "Components/TextBlock.h"
#include "UI/BuzText.h"
#include "UI/BuzUIStyle.h"

using BuzUI::WithAlpha;

void UBuzNoteWidget::NativeConstruct()
{
	Super::NativeConstruct();
	SetIsFocusable(true);
	const UBuzUIStyle* Style = UBuzUIStyle::Get();

	// a sheet of paper: warm off-white with a faint edge, dark ink
	Panel->SetBrush(UBuzUIStyle::RoundedBrush(Style->NotePaper, WithAlpha(Style->NoteInk, 0.25f), 1.f, 3.f));
	Panel->SetPadding(FMargin(56.f, 44.f));
	FSlateFontInfo Header = Style->DisplayFontInfo(24);
	Header.LetterSpacing = 120;
	TitleText->SetFont(Header);
	TitleText->SetColorAndOpacity(Style->NoteInk);
	BodyText->SetFont(Style->BodyFontInfo(22, TEXT("Italic")));
	BodyText->SetColorAndOpacity(WithAlpha(Style->NoteInk, 0.92f));
	BodyText->SetAutoWrapText(true);
	if (HintText)
	{
		HintText->SetFont(Style->BodyFontInfo(15));
		HintText->SetColorAndOpacity(WithAlpha(Style->NoteInk, 0.55f));
		HintText->SetText(BuzText::Get(TEXT("Note_Close")));
	}
	UBuzAudioLibrary::PlayCue2D(this, TEXT("note_open"));
}

void UBuzNoteWidget::SetNote(FName TitleKey, FName BodyKey)
{
	TitleText->SetText(BuzText::Get(*TitleKey.ToString()));
	BodyText->SetText(BuzText::Get(*BodyKey.ToString()));
}

void UBuzNoteWidget::Close()
{
	if (bClosed)
	{
		return;
	}
	bClosed = true;
	UBuzAudioLibrary::PlayCue2D(this, TEXT("note_close"));
	RemoveFromParent();
	OnClosed.Broadcast();
}

FReply UBuzNoteWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	const FKey Key = InKeyEvent.GetKey();
	// the E that opened the note may still be held: its auto-repeat must not put the note straight down
	if (InKeyEvent.IsRepeat())
	{
		return FReply::Handled();
	}
	if (Key == EKeys::Escape || Key == EKeys::E || Key == EKeys::Enter || Key == EKeys::SpaceBar
		|| Key == EKeys::Gamepad_FaceButton_Right || Key == EKeys::Gamepad_FaceButton_Bottom || Key == EKeys::Gamepad_Special_Right)
	{
		Close();
		return FReply::Handled();
	}
	return Super::NativeOnKeyDown(InGeometry, InKeyEvent);
}

FReply UBuzNoteWidget::NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	Close();
	return FReply::Handled();
}
