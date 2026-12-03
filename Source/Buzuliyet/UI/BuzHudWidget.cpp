#include "UI/BuzHudWidget.h"

#include "Components/Border.h"
#include "Components/Image.h"
#include "Components/TextBlock.h"
#include "Cinematics/BuzCinematicDirector.h"
#include "Core/BuzuliyetCharacter.h"
#include "Core/BuzuliyetPlayerController.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/LocalPlayer.h"
#include "Engine/Texture2D.h"
#include "InputAction.h"
#include "Interaction/BuzInteractionComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Narration/BuzNarrationComponent.h"
#include "Save/BuzSaveSubsystem.h"
#include "Survival/BuzHintComponent.h"
#include "Survival/BuzVitalsComponent.h"
#include "UI/BuzText.h"
#include "UI/BuzUIStyle.h"
#include "Core/BuzGameUserSettings.h"

namespace
{
	const FName PercentParam(TEXT("Percent"));
	const FName FillParam(TEXT("FillColor"));
	const FName TrackParam(TEXT("TrackColor"));
	const FName ThicknessParam(TEXT("Thickness"));

	using BuzUI::WithAlpha;

	void ShowIf(UWidget* W, bool bShow)
	{
		if (W)
		{
			W->SetVisibility(bShow ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
		}
	}
}

void UBuzHudWidget::NativeConstruct()
{
	Super::NativeConstruct();
	ApplyStyle();

	if (UGameInstance* GI = GetGameInstance())
	{
		if (UBuzSaveSubsystem* Save = GI->GetSubsystem<UBuzSaveSubsystem>())
		{
			Save->OnGameSaved.AddUniqueDynamic(this, &UBuzHudWidget::HandleGameSaved);
		}
	}
}

void UBuzHudWidget::NativeDestruct()
{
	if (UGameInstance* GI = GetGameInstance())
	{
		if (UBuzSaveSubsystem* Save = GI->GetSubsystem<UBuzSaveSubsystem>())
		{
			Save->OnGameSaved.RemoveDynamic(this, &UBuzHudWidget::HandleGameSaved);
		}
	}
	Super::NativeDestruct();
}

void UBuzHudWidget::SetupVital(FVitalView& View, UWidget* Box, UImage* Ring, UImage* Icon, UTexture2D* IconTexture, const FLinearColor& Color)
{
	View.Box = Box;
	View.Ring = Ring;
	View.Color = Color;
	if (Ring && Style->RingMaterial)
	{
		View.RingMaterial = UMaterialInstanceDynamic::Create(Style->RingMaterial, this);
		View.RingMaterial->SetVectorParameterValue(TrackParam, Style->RingTrack);
		View.RingMaterial->SetVectorParameterValue(FillParam, Color);
		View.RingMaterial->SetScalarParameterValue(ThicknessParam, 0.12f);
		Materials.Add(View.RingMaterial);
		Ring->SetBrushFromMaterial(View.RingMaterial);
	}
	if (Icon)
	{
		if (IconTexture)
		{
			Icon->SetBrushFromTexture(IconTexture, false);
		}
		Icon->SetColorAndOpacity(Style->Text);
	}
	if (Box)
	{
		Box->SetRenderOpacity(0.f);
	}
}

void UBuzHudWidget::StyleKeyFrame(UBorder* Frame, UTextBlock* Key)
{
	if (Frame)
	{
		Frame->SetBrush(UBuzUIStyle::RoundedBrush(WithAlpha(Style->Panel, 0.8f), WithAlpha(Style->Text, 0.7f), 1.f, 4.f));
		Frame->SetPadding(FMargin(7.f, 1.f, 7.f, 2.f));
	}
	if (Key)
	{
		Key->SetFont(Style->DisplayFontInfo(Style->KeyFontSize));
		Key->SetColorAndOpacity(Style->Text);
	}
}

void UBuzHudWidget::ApplyStyle()
{
	Style = UBuzUIStyle::Get();

	SetupVital(Heat, HeatBox, HeatRing, HeatIcon, Style->HeatIcon, Style->HeatColor);
	SetupVital(Hunger, HungerBox, HungerRing, HungerIcon, Style->HungerIcon, Style->HungerColor);
	SetupVital(Thirst, ThirstBox, ThirstRing, ThirstIcon, Style->ThirstIcon, Style->ThirstColor);
	SetupVital(Fatigue, FatigueBox, FatigueRing, FatigueIcon, Style->FatigueIcon, Style->FatigueColor);
	ShowIf(HeatTrend, false);

	// a soft round dot; it grows slightly when something can be used
	FSlateBrush Dot;
	Dot.DrawAs = ESlateBrushDrawType::RoundedBox;
	Dot.TintColor = FSlateColor(WithAlpha(Style->Text, 0.85f));
	Dot.OutlineSettings.RoundingType = ESlateBrushRoundingType::HalfHeightRadius;
	Dot.OutlineSettings.Color = FSlateColor(FLinearColor(0.f, 0.f, 0.f, 0.35f));
	Dot.OutlineSettings.Width = 1.f;
	Dot.ImageSize = FVector2D(6.f, 6.f);
	CrossDot->SetBrush(Dot);

	if (Style->RingMaterial)
	{
		HoldMaterial = UMaterialInstanceDynamic::Create(Style->RingMaterial, this);
		HoldMaterial->SetVectorParameterValue(TrackParam, WithAlpha(Style->Text, 0.18f));
		HoldMaterial->SetVectorParameterValue(FillParam, Style->Warm);
		HoldMaterial->SetScalarParameterValue(ThicknessParam, 0.1f);
		HoldRing->SetBrushFromMaterial(HoldMaterial);
	}
	ShowIf(HoldRing, false);

	StyleKeyFrame(PromptKeyFrame, PromptKey);
	StyleKeyFrame(SecondaryKeyFrame, SecondaryKey);
	for (UTextBlock* T : { PromptText.Get(), SecondaryPromptText.Get() })
	{
		T->SetFont(Style->BodyFontInfo(Style->PromptFontSize, TEXT("Medium")));
		T->SetColorAndOpacity(Style->Text);
		T->SetShadowOffset(FVector2D(1.f, 1.f));
		T->SetShadowColorAndOpacity(FLinearColor(0.f, 0.f, 0.f, 0.75f));
	}
	SecondaryRow->SetRenderOpacity(0.8f);
	ShowIf(PromptRow, false);
	ShowIf(SecondaryRow, false);

	if (Style->ScrimMaterial)
	{
		SubtitleBox->SetBrushFromMaterial(Style->ScrimMaterial);
	}
	SubtitleBox->SetPadding(FMargin(40.f, 8.f, 40.f, 10.f));
	SubtitleBox->SetRenderOpacity(0.f);
	if (Style->RadioIcon)
	{
		SubtitleIcon->SetBrushFromTexture(Style->RadioIcon, false);
	}
	SubtitleIcon->SetDesiredSizeOverride(FVector2D(Style->SubtitleFontSize, Style->SubtitleFontSize));
	SubtitleIcon->SetColorAndOpacity(Style->Secondary);
	// a fixed wrap width: auto-wrap inside an auto-sized canvas slot collapses to one word per line
	SubtitleText->SetAutoWrapText(false);
	SubtitleText->SetWrapTextAt(980.f);
	SubtitleText->SetJustification(ETextJustify::Center);

	if (Style->SaveIcon)
	{
		SaveToastIcon->SetBrushFromTexture(Style->SaveIcon, false);
	}
	SaveToastIcon->SetDesiredSizeOverride(FVector2D(22.f, 22.f));
	SaveToastIcon->SetColorAndOpacity(Style->Warm);
	FSlateFontInfo ToastFont = Style->DisplayFontInfo(Style->ToastFontSize);
	ToastFont.LetterSpacing = 160;
	SaveToastText->SetFont(ToastFont);
	SaveToastText->SetColorAndOpacity(Style->Text);
	SaveToastText->SetText(BuzText::Get(TEXT("Toast_Saved")));
	SaveToast->SetRenderOpacity(0.f);
}

void UBuzHudWidget::TickVital(FVitalView& View, float Value, float ExternalRate, bool bForce, float Dt)
{
	if (!View.Box)
	{
		return;
	}
	if (View.LastValue < 0.f)
	{
		View.LastValue = Value;
	}
	// rate in meter points per minute; heat passes the simulation's own rate, the others are measured
	if (ExternalRate != TNumericLimits<float>::Max())
	{
		View.Rate = ExternalRate;
	}
	else if (Dt > KINDA_SMALL_NUMBER)
	{
		const float Instant = (Value - View.LastValue) * 100.f / Dt * 60.f;
		View.Rate = FMath::Lerp(View.Rate, Instant, FMath::Clamp(Dt * 1.5f, 0.f, 1.f));
	}
	View.LastValue = Value;

	const bool bReason = bForce || Value < Style->VitalVisibleBelow || FMath::Abs(View.Rate) >= Style->VitalShowRatePerMinute;
	View.Linger = bReason ? Style->VitalLingerSeconds : View.Linger - Dt;
	View.Shown = FMath::FInterpConstantTo(View.Shown, View.Linger > 0.f ? 1.f : 0.f, Dt, 1.f / Style->FadeSeconds);
	View.Box->SetRenderOpacity(View.Shown);

	if (View.RingMaterial)
	{
		const bool bCritical = Value < Style->VitalCriticalBelow;
		const float Pulse = bCritical ? 0.55f + 0.45f * FMath::Cos(Clock * 4.f) : 1.f;
		View.RingMaterial->SetScalarParameterValue(PercentParam, FMath::Clamp(Value, 0.f, 1.f));
		View.RingMaterial->SetVectorParameterValue(FillParam, WithAlpha(bCritical ? Style->Danger : View.Color, Pulse));
	}
}

FText UBuzHudWidget::KeyLabelFor(const UInputAction* Action) const
{
	return UBuzUIStyle::KeyLabel(GetOwningPlayer(), Action);
}

void UBuzHudWidget::TickSubtitle(float Dt)
{
	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(GetOwningPlayerPawn());
	FText Line;
	bool bRadio = false;
	FLinearColor Tint = Style->Text;
	bool bRecording = false;
	int32 StyleKey = 0;
	if (const UBuzNarrationComponent* Narration = Character ? Character->GetNarration() : nullptr)
	{
		Line = Narration->GetSubtitle();
		bRadio = !Line.IsEmpty() && Narration->GetSubtitleKind() == EBuzVoiceKind::Radio;
		// cinematic dialogue reads like a recording: upright and tinted by who speaks
		bRecording = !Line.IsEmpty() && (Narration->GetSubtitleKind() == EBuzVoiceKind::Recording || Narration->GetSubtitleKind() == EBuzVoiceKind::Dialogue);
		if (bRecording)
		{
			const EBuzVoiceSpeaker Speaker = Narration->GetSubtitleSpeaker();
			Tint = Speaker == EBuzVoiceSpeaker::Mother ? Style->MotherColor
				: Speaker == EBuzVoiceSpeaker::Father ? Style->FatherColor
				: Speaker == EBuzVoiceSpeaker::Townsperson ? Style->TownspersonColor : Style->Text;
			StyleKey = 2 + static_cast<int32>(Speaker);
		}
		else if (bRadio)
		{
			StyleKey = 1;
		}
	}
	// (hints are inner-voice lines now: they arrive through the narration component like every other thought)

	if (!Line.IsEmpty() && (!Line.EqualTo(ShownSubtitle) || StyleKey != ShownSubtitleStyle))
	{
		ShownSubtitle = Line;
		ShownSubtitleStyle = StyleKey;
		SubtitleText->SetText(ShownSubtitle);
		const UBuzGameUserSettings* Options = UBuzGameUserSettings::Get();
		const int32 Size = FMath::RoundToInt(Style->SubtitleFontSize * (Options ? Options->SubtitleScale : 1.f));
		SubtitleText->SetFont(Style->BodyFontInfo(Size, (bRadio || bRecording) ? TEXT("Regular") : TEXT("Italic")));
		SubtitleText->SetColorAndOpacity(bRadio ? Style->Secondary : Tint);
		ShowIf(SubtitleIcon, bRadio);
	}
	SubtitleAlpha = FMath::FInterpConstantTo(SubtitleAlpha, Line.IsEmpty() ? 0.f : 1.f, Dt, 1.f / Style->SubtitleFadeSeconds);
	SubtitleBox->SetRenderOpacity(SubtitleAlpha);
	ShowIf(SubtitleBox, SubtitleAlpha > 0.f);
}

void UBuzHudWidget::HandleGameSaved()
{
	// the automatic save on the first frame happens under the wake-up fade; do not announce it
	if (Clock > 3.f)
	{
		ToastRemaining = Style ? Style->SaveToastSeconds : 2.5f;
	}
}

void UBuzHudWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	Clock += InDeltaTime;

