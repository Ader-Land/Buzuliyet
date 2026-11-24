#include "Core/BuzGameInstance.h"

#include "Kismet/GameplayStatics.h"

const TCHAR* UBuzGameInstance::TownMap = TEXT("/Game/Buzuliyet/Maps/L_Town");
const TCHAR* UBuzGameInstance::MenuMap = TEXT("/Game/Buzuliyet/Maps/L_MainMenu");

void UBuzGameInstance::StartNewGame()
{
	bContinueRequested = false;
	UGameplayStatics::OpenLevel(this, FName(TownMap));
}

void UBuzGameInstance::ContinueGame()
{
	bContinueRequested = true;
	UGameplayStatics::OpenLevel(this, FName(TownMap));
}

void UBuzGameInstance::ReturnToMainMenu()
{
	bContinueRequested = false;
	UGameplayStatics::OpenLevel(this, FName(MenuMap));
}
