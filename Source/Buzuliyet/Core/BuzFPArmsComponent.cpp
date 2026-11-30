#include "Core/BuzFPArmsComponent.h"

#include "Animation/AnimSequence.h"
#include "Camera/CameraComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Core/BuzFPArmsSettings.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Narration/BuzNarrationComponent.h"
#include "Survival/BuzClothingComponent.h"
#include "Survival/BuzInventoryComponent.h"
#include "Survival/BuzItemDefinition.h"

const UBuzFPArmsSettings* UBuzFPArmsSettings::Get()
{
	static TWeakObjectPtr<const UBuzFPArmsSettings> Cached;
	if (!Cached.IsValid())
	{
		Cached = LoadObject<UBuzFPArmsSettings>(nullptr, TEXT("/Game/Buzuliyet/Characters/FPArms/DA_FPArms.DA_FPArms"), nullptr, LOAD_NoWarn);
	}
	return Cached.Get();
}

UBuzFPArmsComponent::UBuzFPArmsComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UBuzFPArmsComponent::Initialize(UCameraComponent* InCamera)
{
	Settings = UBuzFPArmsSettings::Get();
	if (!Settings || !InCamera)
	{
		return;
	}
	Camera = InCamera;

	auto MakeMesh = [this, InCamera](const TCHAR* Name) -> USkeletalMeshComponent*
	{
		USkeletalMeshComponent* Mesh = NewObject<USkeletalMeshComponent>(GetOwner(), Name);
		Mesh->SetupAttachment(InCamera);
		Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Mesh->SetCastShadow(false);
		Mesh->SetFirstPersonPrimitiveType(EFirstPersonPrimitiveType::FirstPerson);
		// arms are hidden most of the time; keep the pose updating so the first frame after showing is correct
		Mesh->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
		Mesh->RegisterComponent();
		Mesh->SetVisibility(false);
		return Mesh;
	};
	// names must differ from this component's own subobject name ("FPArms") on the character
	Arms = MakeMesh(TEXT("FPArmsMesh"));
	Hands = MakeMesh(TEXT("FPHandsMesh"));
	Hands->SetLeaderPoseComponent(Arms);

	HeldItem = NewObject<UStaticMeshComponent>(GetOwner(), TEXT("FPHeldItem"));
	HeldItem->SetupAttachment(Arms);
	HeldItem->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	HeldItem->SetCastShadow(false);
	HeldItem->SetFirstPersonPrimitiveType(EFirstPersonPrimitiveType::FirstPerson);
	HeldItem->RegisterComponent();
	HeldItem->SetVisibility(false);

	// first-person primitives are drawn with the camera's FOV and pulled towards it, so a hand reaching into a wall stays whole
	InCamera->SetEnableFirstPersonFieldOfView(true);
	InCamera->SetFirstPersonFieldOfView(InCamera->FieldOfView);
	InCamera->SetEnableFirstPersonScale(true);
	InCamera->SetFirstPersonScale(Settings->FirstPersonScale);

	if (UBuzClothingComponent* Clothing = GetOwner()->FindComponentByClass<UBuzClothingComponent>())
	{
		Clothing->OnClothingChanged.AddUniqueDynamic(this, &UBuzFPArmsComponent::RefreshClothing);
	}
	RefreshClothing();
}

void UBuzFPArmsComponent::RefreshClothing()
{
	if (!Settings || !Arms)
	{
		return;
	}
	const UBuzClothingComponent* Clothing = GetOwner()->FindComponentByClass<UBuzClothingComponent>();
	const bool bCoat = Clothing && Clothing->GetWorn(EBuzClothingSlot::Coat);
	const bool bGloves = Clothing && Clothing->GetWorn(EBuzClothingSlot::Gloves);
	Arms->SetSkeletalMeshAsset(bCoat ? Settings->CoatArms : Settings->SweaterArms);
	Hands->SetSkeletalMeshAsset(bGloves ? Settings->GloveHands : Settings->BareHands);
	Hands->SetLeaderPoseComponent(Arms, /*bForceUpdate*/ true);
}

void UBuzFPArmsComponent::PlayOn(AActor* Actor, const FBuzArmsRequest& Request)
{
	if (UBuzFPArmsComponent* FPArms = Actor ? Actor->FindComponentByClass<UBuzFPArmsComponent>() : nullptr)
	{
		FPArms->PlayAction(Request);
	}
}

void UBuzFPArmsComponent::ShowArms(bool bShow)
{
	// the skeleton keeps animating while hidden (AlwaysTickPoseAndRefreshBones), so the held item still follows the hand
	const bool bDraw = bShow && Settings && Settings->bShowArms;
	Arms->SetVisibility(bDraw);
	Hands->SetVisibility(bDraw);
	if (!bShow)
	{
		HeldItem->SetVisibility(false);
	}
}

void UBuzFPArmsComponent::Play(UAnimSequence* Anim, bool bLoop, float Rate)
{
	Arms->SetAnimationMode(EAnimationMode::AnimationSingleNode);
	Arms->PlayAnimation(Anim, bLoop);
	Arms->SetPlayRate(Rate);
}

