#include "Survival/BuzFeedbackComponent.h"

#include "Camera/CameraComponent.h"
#include "Survival/BuzSurvivalSettings.h"
#include "Survival/BuzVitalsComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UI/BuzUIStyle.h"

UBuzFeedbackComponent::UBuzFeedbackComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UBuzFeedbackComponent::Initialize(UBuzSurvivalSettings* InSettings, UCameraComponent* InCamera, UBuzVitalsComponent* InVitals)
{
	Settings = InSettings ? InSettings : NewObject<UBuzSurvivalSettings>(this);
	Camera = InCamera;
	// edge frost that creeps in from the screen border as the cold bites (M_PP_Frost, driven by ColdLevel)
	if (Camera && !FrostMaterial)
	{
		if (UMaterialInterface* Frost = UBuzUIStyle::Get()->FrostMaterial)
		{
			FrostMaterial = UMaterialInstanceDynamic::Create(Frost, this);
			Camera->PostProcessSettings.WeightedBlendables.Array.Add(FWeightedBlendable(1.f, FrostMaterial));
		}
	}
	Vitals = InVitals;
}

void UBuzFeedbackComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	if (!Settings || !Camera || !Vitals)
	{
		return;
	}
	Clock += DeltaTime;

	const float Heat = Vitals->GetMeter(EBuzMeter::Heat);
	const float Warn = Settings->HeatWarningThreshold;
	const float Crit = Settings->HeatCriticalThreshold;
	if (Heat >= Warn)
	{
		ColdLevel = 0.f;
	}
	else if (Heat >= Crit)
	{
		ColdLevel = FMath::GetMappedRangeValueClamped(FVector2D(Warn, Crit), FVector2D(0.35f, 0.7f), Heat);
	}
	else
	{
		ColdLevel = FMath::GetMappedRangeValueClamped(FVector2D(Crit, 0.f), FVector2D(0.7f, 1.f), Heat);
	}

	const float StarveMeter = FMath::Min(Vitals->GetMeter(EBuzMeter::Hunger), Vitals->GetMeter(EBuzMeter::Thirst));
	StarveLevel = FMath::GetMappedRangeValueClamped(FVector2D(Settings->StarveFeedbackThreshold, 0.f), FVector2D(0.f, 1.f), StarveMeter);
	FatigueLevel = FMath::GetMappedRangeValueClamped(FVector2D(Settings->FatigueFeedbackThreshold, 0.f), FVector2D(0.f, 1.f), Vitals->GetMeter(EBuzMeter::Fatigue));

	// Post process: frosty darkened edges and a cold blue cast; hunger/thirst drain the colour.
	FPostProcessSettings& PP = Camera->PostProcessSettings;
	PP.bOverride_VignetteIntensity = true;
	PP.VignetteIntensity = FMath::Clamp(0.4f + ColdLevel * 1.0f + FatigueLevel * 0.8f, 0.f, 2.f);
	PP.bOverride_ColorSaturation = true;
	const float Saturation = FMath::Clamp(1.f - 0.45f * ColdLevel - 0.4f * StarveLevel, 0.2f, 1.f);
	PP.ColorSaturation = FVector4(Saturation, Saturation, Saturation, 1.f);
	PP.bOverride_ColorGain = true;
	PP.ColorGain = FVector4(1.f - 0.25f * ColdLevel, 1.f - 0.1f * ColdLevel, 1.f, 1.f);
	Camera->PostProcessBlendWeight = 1.f;
	if (FrostMaterial)
	{
		FrostMaterial->SetScalarParameterValue(TEXT("Amount"), ColdLevel * UBuzUIStyle::Get()->FrostAtFullCold);
	}

	// Shivering: a small fast camera shake that grows as the cold gets worse.
	ShiverDegrees = ColdLevel > 0.f ? 0.25f + 0.9f * ColdLevel : 0.f;
	if (ShiverDegrees > 0.f)
	{
		const FRotator Shake(
			FMath::Sin(Clock * 2.f * PI * 13.f) * ShiverDegrees,
			FMath::Sin(Clock * 2.f * PI * 9.1f) * ShiverDegrees * 0.6f,
			FMath::Sin(Clock * 2.f * PI * 11.f) * ShiverDegrees * 0.8f);
		Camera->AddAdditiveOffset(FTransform(Shake), Camera->FieldOfView);
	}
}
