#include "Audio/BuzAmbienceComponent.h"

#include "Audio/BuzAudioLibrary.h"
#include "Components/AudioComponent.h"
#include "Core/BuzuliyetGameState.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInterface.h"
#include "Survival/BuzSurvivalTypes.h"
#include "Survival/BuzVitalsComponent.h"

UBuzAmbienceComponent::UBuzAmbienceComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UBuzAmbienceComponent::BeginPlay()
{
	Super::BeginPlay();
	WindCalm = UBuzAudioLibrary::StartLoop(this, TEXT("wind_calm"));
	WindStorm = UBuzAudioLibrary::StartLoop(this, TEXT("wind_storm"));
	Snowfall = UBuzAudioLibrary::StartLoop(this, TEXT("snowfall"));
	RoomTone = UBuzAudioLibrary::StartLoop(this, TEXT("room_tone"));
	BreathCalm = UBuzAudioLibrary::StartLoop(this, TEXT("breath_calm"));
	BreathHeavy = UBuzAudioLibrary::StartLoop(this, TEXT("breath_heavy"));
	Shiver = UBuzAudioLibrary::StartLoop(this, TEXT("shiver"));
	CreakTimer = FMath::FRandRange(CreakInterval.X, CreakInterval.Y);
	UpdateLoops();
}

void UBuzAmbienceComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	for (UAudioComponent* Loop : { WindCalm.Get(), WindStorm.Get(), Snowfall.Get(), RoomTone.Get(), BreathCalm.Get(), BreathHeavy.Get(), Shiver.Get() })
	{
		if (Loop)
		{
			Loop->Stop();
		}
	}
	Super::EndPlay(EndPlayReason);
}

void UBuzAmbienceComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	UpdateTimer += DeltaTime;
	if (UpdateTimer >= UpdateInterval)
	{
		UpdateTimer = 0.f;
		UpdateLoops();
	}
	if (bSuppressed)
	{
		return;
	}
	UpdateFootsteps(DeltaTime);
	UpdateCreaks(DeltaTime, bIndoorsNow);
}

void UBuzAmbienceComponent::UpdateLoops()
{
	const UWorld* World = GetWorld();
	const ABuzuliyetGameState* State = World ? World->GetGameState<ABuzuliyetGameState>() : nullptr;
	const AActor* Owner = GetOwner();
	const UBuzVitalsComponent* Vitals = Owner ? Owner->FindComponentByClass<UBuzVitalsComponent>() : nullptr;
	const bool bIndoors = Vitals && Vitals->IsIndoors();
	bIndoorsNow = bIndoors;
	const bool bDead = Vitals && Vitals->IsDead();
	const float Wind = State ? State->GetWindLoudness01() : 0.f;
	const float Storm = State ? FMath::Clamp(State->StormIntensity, 0.f, 1.f) : 0.f;
	const float NightBoost = (State && State->bIsNight) ? 1.15f : 1.f;
	const float WindScale = bSuppressed ? 0.f : (bIndoors ? IndoorWindScale : 1.f);

	// the calm wind gives way to the storm wind as the warning rises and the storm comes (the sum stays near constant)
	Levels[0] = UBuzAudioLibrary::RefreshLoop(this, WindCalm, TEXT("wind_calm"), (1.f - Wind) * WindScale * NightBoost, 0.8f);
	Levels[1] = UBuzAudioLibrary::RefreshLoop(this, WindStorm, TEXT("wind_storm"), Wind * Wind * WindScale, 0.8f);
	// snow falls only outside and heavier in the storm; the room tone is the building's own quiet
	Levels[2] = UBuzAudioLibrary::RefreshLoop(this, Snowfall, TEXT("snowfall"), (bIndoors || bSuppressed) ? 0.f : (0.6f + 0.8f * Storm), 0.8f);
	Levels[3] = UBuzAudioLibrary::RefreshLoop(this, RoomTone, TEXT("room_tone"), (bIndoors && !bSuppressed) ? 1.f : 0.f, 0.8f);

	// breath: calm and faint outside while warm, heavy as the cold bites, shivering near the critical edge
	const float Heat = Vitals ? Vitals->GetMeter(EBuzMeter::Heat) : 100.f;
	float Calm = (!bIndoors && Heat >= HeavyBreathHeat) ? 0.45f : 0.f;
	float Heavy = Heat < HeavyBreathHeat ? FMath::Clamp((HeavyBreathHeat - Heat) / FMath::Max(HeavyBreathHeat - ShiverHeat, 1.f), 0.f, 1.f) : 0.f;
	float Shake = Heat < ShiverHeat ? FMath::Clamp((ShiverHeat - Heat) / FMath::Max(ShiverHeat, 1.f) + 0.3f, 0.f, 1.f) : 0.f;
	if (bDead || bSuppressed || (Vitals && Vitals->bSimulationPaused))
	{
		Calm = Heavy = Shake = 0.f;
	}
	Levels[4] = UBuzAudioLibrary::RefreshLoop(this, BreathCalm, TEXT("breath_calm"), Calm, 0.8f);
	Levels[5] = UBuzAudioLibrary::RefreshLoop(this, BreathHeavy, TEXT("breath_heavy"), Heavy, 0.8f);
	Levels[6] = UBuzAudioLibrary::RefreshLoop(this, Shiver, TEXT("shiver"), Shake, 0.8f);
}

