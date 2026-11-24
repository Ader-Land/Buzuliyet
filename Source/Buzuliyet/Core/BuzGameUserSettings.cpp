#include "Core/BuzGameUserSettings.h"

#include "AudioDevice.h"
#include "Engine/Engine.h"

UBuzGameUserSettings* UBuzGameUserSettings::Get()
{
	return GEngine ? Cast<UBuzGameUserSettings>(GEngine->GetGameUserSettings()) : nullptr;
}

void UBuzGameUserSettings::ApplyNonResolutionSettings()
{
	Super::ApplyNonResolutionSettings();
	if (GEngine)
	{
		if (FAudioDeviceHandle Device = GEngine->GetMainAudioDevice())
		{
			Device->SetTransientPrimaryVolume(FMath::Clamp(MasterVolume, 0.f, 1.f));
		}
	}
}
