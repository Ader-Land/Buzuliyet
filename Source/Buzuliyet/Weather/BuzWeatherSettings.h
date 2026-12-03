#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "Engine/DataTable.h"
#include "BuzWeatherSettings.generated.h"

/**
 * One keyframe of the daily lighting table (DT_Weather). Rows are interpolated by Hour; the table wraps at 24.
 * Storm blending is not stored here: it is applied on top by ABuzWeatherActor using UBuzWeatherSettings.
 */
USTRUCT(BlueprintType)
struct FBuzWeatherRow : public FTableRowBase
{
	GENERATED_BODY()

	/** In-game hour, 0-24. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float Hour = 12.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float SunIntensity = 8.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FLinearColor SunColor = FLinearColor::White;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float MoonIntensity = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FLinearColor MoonColor = FLinearColor(0.55f, 0.65f, 1.f);

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float SkyLightIntensity = 1.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float FogDensity = 0.02f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FLinearColor FogColor = FLinearColor(0.45f, 0.55f, 0.7f);

	/** 0 = clear, 1 = overcast. Drives the cloud material parameter. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float CloudCoverage = 0.5f;
};

/**
 * Tunable time and weather numbers. Defaults mirror the GDD "Sayisal baslangic degerleri" table.
 * Edit DA_WeatherSettings, never hard-code these values elsewhere.
 */
UCLASS(BlueprintType)
class BUZULIYET_API UBuzWeatherSettings : public UDataAsset
{
	GENERATED_BODY()

public:
	// ---- Clock (GDD: 20 minute cycle, about 13 minutes of day and 7 of night, game starts in the morning)
	/** Real seconds for one full 24 hour cycle. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Clock", meta = (ClampMin = "10.0"))
	float DayLengthSeconds = 1200.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Clock", meta = (ClampMin = "0.0", ClampMax = "24.0"))
	float StartHour = 7.f;

	/** Night ends and day begins at this hour. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Clock", meta = (ClampMin = "0.0", ClampMax = "24.0"))
	float DayStartHour = 6.f;

	/** Day ends and night begins at this hour (GDD: about 13 of 20 minutes are day, so 21.6). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Clock", meta = (ClampMin = "0.0", ClampMax = "24.0"))
	float DayEndHour = 21.6f;

	/** Heading of the sun's light in degrees; 180 makes the sun rise in the east (+X) and set in the west. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Clock")
	float SunYawDegrees = 180.f;

	/** Daily lighting keyframes (row struct FBuzWeatherRow). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Clock")
	TObjectPtr<UDataTable> WeatherTable;

	// ---- Storm schedule (playtime seconds; the clock stops while sleeping)
	/** GDD: the first storm arrives about 15 minutes into the game. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Storm", meta = (ClampMin = "0.0"))
	float FirstStormSeconds = 900.f;

	/** Seconds between the starts of two storms (GDD: about 12 minutes). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Storm", meta = (ClampMin = "1.0"))
	float StormIntervalSeconds = 720.f;

	/** GDD: a storm lasts 2 minutes, including the ramp up and the fade out. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Storm", meta = (ClampMin = "1.0"))
	float StormDurationSeconds = 120.f;

	/** GDD: wind and radio warn 30 seconds before the storm. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Storm", meta = (ClampMin = "0.0"))
	float StormWarningSeconds = 30.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Storm", meta = (ClampMin = "0.1"))
	float StormRampUpSeconds = 20.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Storm", meta = (ClampMin = "0.1"))
	float StormRampDownSeconds = 15.f;

	// ---- Storm effects (all scaled by the single storm intensity, 0-1)
	/** Fully blown storm: visibility in centimeters (GDD: about 8 m). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Storm Effects", meta = (ClampMin = "100.0"))
	float WhiteoutVisibilityCm = 800.f;

	/** Walking speed factor outdoors at full storm (GDD: 30 percent slowdown). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Storm Effects", meta = (ClampMin = "0.1", ClampMax = "1.0"))
	float StormWalkSpeedMultiplier = 0.7f;

	/** Wind push as a fraction of max walking speed at full storm. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Storm Effects", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float StormWindPushFraction = 0.15f;

	/** Direction the wind blows toward (GDD: west to east; +X is east). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Storm Effects")
	FVector WindDirection = FVector(1.f, 0.f, 0.f);

	/** Radio volume reduction at full storm (GDD: about 60 percent). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Storm Effects", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float StormRadioVolumeReduction = 0.6f;

	/** Footstep volume reduction at full storm. Placeholder until the audio phase tunes it. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Storm Effects", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float StormFootstepVolumeReduction = 0.7f;

	/** Fires that are not in a closed room go out once the storm intensity reaches this value. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Storm Effects", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float OpenFireExtinguishThreshold = 0.3f;

	/** Sun and sky light are scaled down by this fraction at full storm. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Storm Effects", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float StormLightReduction = 0.6f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Storm Effects")
	FLinearColor StormFogColor = FLinearColor(0.72f, 0.76f, 0.82f);

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Storm Effects", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float StormCloudCoverage = 1.f;

	// ---- Snow (material-driven flake volume around the camera, see ABuzWeatherActor)
	/** Share of the flakes that are drawn (0-1) when calm and at full storm. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Snow", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float CalmSnowDensity = 0.35f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Snow", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float StormSnowDensity = 1.f;

	/** Falling speed in cm/s (real snow falls at roughly 1 m/s). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Snow", meta = (ClampMin = "0.0"))
	float SnowFallSpeed = 90.f;

	/** Sideways drift along the wind direction in cm/s, calm and at full storm. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Snow", meta = (ClampMin = "0.0"))
	float CalmSnowDrift = 40.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Snow", meta = (ClampMin = "0.0"))
	float StormSnowDrift = 900.f;

	/** Flake diameter in cm. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Snow", meta = (ClampMin = "0.1"))
	float SnowFlakeSize = 2.f;

	/** Seconds to fade the snow out when the camera goes indoors (and back in outside). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Snow", meta = (ClampMin = "0.0"))
	float SnowIndoorFadeSeconds = 0.6f;

	// ---- the midpoint (GDD "Orta noktanin oynanisa etkisi"): once the Midpoint story flag is set the light and air turn colder and dimmer
	/** Multiplies the sun and moon colour after the midpoint (cooler). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Midpoint")
	FLinearColor MidpointSunTint = FLinearColor(0.86f, 0.92f, 1.f);

	/** Multiplies the sun intensity after the midpoint. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Midpoint", meta = (ClampMin = "0.0", ClampMax = "1.5"))
	float MidpointSunScale = 0.85f;

	/** Multiplies the sky light intensity after the midpoint. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Midpoint", meta = (ClampMin = "0.0", ClampMax = "1.5"))
	float MidpointSkyScale = 0.9f;

	/** Multiplies the fog colour and density after the midpoint (colder, a little thicker). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Midpoint")
	FLinearColor MidpointFogTint = FLinearColor(0.88f, 0.94f, 1.f);

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Midpoint", meta = (ClampMin = "0.5", ClampMax = "2.0"))
	float MidpointFogDensityScale = 1.15f;

	/** Seconds the tone takes to turn once the flag is set. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Midpoint", meta = (ClampMin = "0.1"))
	float MidpointBlendSeconds = 12.f;

	// ---- the sunny town (Phase 8: the opening's first act and the epilogue's "before" shots; ABuzWeatherActor::SunnyBlend 0-1 blends towards these)
	/** Multiplies the sun colour of the hour (a warm summer afternoon). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sunny")
	FLinearColor SunnySunTint = FLinearColor(1.f, 0.94f, 0.82f);

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sunny", meta = (ClampMin = "0.0", ClampMax = "3.0"))
	float SunnySunScale = 1.1f;

	/** Bare ground bounces less light than snow, so the sky fills a little more. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sunny", meta = (ClampMin = "0.0", ClampMax = "3.0"))
	float SunnySkyScale = 1.15f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sunny", meta = (ClampMin = "0.0", ClampMax = "2.0"))
	float SunnyFogDensityScale = 0.55f;

	/** Fog colour of a clear summer haze (replaces the hour's colour). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sunny")
	FLinearColor SunnyFogColor = FLinearColor(0.62f, 0.7f, 0.82f);

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sunny", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float SunnyCloudCoverage = 0.25f;

	/** Actors and components tagged WinterOnly (snow banks, icicles, ice on doors, prints in the snow) vanish once the blend passes this,
	 *  and SummerOnly ones (the plane trees' leaves) appear. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Sunny", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float WinterOnlyHideAbove = 0.35f;
};
