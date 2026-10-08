#include "Core/BuzuliyetGameMode.h"

#include "Core/BuzuliyetCharacter.h"
#include "Core/BuzuliyetGameState.h"
#include "Core/BuzuliyetPlayerController.h"

ABuzuliyetGameMode::ABuzuliyetGameMode()
{
	DefaultPawnClass = ABuzuliyetCharacter::StaticClass();
	GameStateClass = ABuzuliyetGameState::StaticClass();
	PlayerControllerClass = ABuzuliyetPlayerController::StaticClass();
}
