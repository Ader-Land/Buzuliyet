#include "UI/BuzUIStyle.h"

#include "Engine/Font.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInterface.h"
#include "Styling/CoreStyle.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/LocalPlayer.h"
#include "GameFramework/PlayerController.h"
#include "InputAction.h"
#include "UObject/Package.h"

namespace
{
	FLinearColor Hex(uint8 R, uint8 G, uint8 B, float A = 1.f)
	{
		FLinearColor C = FLinearColor::FromSRGBColor(FColor(R, G, B));
		C.A = A;
		return C;
	}
}

UBuzUIStyle::UBuzUIStyle()
{
	Panel = Hex(0x0E, 0x14, 0x1B, 0.7f);
	Text = Hex(0xE8, 0xF1, 0xF7);
	Secondary = Hex(0x9C, 0xC3, 0xDA);
	Muted = Hex(0x7D, 0x8B, 0x97);
	Warm = Hex(0xE8, 0xA2, 0x5A);
	Danger = Hex(0xD9, 0x58, 0x3B);
	HeatColor = Warm;
	HungerColor = Hex(0xC9, 0xA6, 0x6B);
	ThirstColor = Hex(0x7F, 0xB2, 0xD9);
	FatigueColor = Hex(0xA7, 0x9B, 0xC4);
	RingTrack = Hex(0x0E, 0x14, 0x1B, 0.55f);
}

const UBuzUIStyle* UBuzUIStyle::Get()
{
	static TWeakObjectPtr<const UBuzUIStyle> Cached;
	if (!Cached.IsValid())
	{
		const UBuzUIStyle* Loaded = LoadObject<UBuzUIStyle>(nullptr, TEXT("/Game/Buzuliyet/UI/DA_UIStyle.DA_UIStyle"), nullptr, LOAD_NoWarn);
		Cached = Loaded ? Loaded : GetDefault<UBuzUIStyle>();
	}
	return Cached.Get();
}

FSlateBrush UBuzUIStyle::RoundedBrush(const FLinearColor& Fill, const FLinearColor& Outline, float OutlineWidth, float Radius)
{
	FSlateBrush Brush;
	Brush.DrawAs = ESlateBrushDrawType::RoundedBox;
	Brush.TintColor = FSlateColor(Fill);
	Brush.OutlineSettings.CornerRadii = FVector4(Radius, Radius, Radius, Radius);
	Brush.OutlineSettings.RoundingType = ESlateBrushRoundingType::FixedRadius;
	Brush.OutlineSettings.Color = FSlateColor(Outline);
	Brush.OutlineSettings.Width = OutlineWidth;
	return Brush;
}

FText UBuzUIStyle::KeyLabel(const APlayerController* PC, const UInputAction* Action)
{
	const ULocalPlayer* LP = PC ? PC->GetLocalPlayer() : nullptr;
	const UEnhancedInputLocalPlayerSubsystem* Input = LP ? LP->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>() : nullptr;
	if (!Input || !Action)
	{
		return FText::GetEmpty();
	}
	const TArray<FKey> Keys = Input->QueryKeysMappedToAction(Action);
	for (const FKey& Key : Keys)
	{
		if (!Key.IsGamepadKey())
		{
			return Key.GetDisplayName(false);
		}
	}
	return Keys.Num() > 0 ? Keys[0].GetDisplayName(false) : FText::GetEmpty();
}

FSlateFontInfo UBuzUIStyle::DisplayFontInfo(int32 Size, FName Typeface) const
{
	// Oswald ships as one variable face; whatever typeface is asked for, it answers with Regular.
	return DisplayFont ? FSlateFontInfo(DisplayFont.Get(), Size, TEXT("Regular")) : FCoreStyle::GetDefaultFontStyle(Typeface, Size);
}

FSlateFontInfo UBuzUIStyle::BodyFontInfo(int32 Size, FName Typeface) const
{
	return BodyFont ? FSlateFontInfo(BodyFont.Get(), Size, Typeface) : FCoreStyle::GetDefaultFontStyle(Typeface, Size);
}
