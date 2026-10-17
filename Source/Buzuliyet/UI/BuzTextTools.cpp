#include "UI/BuzTextTools.h"

#include "Internationalization/StringTable.h"
#include "Internationalization/StringTableCore.h"

bool UBuzTextTools::SetStringTableEntry(UStringTable* Table, const FString& Key, const FString& SourceString)
{
#if WITH_EDITOR
	if (!Table)
	{
		return false;
	}
	Table->Modify();
	Table->GetMutableStringTable()->SetSourceString(Key, SourceString);
	Table->MarkPackageDirty();
	return true;
#else
	return false;
#endif
}
