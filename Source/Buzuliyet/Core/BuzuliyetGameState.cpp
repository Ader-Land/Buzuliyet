#include "Core/BuzuliyetGameState.h"

#include "Weather/BuzWeatherSettings.h"

ABuzuliyetGameState::ABuzuliyetGameState()
{
	PrimaryActorTick.bCanEverTick = true;
}

void ABuzuliyetGameState::PostInitializeComponents()
{
	Super::PostInitializeComponents();

	// Runs before any actor's BeginPlay, so the first checkpoint already sees the real start state.
	if (WeatherSettings)
	{
		GameTimeHours = WeatherSettings->StartHour;
		NextStormStartSeconds = WeatherSettings->FirstStormSeconds;
	}
	StormClockSeconds = 0.f;
	UpdateDerivedState();
}

void ABuzuliyetGameState::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (!WeatherSettings)
	{
		return;
	}

	if (!bWeatherPaused)
	{
		const float Delta = DeltaSeconds * TimeScale;
		GameTimeHours = FMath::Fmod(GameTimeHours + Delta * 24.f / WeatherSettings->DayLengthSeconds, 24.f);
		StormClockSeconds += Delta;

		// After a storm ends, schedule the next start one interval after the previous start. The interval is
		// kept long enough that a warning never overlaps the previous storm.
		const float MinInterval = WeatherSettings->StormDurationSeconds + WeatherSettings->StormWarningSeconds;
		const float Interval = FMath::Max(WeatherSettings->StormIntervalSeconds, MinInterval);
		while (StormClockSeconds >= NextStormStartSeconds + WeatherSettings->StormDurationSeconds)
		{
			NextStormStartSeconds += Interval;
		}
	}

	UpdateDerivedState();
}

void ABuzuliyetGameState::UpdateDerivedState()
{
	if (!WeatherSettings)
	{
		return;
	}

	bIsNight = GameTimeHours < WeatherSettings->DayStartHour || GameTimeHours >= WeatherSettings->DayEndHour;

	if (StormOverride >= 0.f)
	{
		StormIntensity = StormOverride;
		StormWarning01 = 0.f;
		return;
	}

	const float SinceStart = StormClockSeconds - NextStormStartSeconds;
	StormIntensity = 0.f;
	StormWarning01 = 0.f;
	if (SinceStart < -WeatherSettings->StormWarningSeconds)
	{
		return;
	}
	if (SinceStart < 0.f)
	{
		StormWarning01 = 1.f - (-SinceStart / FMath::Max(WeatherSettings->StormWarningSeconds, 0.01f));
		return;
	}
	if (SinceStart < WeatherSettings->StormDurationSeconds)
	{
		const float Rise = SinceStart / WeatherSettings->StormRampUpSeconds;
		const float Fall = (WeatherSettings->StormDurationSeconds - SinceStart) / WeatherSettings->StormRampDownSeconds;
		StormIntensity = FMath::SmoothStep(0.f, 1.f, FMath::Clamp(FMath::Min(Rise, Fall), 0.f, 1.f));
	}
}

void ABuzuliyetGameState::AdvanceGameTime(float Hours)
{
	GameTimeHours = FMath::Fmod(GameTimeHours + Hours, 24.f);
	if (GameTimeHours < 0.f)
	{
		GameTimeHours += 24.f;
	}
	UpdateDerivedState();
}

void ABuzuliyetGameState::SetGameTime(float Hours)
{
	GameTimeHours = FMath::Fmod(FMath::Max(Hours, 0.f), 24.f);
	UpdateDerivedState();
}

void ABuzuliyetGameState::ForceStormStart()
{
	StormOverride = -1.f;
	NextStormStartSeconds = StormClockSeconds;
	UpdateDerivedState();
}

void ABuzuliyetGameState::ForceStormEnd()
{
	StormOverride = -1.f;
	if (WeatherSettings)
	{
		NextStormStartSeconds = StormClockSeconds + WeatherSettings->StormIntervalSeconds;
	}
	UpdateDerivedState();
}

void ABuzuliyetGameState::SetStormOverride(float Intensity01)
{
	StormOverride = Intensity01 < 0.f ? -1.f : FMath::Clamp(Intensity01, 0.f, 1.f);
	UpdateDerivedState();
}

float ABuzuliyetGameState::GetSecondsUntilNextStorm() const
{
	if (!WeatherSettings)
	{
		return 0.f;
	}
	return FMath::Max(0.f, NextStormStartSeconds - WeatherSettings->StormWarningSeconds - StormClockSeconds);
}

float ABuzuliyetGameState::GetRadioVolumeMultiplier() const
{
	return 1.f - (WeatherSettings ? WeatherSettings->StormRadioVolumeReduction : 0.f) * StormIntensity;
}

float ABuzuliyetGameState::GetFootstepVolumeMultiplier() const
{
	return 1.f - (WeatherSettings ? WeatherSettings->StormFootstepVolumeReduction : 0.f) * StormIntensity;
}

void ABuzuliyetGameState::SetStoryFlag(FName Flag)
{
	if (Flag.IsNone() || StoryFlags.Contains(Flag))
	{
		return;
	}
	StoryFlags.Add(Flag);
	OnStoryFlagSet.Broadcast(Flag);
}

void ABuzuliyetGameState::ReplaceStoryFlags(const TArray<FName>& Flags)
{
	StoryFlags.Reset();
	for (const FName Flag : Flags)
	{
		SetStoryFlag(Flag);
	}
}
