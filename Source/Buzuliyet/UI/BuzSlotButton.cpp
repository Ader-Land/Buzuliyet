#include "UI/BuzSlotButton.h"

UBuzSlotButton::UBuzSlotButton()
{
}

void UBuzSlotButton::Setup(int32 InIndex, bool bInClothing)
{
	Index = InIndex;
	bClothing = bInClothing;
	// Bound here (not in the constructor) so the class default object never carries the binding.
	OnClicked.AddUniqueDynamic(this, &UBuzSlotButton::HandleClicked);
}

void UBuzSlotButton::HandleClicked()
{
	OnSlotClicked.Broadcast(Index, bClothing);
}
