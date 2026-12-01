#include "Weather/BuzWeatherActor.h"

#include "Buzuliyet.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/VolumetricCloudComponent.h"
#include "Core/BuzStoryFlags.h"
#include "Core/BuzuliyetGameState.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/SkyLight.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Survival/BuzIndoorVolume.h"

ABuzWeatherActor::ABuzWeatherActor()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

void ABuzWeatherActor::BeginPlay()
{
	Super::BeginPlay();

	const ABuzuliyetGameState* State = GetWorld()->GetGameState<ABuzuliyetGameState>();
	if (!State || !State->WeatherSettings || !State->WeatherSettings->WeatherTable)
	{
		UE_LOG(LogBuzuliyet, Warning, TEXT("Weather actor has no weather settings or weather table; lighting stays as authored."));
		SetActorTickEnabled(false);
		return;
	}

	Keys.Reset();
	State->WeatherSettings->WeatherTable->ForeachRow<FBuzWeatherRow>(TEXT("BuzWeather"),
		[this](const FName&, const FBuzWeatherRow& Row) { Keys.Add(Row); });
	Keys.Sort([](const FBuzWeatherRow& A, const FBuzWeatherRow& B) { return A.Hour < B.Hour; });
	if (Keys.IsEmpty())
	{
		UE_LOG(LogBuzuliyet, Warning, TEXT("Weather table has no rows."));
		SetActorTickEnabled(false);
		return;
	}

	UVolumetricCloudComponent* CloudComponent = Clouds ? Clouds->FindComponentByClass<UVolumetricCloudComponent>() : nullptr;
	if (CloudComponent && CloudComponent->GetMaterial())
	{
		CloudMaterial = UMaterialInstanceDynamic::Create(CloudComponent->GetMaterial(), this);
		CloudComponent->SetMaterial(CloudMaterial);
	}

	if (HeightFog && HeightFog->GetComponent())
	{
		HeightFog->GetComponent()->SetFogMaxOpacity(1.f);
	}
}

FBuzWeatherRow ABuzWeatherActor::SampleTable(float Hour) const
{
	// Find the keyframe at or before the hour and the one after it; the table wraps around midnight.
	int32 NextIndex = 0;
	while (NextIndex < Keys.Num() && Keys[NextIndex].Hour <= Hour)
	{
		++NextIndex;
	}
	const int32 PrevIndex = (NextIndex - 1 + Keys.Num()) % Keys.Num();
	NextIndex %= Keys.Num();

	const FBuzWeatherRow& A = Keys[PrevIndex];
	const FBuzWeatherRow& B = Keys[NextIndex];
	float HourA = A.Hour;
	float HourB = B.Hour;
	float H = Hour;
	if (HourA > H)
	{
		HourA -= 24.f;
	}
	if (HourB <= HourA)
	{
		HourB += 24.f;
	}
	const float Alpha = HourB > HourA ? FMath::Clamp((H - HourA) / (HourB - HourA), 0.f, 1.f) : 0.f;

	FBuzWeatherRow Out;
	Out.Hour = Hour;
	Out.SunIntensity = FMath::Lerp(A.SunIntensity, B.SunIntensity, Alpha);
	Out.SunColor = FMath::Lerp(A.SunColor, B.SunColor, Alpha);
	Out.MoonIntensity = FMath::Lerp(A.MoonIntensity, B.MoonIntensity, Alpha);
	Out.MoonColor = FMath::Lerp(A.MoonColor, B.MoonColor, Alpha);
	Out.SkyLightIntensity = FMath::Lerp(A.SkyLightIntensity, B.SkyLightIntensity, Alpha);
	Out.FogDensity = FMath::Lerp(A.FogDensity, B.FogDensity, Alpha);
	Out.FogColor = FMath::Lerp(A.FogColor, B.FogColor, Alpha);
	Out.CloudCoverage = FMath::Lerp(A.CloudCoverage, B.CloudCoverage, Alpha);
	return Out;
}

