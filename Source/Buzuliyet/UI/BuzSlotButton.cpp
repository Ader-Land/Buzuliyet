#include "UI/BuzSlotButton.h"

UBuzSlotButton::UBuzSlotButton()
{
	// tiles never take keyboard focus: the inventory screen itself handles arrows, E and Esc
	InitIsFocusable(false);
}

void UBuzSlotButton::Setup(int32 InIndex, bool bInClothing)
{
	Index = InIndex;
	bClothing = bInClothing;
	// Bound here (not in the constructor) so the class default object never carries the binding.
	OnClicked.AddUniqueDynamic(this, &UBuzSlotButton::HandleClicked);
	OnHovered.AddUniqueDynamic(this, &UBuzSlotButton::HandleHovered);
}

void UBuzSlotButton::HandleClicked()
{
	OnSlotClicked.Broadcast(Index, bClothing);
}

void UBuzSlotButton::HandleHovered()
{
	OnSlotHovered.Broadcast(Index, bClothing);
}
