#include "World/BuzInteriorFill.h"

#include "Components/PointLightComponent.h"
#include "Core/BuzuliyetGameState.h"
#include "Engine/DirectionalLight.h"
#include "Components/DirectionalLightComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Weather/BuzWeatherActor.h"

ABuzInteriorFill::ABuzInteriorFill()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickInterval = 0.25f;

	Light = CreateDefaultSubobject<UPointLightComponent>(TEXT("Light"));
	RootComponent = Light;
	Light->SetMobility(EComponentMobility::Movable);
	Light->SetCastShadows(false);
	Light->SetIntensityUnits(ELightUnits::Lumens);
	Light->SetSourceRadius(40.f);
}

void ABuzInteriorFill::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Light->SetLightColor(FillColor);
	Light->SetAttenuationRadius(Radius);
	Light->SetIntensity(DayIntensity);
}

void ABuzInteriorFill::BeginPlay()
{
	Super::BeginPlay();
	Weather = Cast<ABuzWeatherActor>(UGameplayStatics::GetActorOfClass(this, ABuzWeatherActor::StaticClass()));
	Refresh();
}

void ABuzInteriorFill::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Refresh();
}

void ABuzInteriorFill::Refresh()
{
	// the weather actor already writes sun strength from the hour table and the storm: read it, keep no clock of our own
	float Daylight = 0.f;
	if (Weather && Weather->SunLight && Weather->SunLight->GetLightComponent())
	{
		Daylight = FMath::Clamp(Weather->SunLight->GetLightComponent()->Intensity / FMath::Max(FullDaySunIntensity, 0.01f), 0.f, 1.f);
	}
	float Intensity = FMath::Lerp(NightIntensity, DayIntensity, Daylight);
	FLinearColor Colour = FillColor;
	if (!PowerFlag.IsNone())
	{
		const ABuzuliyetGameState* GameState = GetWorld() ? GetWorld()->GetGameState<ABuzuliyetGameState>() : nullptr;
		if (GameState && GameState->HasStoryFlag(PowerFlag))
		{
			// the lamps are on: warm electric light on top of whatever daylight is left
			Intensity = FMath::Max(Intensity, PoweredIntensity);
			Colour = PoweredColor;
		}
	}
	Light->SetLightColor(Colour);
	Light->SetAttenuationRadius(Radius);
	Light->SetIntensity(Intensity);
}
