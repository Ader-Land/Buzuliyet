#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BuzInteriorFill.generated.h"

class ABuzWeatherActor;
class UPointLightComponent;

/**
 * A faint, shadowless fill light for a room (the bounce that daylight through the windows would leave in the corners).
 * It follows the weather actor's sun: full strength at midday, dimmer in a storm and off at night, so the interior is lit
 * by the outside and by the stove, never by an invisible lamp. Strength is data on the actor (adjust on the target PC).
 */
UCLASS()
class BUZULIYET_API ABuzInteriorFill : public AActor
{
	GENERATED_BODY()

public:
	ABuzInteriorFill();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void OnConstruction(const FTransform& Transform) override;

	/** Light strength (lumens) with the sun at FullDaySunIntensity. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fill", meta = (ClampMin = "0.0"))
	float DayIntensity = 150.f;

	/** The sun intensity that counts as full daylight (the brightest row of the weather table). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fill", meta = (ClampMin = "0.01"))
	float FullDaySunIntensity = 11.f;

	/** Strength (lumens) at night, when only the moon is up; keep 0 so dark rooms stay dark. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fill", meta = (ClampMin = "0.0"))
	float NightIntensity = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fill")
	FLinearColor FillColor = FLinearColor(0.72f, 0.82f, 1.f);

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fill", meta = (ClampMin = "50.0"))
	float Radius = 600.f;

	/** Story flag that switches the room's lamps on (the hospital while the generator runs); empty means none. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fill|Power")
	FName PowerFlag;

	/** Strength (lumens) while the flag is set; the light never drops below it, day or night. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fill|Power", meta = (ClampMin = "0.0"))
	float PoweredIntensity = 600.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fill|Power")
	FLinearColor PoweredColor = FLinearColor(1.f, 0.88f, 0.7f);

private:
	void Refresh();

	UPROPERTY(VisibleAnywhere, Category = "Fill")
	TObjectPtr<UPointLightComponent> Light;

	UPROPERTY(Transient)
	TObjectPtr<ABuzWeatherActor> Weather;
};
