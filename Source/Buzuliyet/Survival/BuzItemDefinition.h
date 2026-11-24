#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "Survival/BuzSurvivalTypes.h"
#include "BuzItemDefinition.generated.h"

class UStaticMesh;
class UTexture2D;

/** Static description of an item type. One DA_Item_* asset per item. */
UCLASS(BlueprintType)
class BUZULIYET_API UBuzItemDefinition : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	virtual FPrimaryAssetId GetPrimaryAssetId() const override
	{
		return FPrimaryAssetId(TEXT("BuzItem"), GetFName());
	}

	/** Key of the player-facing name in the ST_UI string table (e.g. Item_Coat). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item")
	FName NameKey;

	/** Localized name resolved from the string table. */
	UFUNCTION(BlueprintPure, Category = "Item")
	FText GetDisplayName() const;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item")
	EBuzItemType ItemType = EBuzItemType::Generic;

	/** Items per inventory slot. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item", meta = (ClampMin = "1"))
	int32 MaxStack = 1;

	/** Inventory icon (white on transparent; tinted by the UI). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item")
	TObjectPtr<UTexture2D> Icon;

	/** Key of a one-line description in ST_UI (Araz's own words), shown in the inventory detail panel. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item")
	FName DescriptionKey;

	/** Mesh used when the item lies in the world. A gray-box cube is used when empty. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item")
	TObjectPtr<UStaticMesh> WorldMesh;

	/** Deployable items spawn this actor in front of the player when used (e.g. the gas stove). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Deploy", meta = (EditCondition = "ItemType == EBuzItemType::Deployable"))
	TSubclassOf<AActor> DeployActorClass;

	// Clothing
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Clothing", meta = (EditCondition = "ItemType == EBuzItemType::Clothing"))
	EBuzClothingSlot ClothingSlot = EBuzClothingSlot::Coat;

	/** Heat-loss reduction, 0-1 (GDD: coat 0.25, pants 0.15, gloves 0.10, hat/boots 0.14). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Clothing", meta = (ClampMin = "0.0", ClampMax = "1.0", EditCondition = "ItemType == EBuzItemType::Clothing"))
	float ClothingProtection = 0.f;

	/** Burn time one unit adds to a fire source (GDD: one firewood burns about 3 minutes). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Fuel", meta = (ClampMin = "0.0", EditCondition = "ItemType == EBuzItemType::Fuel"))
	float FuelBurnSeconds = 0.f;

	/** Items with charges (e.g. a lighter) are never stacked and carry their remaining uses in the inventory slot. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item", meta = (ClampMin = "0"))
	int32 MaxCharges = 0;

	/** New copies start with 0 charges instead of MaxCharges (e.g. a gas stove that holds no fuel yet). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item")
	bool bStartsWithoutCharges = false;

	/** When set, the item can be cooked/heated on a fire into this result (and cannot be used raw). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cooking")
	TObjectPtr<UBuzItemDefinition> CookResult;

	/** Seconds of burning fire needed to produce CookResult. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cooking", meta = (ClampMin = "0.0"))
	float CookSeconds = 0.f;

	/** Item left behind after this one is consumed (e.g. an empty cup after drinking). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item")
	TObjectPtr<UBuzItemDefinition> ReplacementOnUse;

	// Consumables
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Consumable", meta = (EditCondition = "ItemType == EBuzItemType::Food"))
	float HungerRestore = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Consumable", meta = (EditCondition = "ItemType == EBuzItemType::Drink"))
	float ThirstRestore = 0.f;
};
