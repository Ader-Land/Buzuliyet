#include "Save/BuzSaveable.h"

const FName IBuzSaveable::RuntimeTag(TEXT("BuzRuntime"));
const FString IBuzSaveable::IdTagPrefix(TEXT("BuzId:"));

FString IBuzSaveable::GetSaveId() const
{
	const UObject* Self = _getUObject();
	if (const AActor* Actor = Cast<AActor>(Self))
	{
		// A level actor that was destroyed and respawned keeps its original id through a tag.
		for (const FName& Tag : Actor->Tags)
		{
			const FString TagString = Tag.ToString();
			if (TagString.StartsWith(IdTagPrefix))
			{
				return TagString.RightChop(IdTagPrefix.Len());
			}
		}
	}
	return Self ? Self->GetName() : FString();
}
