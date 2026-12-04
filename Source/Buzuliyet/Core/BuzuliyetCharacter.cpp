#include "Core/BuzuliyetCharacter.h"

#include "Buzuliyet.h"
#include "Camera/CameraComponent.h"
#include "Cinematics/BuzCinematicDirector.h"
#include "Components/CapsuleComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "InputAction.h"
#include "InputActionValue.h"
#include "Camera/PlayerCameraManager.h"
#include "Core/BuzuliyetGameState.h"
#include "Interaction/BuzInteractionComponent.h"
#include "Save/BuzSaveSubsystem.h"
#include "TimerManager.h"
#include "Survival/BuzClothingComponent.h"
#include "Audio/BuzAmbienceComponent.h"
#include "Audio/BuzMusicComponent.h"
#include "Narration/BuzInnerVoiceComponent.h"
#include "Narration/BuzNarrationComponent.h"
#include "Core/BuzGameInstance.h"
#include "Core/BuzGameUserSettings.h"
#include "TimerManager.h"
#include "Survival/BuzBreathComponent.h"
#include "Core/BuzFPArmsComponent.h"
#include "Survival/BuzFeedbackComponent.h"
#include "Survival/BuzHintComponent.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzSleepComponent.h"
#include "Survival/BuzSurvivalSettings.h"
#include "Survival/BuzVitalsComponent.h"
#include "Weather/BuzWeatherSettings.h"

ABuzuliyetCharacter::ABuzuliyetCharacter()
{
	GetCapsuleComponent()->InitCapsuleSize(34.f, 88.f);

	FirstPersonCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FirstPersonCamera"));
	FirstPersonCamera->SetupAttachment(GetCapsuleComponent());
	FirstPersonCamera->SetRelativeLocation(FVector(0.f, 0.f, 64.f));
	FirstPersonCamera->bUsePawnControlRotation = true;

	bUseControllerRotationYaw = true;

	Vitals = CreateDefaultSubobject<UBuzVitalsComponent>(TEXT("Vitals"));
	Inventory = CreateDefaultSubobject<UBuzInventoryComponent>(TEXT("Inventory"));
	Clothing = CreateDefaultSubobject<UBuzClothingComponent>(TEXT("Clothing"));
	Interaction = CreateDefaultSubobject<UBuzInteractionComponent>(TEXT("Interaction"));
	Sleep = CreateDefaultSubobject<UBuzSleepComponent>(TEXT("Sleep"));
	Hints = CreateDefaultSubobject<UBuzHintComponent>(TEXT("Hints"));
	Feedback = CreateDefaultSubobject<UBuzFeedbackComponent>(TEXT("Feedback"));
	Narration = CreateDefaultSubobject<UBuzNarrationComponent>(TEXT("Narration"));
	Ambience = CreateDefaultSubobject<UBuzAmbienceComponent>(TEXT("Ambience"));
	InnerVoice = CreateDefaultSubobject<UBuzInnerVoiceComponent>(TEXT("InnerVoice"));
	Music = CreateDefaultSubobject<UBuzMusicComponent>(TEXT("Music"));
	Breath = CreateDefaultSubobject<UBuzBreathComponent>(TEXT("Breath"));
	FPArms = CreateDefaultSubobject<UBuzFPArmsComponent>(TEXT("FPArms"));
	FPArms->SetupAttachment(FirstPersonCamera);

	PrimaryActorTick.bCanEverTick = true;

	// GDD: walking speed is about 2.5 m/s; the real value comes from SurvivalSettings at BeginPlay.
	GetCharacterMovement()->MaxWalkSpeed = 250.f;
}

