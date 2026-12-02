#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameUserSettings.h"
#include "BuzGameUserSettings.generated.h"

/** Player options kept in GameUserSettings.ini on top of the engine's video settings (GDD "Menu ve ayarlar"). */
UCLASS(config = GameUserSettings, configdonotcheckdefaults)
class BUZULIYET_API UBuzGameUserSettings : public UGameUserSettings
{
	GENERATED_BODY()

public:
	static UBuzGameUserSettings* Get();

	virtual void ApplyNonResolutionSettings() override;

	/** Multiplier on mouse/stick look. */
	UPROPERTY(config) float LookSensitivity = 1.f;
	UPROPERTY(config) bool bInvertLookY = false;
	/** 0-1, applied to the main audio device. */
	UPROPERTY(config) float MasterVolume = 1.f;
	/** 0-1 sliders on the mix categories (Audio/BuzAudioTypes.h): music, effects and ambience, voice and radio. */
	UPROPERTY(config) float MusicVolume = 1.f;
	UPROPERTY(config) float EffectsVolume = 1.f;
	UPROPERTY(config) float VoiceVolume = 1.f;
	/** Subtitle size multiplier (0.85 small, 1 normal, 1.25 large). */
	UPROPERTY(config) float SubtitleScale = 1.f;
};
