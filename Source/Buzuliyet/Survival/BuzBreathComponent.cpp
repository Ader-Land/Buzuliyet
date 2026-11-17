#include "Survival/BuzBreathComponent.h"

#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Survival/BuzVitalsComponent.h"

namespace
{
	constexpr int32 PuffPoolSize = 8;
}

UBuzBreathComponent::UBuzBreathComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UBuzBreathComponent::Initialize(UCameraComponent* InCamera, UBuzVitalsComponent* InVitals)
{
	Camera = InCamera;
	Vitals = InVitals;

	AActor* Owner = GetOwner();
	UStaticMesh* Sphere = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	UMaterialInterface* BaseMaterial = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Buzuliyet/Survival/M_BreathPuff.M_BreathPuff"), nullptr, LOAD_NoWarn);
	if (!Owner || !Sphere || !BaseMaterial)
	{
		return;
	}

	for (int32 Index = 0; Index < PuffPoolSize; ++Index)
	{
		FPuff Puff;
		Puff.Mesh = NewObject<UStaticMeshComponent>(Owner);
		Puff.Mesh->SetStaticMesh(Sphere);
		Puff.Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Puff.Mesh->SetCastShadow(false);
		Puff.Mesh->SetGenerateOverlapEvents(false);
		Puff.Mesh->SetupAttachment(Owner->GetRootComponent());
		Puff.Mesh->RegisterComponent();
		Puff.Mesh->SetUsingAbsoluteLocation(true);
		Puff.Mesh->SetUsingAbsoluteRotation(true);
		Puff.Mesh->SetUsingAbsoluteScale(true);
		Puff.Mesh->SetVisibility(false);
		Puff.Material = UMaterialInstanceDynamic::Create(BaseMaterial, this);
		Puff.Mesh->SetMaterial(0, Puff.Material);
		Puffs.Add(MoveTemp(Puff));
	}
}

float UBuzBreathComponent::ComputeStrength() const
{
	if (!Vitals || Vitals->IsDead() || Vitals->IsNearFire())
	{
		return 0.f;
	}
	return Vitals->IsIndoors() ? IndoorStrength : 1.f;
}

void UBuzBreathComponent::Emit(float Strength, float Size)
{
	if (!Camera)
	{
		return;
	}
	for (FPuff& Puff : Puffs)
	{
		if (Puff.bActive)
		{
			continue;
		}
		const FTransform CamTransform = Camera->GetComponentTransform();
		const FVector Mouth = CamTransform.TransformPosition(MouthOffset);
		const FVector Forward = CamTransform.GetRotation().GetForwardVector();
		const FVector OwnerVelocity = GetOwner() ? GetOwner()->GetVelocity() : FVector::ZeroVector;

		Puff.bActive = true;
		Puff.Age = 0.f;
		Puff.Life = PuffLifeSeconds * FMath::FRandRange(0.85f, 1.15f);
		Puff.Strength = Strength;
		Puff.Velocity = Forward * FMath::FRandRange(70.f, 110.f) + FVector(0.f, 0.f, FMath::FRandRange(6.f, 16.f)) + OwnerVelocity * 0.25f
			+ FVector(FMath::FRandRange(-6.f, 6.f), FMath::FRandRange(-6.f, 6.f), 0.f);
		Puff.Mesh->SetWorldLocation(Mouth);
		Puff.Mesh->SetWorldScale3D(FVector(Size * 0.35f));
		Puff.Mesh->SetVisibility(true);
		return;
	}
}

void UBuzBreathComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	Clock += DeltaTime;
	const float Strength = ComputeStrength();
	if (Strength > 0.01f && Clock >= NextBreathAt)
	{
		NextBreathAt = Clock + BreathPeriodSeconds * FMath::FRandRange(0.9f, 1.1f);
		Emit(Strength, 0.14f);
		SecondPuffAt = Clock + 0.22f;
		SecondStrength = Strength * 0.7f;
	}
	if (SecondPuffAt > 0.f && Clock >= SecondPuffAt)
	{
		SecondPuffAt = -1.f;
		Emit(SecondStrength, 0.10f);
	}

	for (FPuff& Puff : Puffs)
	{
		if (!Puff.bActive)
		{
			continue;
		}
		Puff.Age += DeltaTime;
		if (Puff.Age >= Puff.Life)
		{
			Puff.bActive = false;
			Puff.Mesh->SetVisibility(false);
			continue;
		}
		const float T = Puff.Age / Puff.Life;
		Puff.Velocity *= FMath::Max(0.f, 1.f - 1.1f * DeltaTime);
		Puff.Velocity.Z += 7.f * DeltaTime;
		Puff.Mesh->AddWorldOffset(Puff.Velocity * DeltaTime);
		const float Size = FMath::Lerp(0.05f, 0.17f, FMath::Sqrt(T));
		Puff.Mesh->SetWorldScale3D(FVector(Size));
		const float FadeIn = FMath::Clamp(T / 0.12f, 0.f, 1.f);
		const float FadeOut = FMath::Square(1.f - T);
		Puff.Material->SetScalarParameterValue(TEXT("Opacity"), PeakOpacity * Puff.Strength * FadeIn * FadeOut);
	}
}
