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
	/** The hospital's generator runs (fuse fitted, switch on, started): power for the doors and the charger, heat for the building. */
	inline FName GeneratorOn() { return FName(TEXT("GeneratorOn")); }
	/** The battery has been charged at the hospital's charger. */
	inline FName BatteryCharged() { return FName(TEXT("BatteryCharged")); }
	/** The ice-breaker blade has been assembled at the workshop bench. */
	inline FName BladeAssembled() { return FName(TEXT("BladeAssembled")); }
	/** The workshop's main garage door has been chained open from inside. */
	inline FName GarageOpen() { return FName(TEXT("GarageOpen")); }
	/** All three parts are fitted to the vehicle: the game is ready for the finale. */
	inline FName VehicleReady() { return FName(TEXT("VehicleReady")); }
	/** The ice at the exit has been broken: the way out is open (set by the finale in Phase 8; plays radio broadcast 6). */
	inline FName ExitOpen() { return FName(TEXT("ExitOpen")); }
	/** The opening cinematic has played to its end (a new game starts with it). */
	inline FName OpeningSeen() { return FName(TEXT("OpeningSeen")); }
	/** The finale and the epilogue have been watched: the game is complete. */
	inline FName FinaleSeen() { return FName(TEXT("FinaleSeen")); }
}
