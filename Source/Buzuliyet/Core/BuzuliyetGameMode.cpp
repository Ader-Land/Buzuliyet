#include "Core/BuzuliyetGameMode.h"

#include "Core/BuzuliyetCharacter.h"
#include "Core/BuzuliyetPlayerController.h"

ABuzuliyetGameMode::ABuzuliyetGameMode()
{
	DefaultPawnClass = ABuzuliyetCharacter::StaticClass();
	PlayerControllerClass = ABuzuliyetPlayerController::StaticClass();
}
