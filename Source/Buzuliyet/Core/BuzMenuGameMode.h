#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "BuzMenuGameMode.generated.h"

class ACameraActor;
class UBuzMenuWidget;

/** L_MainMenu: no pawn, the town (streamed in) seen through a slowly drifting camera, the title menu on top. */
UCLASS()
class BUZULIYET_API ABuzMenuGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	ABuzMenuGameMode();
};

UCLASS()
class BUZULIYET_API ABuzMenuPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	ABuzMenuPlayerController();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	/** Hour the town is shown at behind the menu (dusk). */
	UPROPERTY(EditDefaultsOnly, Category = "Menu")
	float MenuHour = 20.2f;

	/** Degrees the camera drifts left and right. */
	UPROPERTY(EditDefaultsOnly, Category = "Menu")
	float DriftDegrees = 3.f;

private:
	UPROPERTY(Transient) TObjectPtr<ACameraActor> MenuCamera;
	UPROPERTY(Transient) TObjectPtr<UBuzMenuWidget> Menu;
	FRotator BaseRotation = FRotator::ZeroRotator;
	float Clock = 0.f;
};
