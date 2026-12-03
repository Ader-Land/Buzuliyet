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
class UMaterialInterface;
class UStaticMesh;
class UStaticMeshComponent;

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

	/**
	 * Falling snow: one mesh of small cards (SM_SnowVolume) whose material (M_Snowfall) turns them to the camera, lets them
	 * fall and drift, and wraps them in a box around the camera, so the flakes stay put in the world while the player
	 * walks. Density and drift follow the storm; it fades out indoors. (The old Niagara emitter piled every flake into
	 * one spot.)
	 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Snow")
	TObjectPtr<UStaticMesh> SnowMesh;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Snow")
	TObjectPtr<UMaterialInterface> SnowMaterial;

	/** Fog density is derived as this factor divided by the storm visibility in cm (calibrated in the editor). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weather", meta = (ClampMin = "1.0"))
	float FogVisibilityFactor = 3000.f;

	/** Height falloff while stormy, so the whiteout reaches the ground and the head alike. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weather", meta = (ClampMin = "0.0"))
	float StormFogHeightFalloff = 0.02f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weather", meta = (ClampMin = "0.0"))
	float CalmFogHeightFalloff = 0.2f;

	// ---- presentation for the cinematics (keyed by Sequencer; play never touches these and the director resets them when a film ends)

	/**
	 * 0 = the frozen town of the game, 1 = the sunny town before the cold. Drives MPC_World SnowAmount/FrozenAmount (every surface material
	 * melts its snow), the falling snow, the light, fog and clouds (DA_WeatherSettings "Sunny") and hides everything tagged WinterOnly.
	 * Animating it from 1 to 0 is the cold spreading over the town (opening act 2, the epilogue's same-frame turns).
	 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Interp, Category = "Presentation", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float SunnyBlend = 0.f;

	/** Hour of day the sun and sky show instead of the game clock; negative follows the clock (the clock itself is not changed). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Interp, Category = "Presentation")
	float PresentationHour = -1.f;

	/**
	 * A storm for the eye only (0-1): the sky darkens, clouds close in and the snow thickens as in a storm, with a much lighter fog, while
	 * play (heat, wind push, radio) keeps reading the real storm intensity. The opening's "the sky darkens".
	 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Interp, Category = "Presentation", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float PresentationStorm = 0.f;

	/** Back to the game's own look (no sunny blend, the real clock). */
	UFUNCTION(BlueprintCallable, Category = "Presentation")
	void ResetPresentation();

	/** Tag that marks winter-only actors and components. */
	static const FName WinterOnlyTag;

	/** Tag of actors that exist only in the sunny town (saved hidden in game; shown while the blend is past the threshold). */
	static const FName SummerOnlyTag;

	static ABuzWeatherActor* Find(const UObject* WorldContext);

	/** MPC_World (SnowAmount, FrozenAmount); loaded by path when not set. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Presentation")
	TObjectPtr<class UMaterialParameterCollection> WorldParameters;

protected:
	virtual void BeginPlay() override;

private:
	FBuzWeatherRow SampleTable(float Hour) const;
	void ApplyLighting(const class ABuzuliyetGameState& State, const UBuzWeatherSettings& Settings);
	void UpdateSnow(const class ABuzuliyetGameState& State, const UBuzWeatherSettings& Settings, float DeltaSeconds);

	/** Table rows sorted by hour. */
	TArray<FBuzWeatherRow> Keys;

	UPROPERTY(Transient)
	TObjectPtr<UStaticMeshComponent> SnowComponent;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> SnowMID;

	/** 0 indoors, 1 outside; eased so walking through a door does not pop. */
	float SnowOutdoor = 1.f;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> CloudMaterial;

	/** 0 before the midpoint, 1 after; eased towards the story flag so the tone turns instead of popping (starts at the flag on load). */
	float MidpointBlend = -1.f;

	bool bShowDebug = false;

	void ApplyPresentation(const UBuzWeatherSettings& Settings);

	/** Last values written to the MPC (negative: never written). */
	float AppliedSnow = -1.f;
	bool bWinterHidden = false;

	struct FHiddenActor
	{
		TWeakObjectPtr<AActor> Actor;
		bool bWasHidden = false;
	};
	struct FHiddenComponent
	{
		TWeakObjectPtr<USceneComponent> Component;
		bool bWasVisible = true;
	};
	/** What was hidden for the sunny look and how it looked before, so the winter state (a smashed shutter's ice, an opened door) comes back as it was. */
	TArray<FHiddenActor> HiddenActors;
	TArray<FHiddenComponent> HiddenComponents;
};
