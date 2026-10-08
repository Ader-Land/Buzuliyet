#include "Core/BuzuliyetGameState.h"

void ABuzuliyetGameState::AdvanceGameTime(float Hours)
{
	GameTimeHours = FMath::Fmod(GameTimeHours + Hours, 24.f);
	if (GameTimeHours < 0.f)
	{
		GameTimeHours += 24.f;
	}
}
