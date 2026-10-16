#include "Weather/BuzWeatherActor.h"

#include "Buzuliyet.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/VolumetricCloudComponent.h"
#include "Core/BuzuliyetGameState.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/SkyLight.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "NiagaraComponent.h"
#include "NiagaraFunctionLibrary.h"
#include "NiagaraSystem.h"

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

	ApplyLighting(*State, *State->WeatherSettings);
	UpdateSnow(*State, *State->WeatherSettings);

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

	if (SunLight && SunLight->GetLightComponent())
	{
		SunLight->SetActorRotation(FRotator(-SunAngle, Settings.SunYawDegrees, 0.f));
		SunLight->GetLightComponent()->SetIntensity(Row.SunIntensity * LightScale);
		SunLight->GetLightComponent()->SetLightColor(Row.SunColor);
	}
	if (MoonLight && MoonLight->GetLightComponent())
	{
		// The moon sits opposite the sun, so its light travels the opposite way.
		MoonLight->SetActorRotation(FRotator(SunAngle, Settings.SunYawDegrees + 180.f, 0.f));
		MoonLight->GetLightComponent()->SetIntensity(Row.MoonIntensity * LightScale);
		MoonLight->GetLightComponent()->SetLightColor(Row.MoonColor);
	}
	if (SkyLight && SkyLight->GetLightComponent())
	{
		SkyLight->GetLightComponent()->SetIntensity(Row.SkyLightIntensity * LightScale);
	}

	if (HeightFog && HeightFog->GetComponent())
	{
		const float StormDensity = FogVisibilityFactor / FMath::Max(Settings.WhiteoutVisibilityCm, 1.f);
		UExponentialHeightFogComponent* Fog = HeightFog->GetComponent();
		Fog->SetFogDensity(FMath::Lerp(Row.FogDensity, StormDensity, Storm));
		Fog->SetFogInscatteringColor(FMath::Lerp(Row.FogColor, Settings.StormFogColor, Storm));
		Fog->SetFogHeightFalloff(FMath::Lerp(CalmFogHeightFalloff, StormFogHeightFalloff, Storm));
	}

	if (CloudMaterial)
	{
		CloudMaterial->SetScalarParameterValue(CloudCoverageParameter, FMath::Lerp(Row.CloudCoverage, Settings.StormCloudCoverage, Storm));
	}
}

void ABuzWeatherActor::UpdateSnow(const ABuzuliyetGameState& State, const UBuzWeatherSettings& Settings)
{
	if (!SnowSystem)
	{
		return;
	}
	const APawn* Pawn = UGameplayStatics::GetPlayerPawn(this, 0);
	if (!Pawn)
	{
		return;
	}

	const FVector Where = Pawn->GetActorLocation() + SnowOffset;
	if (!SnowComponent)
	{
		SnowComponent = UNiagaraFunctionLibrary::SpawnSystemAtLocation(GetWorld(), SnowSystem, Where, FRotator::ZeroRotator,
			FVector::OneVector, /*bAutoDestroy*/ false, /*bAutoActivate*/ true);
	}
	if (!SnowComponent)
	{
		return;
	}

	SnowComponent->SetWorldLocation(Where);
	const float Storm = State.StormIntensity;
	SnowComponent->SetVariableFloat(TEXT("SpawnRate"), FMath::Lerp(Settings.CalmSnowSpawnRate, Settings.StormSnowSpawnRate, Storm));
	// Light drift when calm; the storm blows the flakes along the wind.
	SnowComponent->SetVariableVec3(TEXT("WindVelocity"), Settings.WindDirection.GetSafeNormal() * FMath::Lerp(30.f, 900.f, Storm));
}
