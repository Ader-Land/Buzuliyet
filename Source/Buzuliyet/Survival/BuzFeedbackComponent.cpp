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

	// Post process: darker edges and a slight cold blue cast; hunger/thirst drain some colour. Strengths come from the
	// settings asset and stay mild so the way ahead is always visible.
	FPostProcessSettings& PP = Camera->PostProcessSettings;
	PP.bOverride_VignetteIntensity = true;
	PP.VignetteIntensity = FMath::Clamp(Settings->BaseVignette + ColdLevel * Settings->ColdVignette + FatigueLevel * Settings->FatigueVignette,
		0.f, Settings->MaxVignette);
	PP.bOverride_ColorSaturation = true;
	const float Saturation = FMath::Clamp(1.f - Settings->ColdDesaturation * ColdLevel - Settings->StarveDesaturation * StarveLevel,
		Settings->MinSaturation, 1.f);
	PP.ColorSaturation = FVector4(Saturation, Saturation, Saturation, 1.f);
	PP.bOverride_ColorGain = true;
	PP.ColorGain = FVector4(1.f - Settings->ColdBlueTint * ColdLevel, 1.f - 0.4f * Settings->ColdBlueTint * ColdLevel, 1.f, 1.f);
	Camera->PostProcessBlendWeight = 1.f;
	if (FrostMaterial)
	{
		FrostMaterial->SetScalarParameterValue(TEXT("Amount"), ColdLevel * UBuzUIStyle::Get()->FrostAtFullCold);
	}

	// Shivering: a small fast camera shake that grows as the cold gets worse.
	ShiverDegrees = ColdLevel > 0.f ? FMath::Lerp(Settings->ShiverMinDegrees, Settings->ShiverMaxDegrees, ColdLevel) : 0.f;
	if (ShiverDegrees > 0.f)
	{
		const float Hz = Settings->ShiverFrequency;
		const FRotator Shake(
			FMath::Sin(Clock * 2.f * PI * Hz) * ShiverDegrees,
			FMath::Sin(Clock * 2.f * PI * Hz * 0.7f) * ShiverDegrees * 0.6f,
			FMath::Sin(Clock * 2.f * PI * Hz * 0.85f) * ShiverDegrees * 0.8f);
		Camera->AddAdditiveOffset(FTransform(Shake), Camera->FieldOfView);
	}
}