void UBuzFPArmsComponent::ShowItem(UStaticMesh* Mesh, FName Socket)
{
	if (!Mesh)
	{
		HeldItem->SetVisibility(false);
		return;
	}
	HeldItem->SetStaticMesh(Mesh);
	HeldItem->AttachToComponent(Arms, FAttachmentTransformRules::SnapToTargetNotIncludingScale, Socket);
	const bool bLeft = Socket.ToString().EndsWith(TEXT("_l"));
	const FRotator Grip = bLeft ? Settings->GripRotationLeft : Settings->GripRotationRight;
	// items are modelled base-down with the origin at the base: slide the item so the fist closes round its lower middle
	// and push it out of the fist onto the palm side (item -Y; +Y is the back of the hand), else the hand sinks into it
	const FVector Extent = Mesh->GetBounds().BoxExtent;
	const float Height = Extent.Z * 2.f;
	const float Radius = FMath::Max(Extent.X, Extent.Y);
	const FVector Shift(0.f, -FMath::Max(Radius - Settings->GripSink, 0.f), -Height * Settings->GripHeight);
	const FVector ScaledShift = Shift * Settings->HeldItemScale;
	HeldItem->SetRelativeTransform(FTransform(Grip, Grip.RotateVector(ScaledShift), FVector(Settings->HeldItemScale)));
	HeldItem->SetVisibility(true);
}

void UBuzFPArmsComponent::PlayAction(FBuzArmsRequest Request)
{
	if (!Settings || !Arms || Request.Action == EBuzArmsAction::None)
	{
		return;
	}
	const FBuzArmsActionData* Data = Settings->Actions.Find(Request.Action);
	if (!Data || !Data->Animation)
	{
		return;
	}
	Radio = ERadioState::Off;
	RadioAlpha = 0.f;
	CurrentAction = Request.Action;
	ActionTime = 0.f;
	ActionLength = Data->Animation->GetPlayLength() / FMath::Max(Data->PlayRate, 0.1f);
	PendingItem = Request.HeldMesh;
	PendingSocket = Data->ItemSocket;
	HeldItem->SetVisibility(false);
	ShowArms(true);
	Play(Data->Animation, false, Data->PlayRate);
	if (PendingItem && Data->ItemShowTime <= 0.f)
	{
		ShowItem(PendingItem, PendingSocket);
	}
}

void UBuzFPArmsComponent::StopAction()
{
	if (CurrentAction == EBuzArmsAction::None)
	{
		return;
	}
	CurrentAction = EBuzArmsAction::None;
	PendingItem = nullptr;
	ShowArms(false);
}

bool UBuzFPArmsComponent::WantsRadio() const
{
	if (!Settings || !Settings->RadioItem || !Settings->RadioItem->WorldMesh)
	{
		return false;
	}
	const UBuzNarrationComponent* Narration = GetOwner()->FindComponentByClass<UBuzNarrationComponent>();
	const UBuzInventoryComponent* Inventory = GetOwner()->FindComponentByClass<UBuzInventoryComponent>();
	// at the wake-up the radio still plays from the bedroom chest: only a carried radio is held up
	return Narration && Narration->IsSpeaking() && Narration->GetSubtitleKind() == EBuzVoiceKind::Radio
		&& Inventory && Inventory->CountOf(Settings->RadioItem) > 0;
}

void UBuzFPArmsComponent::PlaceRadio(float Alpha)
{
	// eased slide up from below the screen; the radio stays upright and square to the view
	const float Ease = FMath::InterpEaseInOut(0.f, 1.f, Alpha, 2.f);
	FTransform T = Settings->RadioHeldTransform;
	const float Sway = Settings->RadioSway * FMath::Sin(RadioTime * 1.3f);
	T.AddToTranslation(FVector(0.f, 0.f, -(1.f - Ease) * Settings->RadioLoweredDrop + Sway * Ease));
	HeldItem->SetRelativeTransform(T);
}

void UBuzFPArmsComponent::UpdateRadio(float DeltaTime)
{
	const bool bWant = WantsRadio();
	RadioTime += DeltaTime;
	switch (Radio)
	{
	case ERadioState::Off:
		if (!bWant)
		{
			return;
		}
		Radio = ERadioState::Raising;
		RadioAlpha = 0.f;
		HeldItem->SetStaticMesh(Settings->RadioItem->WorldMesh);
		HeldItem->AttachToComponent(Camera, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
		HeldItem->SetVisibility(true);
		break;
	case ERadioState::Raising:
	case ERadioState::Holding:
		if (!bWant)
		{
			Radio = ERadioState::Lowering;
		}
		else
		{
			RadioAlpha = FMath::Min(RadioAlpha + DeltaTime / Settings->RadioRaiseTime, 1.f);
			Radio = RadioAlpha >= 1.f ? ERadioState::Holding : ERadioState::Raising;
		}
		break;
	case ERadioState::Lowering:
		if (bWant)
		{
			Radio = ERadioState::Raising;
			break;
		}
		RadioAlpha = FMath::Max(RadioAlpha - DeltaTime / Settings->RadioLowerTime, 0.f);
		if (RadioAlpha <= 0.f)
		{
			Radio = ERadioState::Off;
			HeldItem->SetVisibility(false);
			return;
		}
		break;
	}
	PlaceRadio(RadioAlpha);
}

void UBuzFPArmsComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	if (!Settings || !Arms)
	{
		return;
	}

	if (CurrentAction != EBuzArmsAction::None)
	{
		ActionTime += DeltaTime;
		const FBuzArmsActionData* Data = Settings->Actions.Find(CurrentAction);
		const float Rate = Data ? FMath::Max(Data->PlayRate, 0.1f) : 1.f;
		const float AnimTime = ActionTime * Rate;
		if (Data && PendingItem)
		{
			const bool bShown = AnimTime >= Data->ItemShowTime && (Data->ItemHideTime < 0.f || AnimTime < Data->ItemHideTime);
			if (bShown && !HeldItem->IsVisible())
			{
				ShowItem(PendingItem, PendingSocket);
			}
			else if (!bShown && HeldItem->IsVisible())
			{
				HeldItem->SetVisibility(false);
			}
		}
		if (ActionTime >= ActionLength)
		{
			CurrentAction = EBuzArmsAction::None;
			PendingItem = nullptr;
			ShowArms(false);
		}
		return;
	}
	UpdateRadio(DeltaTime);
}
