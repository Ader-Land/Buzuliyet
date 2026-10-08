#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "BuzuliyetPlayerController.generated.h"

UCLASS()
class BUZULIYET_API ABuzuliyetPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	/** Toggle the on-screen survival debug readout. */
	UFUNCTION(Exec)
	void BuzDebug();

	/** BuzClothing 0.64 : set clothing protection (0-1) for testing. */
	UFUNCTION(Exec)
	void BuzClothing(float Protection01);

	/** BuzNight 1 / BuzNight 0 */
	UFUNCTION(Exec)
	void BuzNight(int32 bNight);

	/** BuzStorm 0.0 - 1.0 */
	UFUNCTION(Exec)
	void BuzStorm(float Intensity01);

	/** BuzMeter Heat|Hunger|Thirst|Fatigue 0-100 */
	UFUNCTION(Exec)
	void BuzMeter(const FString& MeterName, float Value);

	/** BuzSimSpeed 5 : run the survival simulation faster for testing. */
	UFUNCTION(Exec)
	void BuzSimSpeed(float Speed);

	/** BuzFire 1/0 : pretend to stand next to a fire. */
	UFUNCTION(Exec)
	void BuzFire(int32 bOn);

	/** BuzSave : write the save slot now. */
	UFUNCTION(Exec)
	void BuzSave();

	/** BuzLoad : restore the save slot now. */
	UFUNCTION(Exec)
	void BuzLoad();

private:
	class UBuzVitalsComponent* GetVitals() const;
	int32 FakeFireOverlaps = 0;
};
