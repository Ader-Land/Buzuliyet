#include "UI/BuzText.h"

#include "Internationalization/StringTableRegistry.h"

namespace BuzText
{
	static const FName TableId(TEXT("/Game/Buzuliyet/UI/ST_UI.ST_UI"));

	FText Get(const TCHAR* Key)
	{
		return FText::FromStringTable(TableId, Key);
	}

	FText Format(const TCHAR* Key, const FText& Arg0)
	{
		return FText::Format(Get(Key), Arg0);
	}
}