void ABuzuliyetCharacter::BeginPlay()
{
	Super::BeginPlay();
	Vitals->Initialize(SurvivalSettings);
	Inventory->Initialize(SurvivalSettings);
	Interaction->Initialize(SurvivalSettings);
	Sleep->Initialize(SurvivalSettings);
	Hints->Initialize(SurvivalSettings);
	InnerVoice->Initialize(SurvivalSettings);
	Feedback->Initialize(SurvivalSettings, FirstPersonCamera, Vitals);
	Breath->Initialize(FirstPersonCamera, Vitals);
	FPArms->Initialize(FirstPersonCamera);

	InitialTransform = GetActorTransform();
	Vitals->OnDeath.AddDynamic(this, &ABuzuliyetCharacter::HandlePlayerDeath);
	Sleep->OnSlept.AddDynamic(this, &ABuzuliyetCharacter::HandleSlept);
	Sleep->OnSleepDenied.AddDynamic(this, &ABuzuliyetCharacter::HandleSleepDenied);

	// "Devam" from the main menu restores the slot (next tick, once every actor has begun play);
	// a new game writes its first checkpoint right away.
	if (UBuzSaveSubsystem* Save = GetGameInstance()->GetSubsystem<UBuzSaveSubsystem>())
	{
		UBuzGameInstance* GI = Cast<UBuzGameInstance>(GetGameInstance());
		if (GI && GI->bContinueRequested && !Save->HasSave())
		{
			// the slot went missing or got damaged after the menu was built: start over properly rather than in a world with no checkpoint
			GI->bContinueRequested = false;
			GI->bOpeningRequested = true;
		}
		if (GI && GI->bContinueRequested && Save->HasSave())
		{
			GI->bContinueRequested = false;
			GetWorldTimerManager().SetTimerForNextTick([Save]() { Save->LoadGame(); });
		}
		else
		{
			Save->SaveGame();
			// "Yeni oyun" from the main menu opens with the opening cinematic (a PIE start straight in L_Town skips it; BuzCinematic Opening plays it)
			if (GI && GI->bOpeningRequested)
			{
				GI->bOpeningRequested = false;
				if (Narration)
				{
					Narration->SetWakeHeld(true);
				}
				TWeakObjectPtr<ABuzuliyetCharacter> WeakThis(this);
				GetWorldTimerManager().SetTimerForNextTick([WeakThis]()
				{
					ABuzCinematicDirector* Director = WeakThis.IsValid() ? ABuzCinematicDirector::Find(WeakThis.Get()) : nullptr;
					if (!Director || !Director->PlayCinematic(TEXT("Opening")))
					{
						// no opening in this build: wake up as before
						if (WeakThis.IsValid() && WeakThis->Narration)
						{
							WeakThis->Narration->SetWakeHeld(false);
						}
					}
				});
			}
		}
	}
}

void ABuzuliyetCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	const float BaseSpeed = SurvivalSettings ? SurvivalSettings->BaseWalkSpeed : 250.f;
	float StormSpeed = 1.f;

	// Walls shelter from the storm, so slowdown and wind push only apply outdoors.
	const ABuzuliyetGameState* GameState = GetWorld()->GetGameState<ABuzuliyetGameState>();
	if (GameState && GameState->WeatherSettings && !Vitals->IsIndoors() && GameState->StormIntensity > 0.f)
	{
		const UBuzWeatherSettings& Weather = *GameState->WeatherSettings;
		const float Storm = GameState->StormIntensity;
		StormSpeed = FMath::Lerp(1.f, Weather.StormWalkSpeedMultiplier, Storm);
		// Input is a fraction of max speed, so the push scales with the storm like the slowdown does.
		AddMovementInput(Weather.WindDirection.GetSafeNormal(), Weather.StormWindPushFraction * Storm);
	}
	GetCharacterMovement()->MaxWalkSpeed = BaseSpeed * Vitals->GetSpeedMultiplier() * StormSpeed;
}

void ABuzuliyetCharacter::PawnClientRestart()
{
	Super::PawnClientRestart();

	const APlayerController* PlayerController = Cast<APlayerController>(GetController());
	if (!PlayerController)
	{
		return;
	}

	if (ULocalPlayer* LocalPlayer = PlayerController->GetLocalPlayer())
	{
		if (UEnhancedInputLocalPlayerSubsystem* Subsystem = LocalPlayer->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>())
		{
			if (DefaultMappingContext)
			{
				Subsystem->AddMappingContext(DefaultMappingContext, 0);
			}
			else
			{
				UE_LOG(LogBuzuliyet, Warning, TEXT("%s has no DefaultMappingContext assigned."), *GetName());
			}
		}
	}
}

void ABuzuliyetCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

	if (UEnhancedInputComponent* EnhancedInput = Cast<UEnhancedInputComponent>(PlayerInputComponent))
	{
		if (MoveAction)
		{
			EnhancedInput->BindAction(MoveAction, ETriggerEvent::Triggered, this, &ABuzuliyetCharacter::Move);
		}
		if (LookAction)
		{
			EnhancedInput->BindAction(LookAction, ETriggerEvent::Triggered, this, &ABuzuliyetCharacter::Look);
		}
		if (!RadioAction)
		{
			RadioAction = LoadObject<UInputAction>(nullptr, TEXT("/Game/Buzuliyet/Core/Input/IA_Radio.IA_Radio"), nullptr, LOAD_NoWarn);
		}
		if (RadioAction)
		{
			EnhancedInput->BindAction(RadioAction, ETriggerEvent::Started, this, &ABuzuliyetCharacter::RadioPressed);
		}
		if (SecondaryInteractAction)
		{
			EnhancedInput->BindAction(SecondaryInteractAction, ETriggerEvent::Started, this, &ABuzuliyetCharacter::SecondaryInteractPressed);
		}
		if (InteractAction)
		{
			EnhancedInput->BindAction(InteractAction, ETriggerEvent::Started, this, &ABuzuliyetCharacter::InteractPressed);
			EnhancedInput->BindAction(InteractAction, ETriggerEvent::Completed, this, &ABuzuliyetCharacter::InteractReleased);
			EnhancedInput->BindAction(InteractAction, ETriggerEvent::Canceled, this, &ABuzuliyetCharacter::InteractReleased);
		}
	}
}

void ABuzuliyetCharacter::Move(const FInputActionValue& Value)
{
	const FVector2D Axis = Value.Get<FVector2D>();
	AddMovementInput(GetActorForwardVector(), Axis.Y);
	AddMovementInput(GetActorRightVector(), Axis.X);
}

void ABuzuliyetCharacter::Look(const FInputActionValue& Value)
{
	const FVector2D Axis = Value.Get<FVector2D>();
	const UBuzGameUserSettings* Options = UBuzGameUserSettings::Get();
	const float Sensitivity = Options ? Options->LookSensitivity : 1.f;
	AddControllerYawInput(Axis.X * Sensitivity);
	AddControllerPitchInput(Axis.Y * Sensitivity * (Options && Options->bInvertLookY ? -1.f : 1.f));
}

void ABuzuliyetCharacter::InteractPressed()
{
	// a cinematic owns the screen: the action keys do nothing until it ends (movement and look are blocked by the sequence player)
	if (ABuzCinematicDirector::IsCinematicActive(this))
	{
		return;
	}
	Interaction->BeginInteract();
}

void ABuzuliyetCharacter::InteractReleased()
{
	Interaction->EndInteract();
}

void ABuzuliyetCharacter::SecondaryInteractPressed()
{
	if (ABuzCinematicDirector::IsCinematicActive(this))
	{
		return;
	}
	Interaction->BeginSecondaryInteract();
}

void ABuzuliyetCharacter::RadioPressed()
{
	if (ABuzCinematicDirector::IsCinematicActive(this))
	{
		return;
	}
	Narration->ToggleRadio();
}

void ABuzuliyetCharacter::HandleSleepDenied()
{
	// GDD: "Burada uyursam donarim" -- said, never written on screen as an instruction
	if (Narration && !Narration->IsSpeaking())
	{
		Narration->QueueLine(TEXT("Sleep_TooCold"), false);
	}
}

void ABuzuliyetCharacter::HandleSlept()
{
	if (UBuzSaveSubsystem* Save = GetGameInstance()->GetSubsystem<UBuzSaveSubsystem>())
	{
		Save->SaveGame();
	}
}

void ABuzuliyetCharacter::HandlePlayerDeath()
{
	if (APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		DisableInput(PC);
		if (PC->PlayerCameraManager)
		{
			PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, 1.5f, FLinearColor::Black, false, true);
		}
	}

	const float Delay = SurvivalSettings ? SurvivalSettings->DeathRespawnDelaySeconds : 3.f;
	GetWorldTimerManager().SetTimer(RespawnTimer, this, &ABuzuliyetCharacter::RespawnFromCheckpoint, FMath::Max(0.1f, Delay), false);
}

void ABuzuliyetCharacter::RespawnFromCheckpoint()
{
	UBuzSaveSubsystem* Save = GetGameInstance()->GetSubsystem<UBuzSaveSubsystem>();
	if (!Save || !Save->LoadGame())
	{
		// No usable save: fall back to a fresh start at the original spawn.
		Vitals->ResetMeters();
		SetActorTransform(InitialTransform, false, nullptr, ETeleportType::TeleportPhysics);
	}

	if (APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		EnableInput(PC);
		if (PC->PlayerCameraManager)
		{
			PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 2.f, FLinearColor::Black, false, false);
		}
	}
}