FName UBuzAmbienceComponent::SurfaceCue(bool bIndoors) const
{
	if (!bIndoors)
	{
		return TEXT("step_snow");
	}
	// inside: wood planks unless the floor is concrete (the workshop slab and the like), told apart by the material name
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	const UWorld* World = GetWorld();
	if (Character && World)
	{
		FHitResult Hit;
		const FVector Start = Character->GetActorLocation();
		FCollisionQueryParams Params(SCENE_QUERY_STAT(BuzFootstepSurface), false, Character);
		if (World->LineTraceSingleByChannel(Hit, Start, Start - FVector(0.f, 0.f, 220.f), ECC_Visibility, Params) && Hit.GetComponent())
		{
			if (const UMaterialInterface* Material = Hit.GetComponent()->GetMaterial(Hit.ElementIndex))
			{
				const FString Name = Material->GetName();
				if (Name.Contains(TEXT("Concrete"), ESearchCase::IgnoreCase) || Name.Contains(TEXT("Slab"), ESearchCase::IgnoreCase))
				{
					return TEXT("step_concrete");
				}
			}
		}
	}
	return TEXT("step_wood");
}

void UBuzAmbienceComponent::UpdateFootsteps(float DeltaTime)
{
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	const UCharacterMovementComponent* Movement = Character ? Character->GetCharacterMovement() : nullptr;
	if (!Movement || !Movement->IsMovingOnGround() || Movement->MovementMode == MOVE_None)
	{
		return;
	}
	const float Speed = Movement->Velocity.Size2D();
	if (Speed < 40.f)
	{
		StepAccum = FMath::Min(StepAccum, StrideCm * 0.5f);
		return;
	}
	StepAccum += Speed * DeltaTime;
	if (StepAccum >= StrideCm)
	{
		StepAccum = 0.f;
		const UBuzVitalsComponent* Vitals = Character->FindComponentByClass<UBuzVitalsComponent>();
		const bool bIndoors = Vitals && Vitals->IsIndoors();
		const float Strength = FMath::Clamp(Speed / ReferenceSpeed, 0.45f, 1.3f);
		LastStepCue = SurfaceCue(bIndoors);
		++StepCount;
		UBuzAudioLibrary::PlayCue2D(this, LastStepCue, Strength);
	}
}

void UBuzAmbienceComponent::UpdateCreaks(float DeltaTime, bool bIndoors)
{
	if (bIndoors)
	{
		return;
	}
	CreakTimer -= DeltaTime;
	if (CreakTimer > 0.f)
	{
		return;
	}
	CreakTimer = FMath::FRandRange(CreakInterval.X, CreakInterval.Y);
	const AActor* Owner = GetOwner();
	if (!Owner)
	{
		return;
	}
	++CreakCount;
	// somewhere in the cold around the player: a distant creak of ice
	const FVector Direction = FRotator(0.f, FMath::FRandRange(0.f, 360.f), 0.f).Vector();
	UBuzAudioLibrary::PlayCue(this, TEXT("ice_creak"), Owner->GetActorLocation() + Direction * FMath::FRandRange(1500.f, 4000.f), FMath::FRandRange(0.6f, 1.1f));
}

FString UBuzAmbienceComponent::GetDebugLevels() const
{
	return FString::Printf(TEXT("wind_calm=%.2f wind_storm=%.2f snowfall=%.2f room_tone=%.2f breath_calm=%.2f breath_heavy=%.2f shiver=%.2f steps=%d (%s) creaks=%d"),
		Levels[0], Levels[1], Levels[2], Levels[3], Levels[4], Levels[5], Levels[6], StepCount, *LastStepCue.ToString(), CreakCount);
}
