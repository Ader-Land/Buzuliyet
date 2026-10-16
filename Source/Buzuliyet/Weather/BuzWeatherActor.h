#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Weather/BuzWeatherSettings.h"
#include "BuzWeatherActor.generated.h"

class ADirectionalLight;
class AExponentialHeightFog;
class ASkyLight;
class AVolumetricCloud;
class UMaterialInstanceDynamic;
class UNiagaraComponent;
class UNiagaraSystem;

/**
 * Applies the world clock and the storm intensity from the game state to the level's sun, moon, sky light,
 * fog, clouds and the snow particles around the player. It never owns weather state, it only presents it.
 */
UCLASS()
class BUZULIYET_API ABuzWeatherActor : public AActor
{
	GENERATED_BODY()

public:
	ABuzWeatherActor();

	virtual void Tick(float DeltaSeconds) override;

	/** Toggles an on-screen readout of time and storm state. */
	void ToggleDebug() { bShowDebug = !bShowDebug; }

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weather")
	TObjectPtr<ADirectionalLight> SunLight;

	/** Second atmosphere light; also the only night light source besides the sky. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weather")
	TObjectPtr<ADirectionalLight> MoonLight;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weather")
	TObjectPtr<ASkyLight> SkyLight;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weather")
	TObjectPtr<AExponentialHeightFog> HeightFog;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weather")
	TObjectPtr<AVolumetricCloud> Clouds;

	/** Scalar parameter on the cloud material that sets the cloud coverage. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weather")
	FName CloudCoverageParameter = TEXT("Coverage");

	/** Falling snow around the player; spawn rate and wind follow the storm. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Snow")
	TObjectPtr<UNiagaraSystem> SnowSystem;

	/** Where the snow emitter sits relative to the player (above the head). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Snow")
	FVector SnowOffset = FVector(0.f, 0.f, 400.f);

	/** Fog density is derived as this factor divided by the storm visibility in cm (calibrated in the editor). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weather", meta = (ClampMin = "1.0"))
	float FogVisibilityFactor = 3000.f;

	/** Height falloff while stormy, so the whiteout reaches the ground and the head alike. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weather", meta = (ClampMin = "0.0"))
	float StormFogHeightFalloff = 0.02f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weather", meta = (ClampMin = "0.0"))
	float CalmFogHeightFalloff = 0.2f;

protected:
	virtual void BeginPlay() override;

private:
	FBuzWeatherRow SampleTable(float Hour) const;
	void ApplyLighting(const class ABuzuliyetGameState& State, const UBuzWeatherSettings& Settings);
	void UpdateSnow(const class ABuzuliyetGameState& State, const UBuzWeatherSettings& Settings);

	/** Table rows sorted by hour. */
	TArray<FBuzWeatherRow> Keys;

	UPROPERTY(Transient)
	TObjectPtr<UNiagaraComponent> SnowComponent;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> CloudMaterial;

	bool bShowDebug = false;
};
