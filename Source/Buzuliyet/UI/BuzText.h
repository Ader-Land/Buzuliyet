#pragma once

#include "CoreMinimal.h"

/**
 * Player-facing text lives in the ST_UI string table (Turkish values, English keys), never in code.
 */
namespace BuzText
{
	BUZULIYET_API FText Get(const TCHAR* Key);
	BUZULIYET_API FText Format(const TCHAR* Key, const FText& Arg0);
}
