#pragma once

#include "CoreMinimal.h"

/**
 * Names of the story flags kept by ABuzuliyetGameState (the single source of story progress). Functions, not static FNames, so no
 * name is constructed during static initialisation.
 */
namespace BuzStory
{
	/** The market shutter has been lifted. */
	inline FName MarketOpened() { return FName(TEXT("MarketOpened")); }
	/** The family house door has thawed and opened. */
	inline FName FamilyDoorOpen() { return FName(TEXT("FamilyDoorOpen")); }
	/** The parents' voice message has been played to the end. */
	inline FName MessageHeard() { return FName(TEXT("MessageHeard")); }
	/** The turning point: the player left the empty family house after hearing the message. */
	inline FName Midpoint() { return FName(TEXT("Midpoint")); }
	/** The father's pickaxe has been taken. */
	inline FName PickaxeTaken() { return FName(TEXT("PickaxeTaken")); }
	/** The ice heap on the workshop road has been cleared. */
	inline FName WorkshopRoadOpen() { return FName(TEXT("WorkshopRoadOpen")); }
}
