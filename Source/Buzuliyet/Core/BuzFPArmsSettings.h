#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "Interaction/BuzArmsTypes.h"
#include "BuzFPArmsSettings.generated.h"

class UAnimSequence;
class UBuzItemDefinition;
class USkeletalMesh;

/** One first-person action: which animation, how fast, and how the held item rides in the hand. */
USTRUCT(BlueprintType)
struct FBuzArmsActionData
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Arms")
	TObjectPtr<UAnimSequence> Animation;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Arms", meta = (ClampMin = "0.1"))
	float PlayRate = 1.f;

	/** Hand bone the item attaches to (prop_r or prop_l). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Arms")
	FName ItemSocket = TEXT("prop_r");

	/** Seconds into the animation when the item appears in the hand (the grip of a pickup). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Arms", meta = (ClampMin = "0.0"))
	float ItemShowTime = 0.f;

	/** Seconds into the animation when the item leaves the hand; negative keeps it to the end. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Arms")
	float ItemHideTime = -1.f;
};

/**
 * First-person arms (DA_FPArms): the sleeve and hand meshes that follow the clothing, one animation per action, the radio
 * hold, and how items sit in the grip. Arms are only shown while an action plays (GDD "Varlik listesi", 2026-11-26).
 */
UCLASS(BlueprintType)
class BUZULIYET_API UBuzFPArmsSettings : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	/** Loaded from /Game/Buzuliyet/Characters/FPArms/DA_FPArms. */
	static const UBuzFPArmsSettings* Get();

	/**
	 * Draw the sleeves and hands. Off by decision (GDD 2026-11-29): only the used item is shown; the hidden arm skeleton
	 * still animates and carries it.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Meshes")
	bool bShowArms = false;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Meshes")
	TObjectPtr<USkeletalMesh> SweaterArms;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Meshes")
	TObjectPtr<USkeletalMesh> CoatArms;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Meshes")
	TObjectPtr<USkeletalMesh> BareHands;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Meshes")
	TObjectPtr<USkeletalMesh> GloveHands;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Actions")
	TMap<EBuzArmsAction, FBuzArmsActionData> Actions;

	// ---- radio: shown at the left screen edge while a broadcast plays, if Araz carries it (no arm pose: GDD 2026-11-29)
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio")
	TObjectPtr<UBuzItemDefinition> RadioItem;

	/** Where the radio rests while held, relative to the camera (X forward, Y right, Z up; cm). Kept flat and to the side. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio")
	FTransform RadioHeldTransform = FTransform(FRotator(0.f, 90.f, 0.f), FVector(55.f, -41.f, -30.f));

	/** How far below the held spot the radio starts and ends, so it slides in from the bottom edge. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio", meta = (ClampMin = "0.0"))
	float RadioLoweredDrop = 18.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio", meta = (ClampMin = "0.05"))
	float RadioRaiseTime = 0.45f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio", meta = (ClampMin = "0.05"))
	float RadioLowerTime = 0.45f;

	/** Gentle up-down drift of the held radio (cm), so it does not look glued to the lens. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio", meta = (ClampMin = "0.0"))
	float RadioSway = 0.25f;

	// ---- how an item sits in the grip (prop bones point out of the thumb side; items are modelled base-down)
	/** Rotation from the prop bone to an item's frame (item X forward along the fingers, Z out of the thumb side). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Grip")
	FRotator GripRotationRight = FRotator::ZeroRotator;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Grip")
	FRotator GripRotationLeft = FRotator::ZeroRotator;

	/** The fist closes around this fraction of an item's height (0 = its base, 0.5 = its middle). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Grip", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float GripHeight = 0.45f;

	/** How far (cm) an item stays sunk into the curled fingers when it is pushed out onto the palm. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Grip", meta = (ClampMin = "0.0"))
	float GripSink = 1.5f;

	/** Uniform scale of the hand-held copy (item meshes are slightly oversized for legibility on shelves). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Grip", meta = (ClampMin = "0.1"))
	float HeldItemScale = 1.f;

	/**
	 * Scale towards the camera for first-person primitives, so the arms cut less into walls (UE first-person rendering).
	 * Not below ~0.7: the near clip plane is 10 cm, and at 0.25 a radio held 28 cm from the eye was clipped away.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "View", meta = (ClampMin = "0.05", ClampMax = "1.0"))
	float FirstPersonScale = 0.75f;
};
