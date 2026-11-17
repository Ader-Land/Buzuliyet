#include "UI/BuzHudWidget.h"

#include "Components/ProgressBar.h"
#include "Components/TextBlock.h"
#include "Core/BuzuliyetCharacter.h"
#include "Interaction/BuzInteractionComponent.h"
#include "Narration/BuzNarrationComponent.h"
#include "Survival/BuzHintComponent.h"
#include "Survival/BuzVitalsComponent.h"
#include "UI/BuzText.h"

void UBuzHudWidget::NativeConstruct()
{
	Super::NativeConstruct();

	// Placeholder colours; the real look comes with the art pass.
	HeatBar->SetFillColorAndOpacity(FLinearColor(1.f, 0.55f, 0.15f));
	HungerBar->SetFillColorAndOpacity(FLinearColor(0.45f, 0.8f, 0.3f));
	ThirstBar->SetFillColorAndOpacity(FLinearColor(0.3f, 0.65f, 1.f));
	FatigueBar->SetFillColorAndOpacity(FLinearColor(0.7f, 0.5f, 0.95f));
	HoldBar->SetFillColorAndOpacity(FLinearColor::White);
}

void UBuzHudWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);

	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(GetOwningPlayerPawn());
	if (!Character)
	{
		return;
	}

	if (const UBuzVitalsComponent* Vitals = Character->GetVitals())
	{
		HeatBar->SetPercent(Vitals->GetMeter(EBuzMeter::Heat) / 100.f);
		HungerBar->SetPercent(Vitals->GetMeter(EBuzMeter::Hunger) / 100.f);
		ThirstBar->SetPercent(Vitals->GetMeter(EBuzMeter::Thirst) / 100.f);
		FatigueBar->SetPercent(Vitals->GetMeter(EBuzMeter::Fatigue) / 100.f);
	}

	if (const UBuzHintComponent* Hints = Character->GetHints())
	{
		HintText->SetText(Hints->GetActiveHint());
	}

	if (const UBuzNarrationComponent* Narration = Character->GetNarration())
	{
		SubtitleText->SetText(Narration->GetSubtitle());
		// Radio lines are cooler in tone than the inner voice (placeholder colours until the art pass).
		SubtitleText->SetColorAndOpacity(FSlateColor(Narration->GetSubtitleKind() == EBuzVoiceKind::Radio ? FLinearColor(0.75f, 0.88f, 1.f) : FLinearColor::White));
	}

	if (const UBuzInteractionComponent* Interaction = Character->GetInteraction())
	{
		const FText Primary = Interaction->GetFocusLabel();
		const FText Secondary = Interaction->GetSecondaryFocusLabel();
		PromptText->SetText(Primary.IsEmpty() ? FText::GetEmpty() : BuzText::Format(TEXT("PromptPrimary"), Primary));
		SecondaryPromptText->SetText(Secondary.IsEmpty() ? FText::GetEmpty() : BuzText::Format(TEXT("PromptSecondary"), Secondary));

		HoldBar->SetVisibility(Interaction->IsHolding() ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
		HoldBar->SetPercent(Interaction->GetHoldProgress());
	}
}
