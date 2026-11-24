#include "Core/BuzMenuGameMode.h"

#include "Camera/CameraActor.h"
#include "Core/BuzuliyetGameState.h"
#include "EngineUtils.h"
#include "UI/BuzMenuWidget.h"
#include "UI/BuzUIStyle.h"

ABuzMenuGameMode::ABuzMenuGameMode()
{
	DefaultPawnClass = nullptr;
	PlayerControllerClass = ABuzMenuPlayerController::StaticClass();
	// the town's weather actor reads the clock from this game state
	GameStateClass = ABuzuliyetGameState::StaticClass();
}

ABuzMenuPlayerController::ABuzMenuPlayerController()
{
	PrimaryActorTick.bCanEverTick = true;
	bShowMouseCursor = true;
}

void ABuzMenuPlayerController::BeginPlay()
{
	Super::BeginPlay();

	for (TActorIterator<ACameraActor> It(GetWorld()); It; ++It)
	{
		if (It->ActorHasTag(TEXT("MenuCamera")))
		{
			MenuCamera = *It;
			BaseRotation = MenuCamera->GetActorRotation();
			SetViewTarget(MenuCamera);
			break;
		}
	}
	if (ABuzuliyetGameState* GS = GetWorld()->GetGameState<ABuzuliyetGameState>())
	{
		GS->GameTimeHours = MenuHour;
	}

	UClass* MenuClass = UBuzUIStyle::Get()->MainMenuClass.LoadSynchronous();
	if (MenuClass && IsLocalController())
	{
		Menu = CreateWidget<UBuzMenuWidget>(this, MenuClass);
		if (Menu)
		{
			Menu->AddToViewport(10);
			FInputModeUIOnly Mode;
			Mode.SetWidgetToFocus(Menu->TakeWidget());
			SetInputMode(Mode);
		}
	}
}

void ABuzMenuPlayerController::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Clock += DeltaSeconds;
	if (MenuCamera)
	{
		// a slow breathing drift so the frozen town never feels like a still image
		MenuCamera->SetActorRotation(BaseRotation + FRotator(FMath::Sin(Clock * 0.11f) * DriftDegrees * 0.25f, FMath::Sin(Clock * 0.07f) * DriftDegrees, 0.f));
	}
}