void ABuzWeatherActor::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	const ABuzuliyetGameState* State = GetWorld()->GetGameState<ABuzuliyetGameState>();
	if (!State || !State->WeatherSettings)
	{
		return;
	}

	const float MidpointTarget = State->HasStoryFlag(BuzStory::Midpoint()) ? 1.f : 0.f;
	MidpointBlend = MidpointBlend < 0.f ? MidpointTarget
		: FMath::FInterpConstantTo(MidpointBlend, MidpointTarget, DeltaSeconds, 1.f / FMath::Max(State->WeatherSettings->MidpointBlendSeconds, 0.1f));

	ApplyLighting(*State, *State->WeatherSettings);
	UpdateSnow(*State, *State->WeatherSettings, DeltaSeconds);

	if (bShowDebug && GEngine)
	{
		const float Hour = State->GameTimeHours;
		GEngine->AddOnScreenDebugMessage(9200, 0.f, FColor::Yellow,
			FString::Printf(TEXT("Time %02d:%02d  %s  Storm %.2f  Warning %.2f  Next storm in %.0fs  TimeScale x%.1f%s"),
				FMath::FloorToInt(Hour), FMath::FloorToInt((Hour - FMath::FloorToInt(Hour)) * 60.f),
				State->bIsNight ? TEXT("NIGHT") : TEXT("DAY"), State->StormIntensity, State->StormWarning01,
				State->GetSecondsUntilNextStorm(), State->GetTimeScale(), State->IsWeatherPaused() ? TEXT("  [PAUSED]") : TEXT("")));
	}
}

void ABuzWeatherActor::ApplyLighting(const ABuzuliyetGameState& State, const UBuzWeatherSettings& Settings)
{
	const float Hour = State.GameTimeHours;
	const float Storm = State.StormIntensity;
	const FBuzWeatherRow Row = SampleTable(Hour);

	// Angle of the sun above the eastern horizon: 0 at sunrise, 180 at sunset, then the night half of the circle.
	const float DayLength = FMath::Max(Settings.DayEndHour - Settings.DayStartHour, 0.1f);
	float SunAngle;
	if (Hour >= Settings.DayStartHour && Hour < Settings.DayEndHour)
	{
		SunAngle = (Hour - Settings.DayStartHour) / DayLength * 180.f;
	}
	else
	{
		const float NightLength = FMath::Max(24.f - DayLength, 0.1f);
		const float SinceDusk = Hour >= Settings.DayEndHour ? Hour - Settings.DayEndHour : Hour + 24.f - Settings.DayEndHour;
		SunAngle = 180.f + SinceDusk / NightLength * 180.f;
	}

	const float LightScale = 1.f - Settings.StormLightReduction * Storm;
	const float Mid = FMath::Max(MidpointBlend, 0.f);

	if (SunLight && SunLight->GetLightComponent())
	{
		SunLight->SetActorRotation(FRotator(-SunAngle, Settings.SunYawDegrees, 0.f));
		SunLight->GetLightComponent()->SetIntensity(Row.SunIntensity * LightScale * FMath::Lerp(1.f, Settings.MidpointSunScale, Mid));
		SunLight->GetLightComponent()->SetLightColor((FLinearColor(Row.SunColor) * FMath::Lerp(FLinearColor::White, Settings.MidpointSunTint, Mid)));
	}
	if (MoonLight && MoonLight->GetLightComponent())
	{
		// The moon sits opposite the sun, so its light travels the opposite way.
		MoonLight->SetActorRotation(FRotator(SunAngle, Settings.SunYawDegrees + 180.f, 0.f));
		MoonLight->GetLightComponent()->SetIntensity(Row.MoonIntensity * LightScale);
		MoonLight->GetLightComponent()->SetLightColor((FLinearColor(Row.MoonColor) * FMath::Lerp(FLinearColor::White, Settings.MidpointSunTint, Mid)));
	}
	if (SkyLight && SkyLight->GetLightComponent())
	{
		SkyLight->GetLightComponent()->SetIntensity(Row.SkyLightIntensity * LightScale * FMath::Lerp(1.f, Settings.MidpointSkyScale, Mid));
	}

	if (HeightFog && HeightFog->GetComponent())
	{
		const float StormDensity = FogVisibilityFactor / FMath::Max(Settings.WhiteoutVisibilityCm, 1.f);
		UExponentialHeightFogComponent* Fog = HeightFog->GetComponent();
		Fog->SetFogDensity(FMath::Lerp(Row.FogDensity * FMath::Lerp(1.f, Settings.MidpointFogDensityScale, Mid), StormDensity, Storm));
		Fog->SetFogInscatteringColor(FMath::Lerp(Row.FogColor, Settings.StormFogColor, Storm) * FMath::Lerp(FLinearColor::White, Settings.MidpointFogTint, Mid));
		Fog->SetFogHeightFalloff(FMath::Lerp(CalmFogHeightFalloff, StormFogHeightFalloff, Storm));
	}

	if (CloudMaterial)
	{
		CloudMaterial->SetScalarParameterValue(CloudCoverageParameter, FMath::Lerp(Row.CloudCoverage, Settings.StormCloudCoverage, Storm));
	}
}

