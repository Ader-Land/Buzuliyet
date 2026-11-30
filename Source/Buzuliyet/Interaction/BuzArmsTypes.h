#pragma once

#include "CoreMinimal.h"
#include "BuzArmsTypes.generated.h"

class UStaticMesh;

/** What the first-person arms do for an interaction (they are hidden the rest of the time). */
UENUM(BlueprintType)
enum class EBuzArmsAction : uint8
{
	None,
	/** Reach out, grip, pull back; the item appears in the hand at the grip. */
	Pickup,
	/** The same reach with the item in hand from the start; it is let go at the grip (fuel into a stove, food on it). */
	Place,
	LightFire,
	Drink,
	Pour,
	LieDown
};

/** An interactable's answer to "what do the hands do": the action and the item mesh shown in the hand, if any. */
USTRUCT(BlueprintType)
struct FBuzArmsRequest
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Arms")
	EBuzArmsAction Action = EBuzArmsAction::None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Arms")
	TObjectPtr<UStaticMesh> HeldMesh = nullptr;

	FBuzArmsRequest() = default;
	FBuzArmsRequest(EBuzArmsAction InAction, UStaticMesh* InMesh) : Action(InAction), HeldMesh(InMesh) {}
};