	const ABuzuliyetCharacter* Character = Cast<ABuzuliyetCharacter>(GetOwningPlayerPawn());
	if (!Character || !Style)
	{
		return;
	}
	const ABuzuliyetPlayerController* PC = Cast<ABuzuliyetPlayerController>(GetOwningPlayer());
	const bool bInventory = PC && PC->IsInventoryOpen();
	const bool bForce = bInventory || Clock < Style->VitalStartupSeconds;

	if (const UBuzVitalsComponent* Vitals = Character->GetVitals())
	{
		const float HeatRate = Vitals->ComputeHeatBreakdown().RatePerMinute;
		const float Unset = TNumericLimits<float>::Max();
		TickVital(Heat, Vitals->GetMeter(EBuzMeter::Heat) / 100.f, HeatRate, bForce, InDeltaTime);
		TickVital(Hunger, Vitals->GetMeter(EBuzMeter::Hunger) / 100.f, Unset, bForce, InDeltaTime);
		TickVital(Thirst, Vitals->GetMeter(EBuzMeter::Thirst) / 100.f, Unset, bForce, InDeltaTime);
		TickVital(Fatigue, Vitals->GetMeter(EBuzMeter::Fatigue) / 100.f, Unset, bForce, InDeltaTime);

		// warming / cooling arrow beside the heat ring
		const bool bWarming = HeatRate >= Style->HeatTrendRatePerMinute;
		const bool bCooling = HeatRate <= -Style->HeatTrendRatePerMinute;
		ShowIf(HeatTrend, bWarming || bCooling);
		if (bWarming || bCooling)
		{
			UTexture2D* Arrow = bWarming ? Style->TrendUpIcon : Style->TrendDownIcon;
			if (Arrow)
			{
				HeatTrend->SetBrushFromTexture(Arrow, false);
			}
			HeatTrend->SetColorAndOpacity(bWarming ? Style->Warm : Style->Secondary);
		}
	}

