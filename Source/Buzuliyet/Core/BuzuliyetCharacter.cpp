#include "Core/BuzuliyetCharacter.h"

#include "Buzuliyet.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "InputActionValue.h"
#include "Interaction/BuzInteractionComponent.h"
#include "Survival/BuzClothingComponent.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzSleepComponent.h"
#include "Survival/BuzSurvivalSettings.h"
#include "Survival/BuzVitalsComponent.h"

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
}

void ABuzuliyetCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	const float BaseSpeed = SurvivalSettings ? SurvivalSettings->BaseWalkSpeed : 250.f;
	GetCharacterMovement()->MaxWalkSpeed = BaseSpeed * Vitals->GetSpeedMultiplier();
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
	AddControllerYawInput(Axis.X);
	AddControllerPitchInput(Axis.Y);
}

void ABuzuliyetCharacter::InteractPressed()
{
	Interaction->BeginInteract();
}

void ABuzuliyetCharacter::InteractReleased()
{
	Interaction->EndInteract();
}

void ABuzuliyetCharacter::SecondaryInteractPressed()
{
	Interaction->BeginSecondaryInteract();
}
