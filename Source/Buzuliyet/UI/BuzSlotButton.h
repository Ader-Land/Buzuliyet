#pragma once

#include "CoreMinimal.h"
#include "Components/Button.h"
#include "BuzSlotButton.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FBuzSlotClicked, int32, Index, bool, bClothing);

/** A button that remembers which inventory or clothing slot it represents. */
UCLASS()
class BUZULIYET_API UBuzSlotButton : public UButton
{
	GENERATED_BODY()

public:
	UBuzSlotButton();

	void Setup(int32 InIndex, bool bInClothing);

	UPROPERTY(BlueprintAssignable)
	FBuzSlotClicked OnSlotClicked;

	/** Fired when the mouse enters the button (menus select on hover). */
	UPROPERTY(BlueprintAssignable)
	FBuzSlotClicked OnSlotHovered;

private:
	UFUNCTION()
	void HandleClicked();

	UFUNCTION()
	void HandleHovered();

	int32 Index = 0;
	bool bClothing = false;
};
