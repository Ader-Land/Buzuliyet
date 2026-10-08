#pragma once

#include "CoreMinimal.h"
#include "BuzSurvivalTypes.generated.h"

UENUM(BlueprintType)
enum class EBuzItemType : uint8
{
	Generic,
	Food,
	Drink,
	Clothing,
	Fuel,
	Tool,
	KeyItem,
	Deployable
};

/** Four clothing slots from the GDD; the fourth holds the combined hat/boots protection value. */
UENUM(BlueprintType)
enum class EBuzClothingSlot : uint8
{
	Coat,
	Pants,
	Gloves,
	HatBoots,
	Count UMETA(Hidden)
};