	// prompts carry the key that is actually bound
	KeyRefresh -= InDeltaTime;
	if (KeyRefresh <= 0.f)
	{
		KeyRefresh = 1.f;
		InteractKeyText = KeyLabelFor(Character->GetInteractAction());
		SecondaryKeyText = KeyLabelFor(Character->GetSecondaryInteractAction());
	}
	bool bHasPrompt = false;
	if (const UBuzInteractionComponent* Interaction = Character->GetInteraction())
	{
		const FText Primary = Interaction->GetFocusLabel();
		const FText Secondary = Interaction->GetSecondaryFocusLabel();
		bHasPrompt = !Primary.IsEmpty() || !Secondary.IsEmpty();
		ShowIf(PromptRow, !Primary.IsEmpty() && !bInventory);
		ShowIf(SecondaryRow, !Secondary.IsEmpty() && !bInventory);
		PromptText->SetText(Primary);
		PromptKey->SetText(InteractKeyText);
		SecondaryPromptText->SetText(Secondary);
		SecondaryKey->SetText(SecondaryKeyText);

		const bool bHolding = Interaction->IsHolding();
		ShowIf(HoldRing, bHolding && !bInventory);
		if (bHolding && HoldMaterial)
		{
			HoldMaterial->SetScalarParameterValue(PercentParam, Interaction->GetHoldProgress());
		}
	}
	DotScale = FMath::FInterpTo(DotScale, bHasPrompt ? 1.6f : 1.f, InDeltaTime, 12.f);
	CrossDot->SetRenderScale(FVector2D(DotScale, DotScale));
	ShowIf(CrossDot, !bInventory);

	TickSubtitle(InDeltaTime);

	// a cinematic shows only the subtitles: meters, prompts and the dot step aside
	// (the meter boxes fade by opacity, so their visibility is restored here every frame; the rest is re-set above every frame)
	const bool bCinematic = ABuzCinematicDirector::IsCinematicActive(this);
	for (UWidget* W : { HeatBox.Get(), HungerBox.Get(), ThirstBox.Get(), FatigueBox.Get() })
	{
		ShowIf(W, !bCinematic);
	}
	if (bCinematic)
	{
		for (UWidget* W : TArray<UWidget*>{ HeatTrend.Get(), PromptRow.Get(), SecondaryRow.Get(), HoldRing.Get(), CrossDot.Get() })
		{
			ShowIf(W, false);
		}
	}

	ToastRemaining = FMath::Max(0.f, ToastRemaining - InDeltaTime);
	const float ToastTarget = ToastRemaining > 0.f ? 1.f : 0.f;
	SaveToast->SetRenderOpacity(FMath::FInterpConstantTo(SaveToast->GetRenderOpacity(), ToastTarget, InDeltaTime, 1.f / Style->FadeSeconds));
}
