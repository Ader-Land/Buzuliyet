#include "Survival/BuzBreathComponent.h"

#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Survival/BuzVitalsComponent.h"

namespace
{
	// two exhales can overlap (a wisp lives about two seconds, a breath comes every 3.6 s plus the short second puff)
	constexpr int32 PuffPoolSize = 16;
	// /Engine/BasicShapes/Plane is 100 x 100 cm with its normal along +Z
	constexpr float PlaneSizeCm = 100.f;
}

UBuzBreathComponent::UBuzBreathComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	// turn the cards after the camera has moved this frame, or they lag a frame behind and show their edge
	PrimaryComponentTick.TickGroup = TG_PostUpdateWork;
}

void UBuzBreathComponent::Initialize(UCameraComponent* InCamera, UBuzVitalsComponent* InVitals)
{
	Camera = InCamera;
	Vitals = InVitals;

	AActor* Owner = GetOwner();
	UStaticMesh* Plane = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
	UMaterialInterface* BaseMaterial = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Buzuliyet/Survival/M_BreathPuff.M_BreathPuff"), nullptr, LOAD_NoWarn);
	if (!Owner || !Plane || !BaseMaterial)
	{
		return;
	}

	for (int32 Index = 0; Index < PuffPoolSize; ++Index)
	{
		FPuff Puff;
		Puff.Mesh = NewObject<UStaticMeshComponent>(Owner);
		Puff.Mesh->SetStaticMesh(Plane);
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
		Puff.Material->SetScalarParameterValue(TEXT("Seed"), FMath::FRand() * 10.f);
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

void UBuzBreathComponent::FaceCamera(FPuff& Puff, float SizeCm) const
{
	const FVector CameraLocation = Camera->GetComponentLocation();
	const FVector ToCamera = (CameraLocation - Puff.Mesh->GetComponentLocation()).GetSafeNormal();
	const FQuat Facing = FRotationMatrix::MakeFromZX(ToCamera, Camera->GetRightVector()).ToQuat();
	// spin about the view axis so repeated wisps never show the same shape
	Puff.Mesh->SetWorldRotation(FQuat(ToCamera, FMath::DegreesToRadians(Puff.Spin)) * Facing);
	Puff.Mesh->SetWorldScale3D(FVector(SizeCm / PlaneSizeCm));
}

void UBuzBreathComponent::Emit(float Strength, float SizeScale)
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
		const FVector Mouth = CamTransform.TransformPosition(MouthOffset + FVector(0.f, FMath::FRandRange(-3.f, 3.f), FMath::FRandRange(-2.f, 2.f)));
		const FVector Forward = CamTransform.GetRotation().GetForwardVector();
		const FVector OwnerVelocity = GetOwner() ? GetOwner()->GetVelocity() : FVector::ZeroVector;

		Puff.bActive = true;
		Puff.Age = 0.f;
		Puff.Life = PuffLifeSeconds * FMath::FRandRange(0.8f, 1.2f);
		Puff.Strength = Strength;
		Puff.SizeScale = SizeScale * FMath::FRandRange(0.8f, 1.2f);
		Puff.Spin = FMath::FRandRange(0.f, 360.f);
		Puff.SpinRate = FMath::FRandRange(-25.f, 25.f);
		Puff.Velocity = Forward * FMath::FRandRange(60.f, 100.f) + FVector(0.f, 0.f, FMath::FRandRange(4.f, 14.f)) + OwnerVelocity * 0.25f
			+ FVector(FMath::FRandRange(-8.f, 8.f), FMath::FRandRange(-8.f, 8.f), 0.f);
		Puff.Material->SetScalarParameterValue(TEXT("Opacity"), 0.f);
		Puff.Mesh->SetWorldLocation(Mouth);
		FaceCamera(Puff, StartSize * Puff.SizeScale);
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
		for (int32 Wisp = 0; Wisp < WispsPerBreath; ++Wisp)
		{
			Emit(Strength, 1.f);
		}
		SecondPuffAt = Clock + 0.22f;
		SecondStrength = Strength * 0.7f;
	}
	if (SecondPuffAt > 0.f && Clock >= SecondPuffAt)
	{
		SecondPuffAt = -1.f;
		Emit(SecondStrength, 0.75f);
	}

	for (FPuff& Puff : Puffs)
	{
		if (!Puff.bActive)
		{
			continue;
		}
		Puff.Age += DeltaTime;
		if (Puff.Age >= Puff.Life || !Camera)
		{
			Puff.bActive = false;
			Puff.Mesh->SetVisibility(false);
			continue;
		}
		const float T = Puff.Age / Puff.Life;
		// the exhale is quick and then hangs: strong drag, a little lift as the warm air rises
		Puff.Velocity *= FMath::Max(0.f, 1.f - 1.6f * DeltaTime);
		Puff.Velocity.Z += 9.f * DeltaTime;
		Puff.Mesh->AddWorldOffset(Puff.Velocity * DeltaTime);
		Puff.Spin += Puff.SpinRate * DeltaTime;
		FaceCamera(Puff, FMath::Lerp(StartSize, EndSize, FMath::Sqrt(T)) * Puff.SizeScale);
		const float FadeIn = FMath::Clamp(T / 0.15f, 0.f, 1.f);
		const float FadeOut = FMath::Square(1.f - T);
		Puff.Material->SetScalarParameterValue(TEXT("Opacity"), PeakOpacity * Puff.Strength * FadeIn * FadeOut);
	}
}
