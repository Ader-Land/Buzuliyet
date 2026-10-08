#include "Survival/BuzItemDefinition.h"

#include "UI/BuzText.h"

FText UBuzItemDefinition::GetDisplayName() const
{
	return NameKey.IsNone() ? FText::GetEmpty() : BuzText::Get(*NameKey.ToString());
}
