#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "BuzTextTools.generated.h"

class UStringTable;

/** Editor-time helper so the ST_UI string table can be filled from scripts. Does nothing in packaged builds. */
UCLASS()
class BUZULIYET_API UBuzTextTools : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/** Adds or replaces one entry and marks the table dirty. Returns false when the table is null. */
	UFUNCTION(BlueprintCallable, Category = "Text")
	static bool SetStringTableEntry(UStringTable* Table, const FString& Key, const FString& SourceString);
};
