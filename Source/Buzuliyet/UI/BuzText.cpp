#include "UI/BuzText.h"

#include "Internationalization/StringTableRegistry.h"

namespace BuzText
{
	static const FName TableId(TEXT("/Game/Buzuliyet/UI/ST_UI.ST_UI"));

	FText Get(const TCHAR* Key)
	{
		// fully load on first use: formatted texts read the entry at once and would keep the missing-entry marker
		return FText::FromStringTable(TableId, Key, EStringTableLoadingPolicy::FindOrFullyLoad);
	}

	FText Format(const TCHAR* Key, const FText& Arg0)
	{
		return FText::Format(Get(Key), Arg0);
	}
}