void ABuzWeatherActor::UpdateSnow(const ABuzuliyetGameState& State, const UBuzWeatherSettings& Settings, float DeltaSeconds)
{
	if (!SnowMesh || !SnowMaterial)
	{
		return;
	}
	const APlayerCameraManager* Camera = UGameplayStatics::GetPlayerCameraManager(this, 0);
	if (!Camera)
	{
		return;
	}

	if (!SnowComponent)
	{
		SnowComponent = NewObject<UStaticMeshComponent>(this, TEXT("SnowVolume"));
		SnowComponent->SetStaticMesh(SnowMesh);
		SnowMID = UMaterialInstanceDynamic::Create(SnowMaterial, this);
		SnowComponent->SetMaterial(0, SnowMID);
		SnowComponent->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		SnowComponent->SetCastShadow(false);
		SnowComponent->SetMobility(EComponentMobility::Movable);
		// The cards are moved by the material; the mesh's own bounds are tiny, so keep it from being culled.
		SnowComponent->SetBoundsScale(100.f);
		SnowComponent->SetupAttachment(GetRootComponent());
		SnowComponent->SetUsingAbsoluteLocation(true);
		SnowComponent->RegisterComponent();
	}

	// The material wraps the flakes around the camera; the component only follows it so its bounds stay on screen.
	const FVector CameraLocation = Camera->GetCameraLocation();
	SnowComponent->SetWorldLocation(CameraLocation);

	const bool bIndoors = ABuzIndoorVolume::IsPointSheltered(GetWorld(), CameraLocation, true);
	const float FadeRate = Settings.SnowIndoorFadeSeconds > KINDA_SMALL_NUMBER ? DeltaSeconds / Settings.SnowIndoorFadeSeconds : 1.f;
	SnowOutdoor = FMath::Clamp(SnowOutdoor + (bIndoors ? -FadeRate : FadeRate), 0.f, 1.f);

	const float Storm = State.StormIntensity;
	const FVector Drift = Settings.WindDirection.GetSafeNormal2D() * FMath::Lerp(Settings.CalmSnowDrift, Settings.StormSnowDrift, Storm);
	SnowMID->SetScalarParameterValue(TEXT("Density"), FMath::Lerp(Settings.CalmSnowDensity, Settings.StormSnowDensity, Storm) * SnowOutdoor);
	SnowMID->SetScalarParameterValue(TEXT("FallSpeed"), Settings.SnowFallSpeed);
	SnowMID->SetScalarParameterValue(TEXT("FlakeSize"), Settings.SnowFlakeSize);
	SnowMID->SetVectorParameterValue(TEXT("Drift"), FLinearColor(Drift.X, Drift.Y, 0.f, 0.f));
	SnowComponent->SetVisibility(SnowOutdoor > 0.f);
}
