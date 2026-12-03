#include "World/BuzNote.h"

#include "Components/StaticMeshComponent.h"
#include "Core/BuzuliyetPlayerController.h"
#include "GameFramework/Pawn.h"
#include "UI/BuzText.h"

ABuzNote::ABuzNote()
{
	PrimaryActorTick.bCanEverTick = false;
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	RootComponent = Mesh;
	// only the interaction ray needs to find it; a sheet of paper must not stop the player
	Mesh->SetCollisionProfileName(TEXT("BlockAll"));
	Mesh->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
}

FText ABuzNote::GetInteractionLabel_Implementation(AActor* Interactor) const
{
	return BuzText::Get(TEXT("Interact_Read"));
}

void ABuzNote::Interact_Implementation(AActor* Interactor)
{
	const APawn* Pawn = Cast<APawn>(Interactor);
	if (ABuzuliyetPlayerController* PC = Pawn ? Cast<ABuzuliyetPlayerController>(Pawn->GetController()) : nullptr)
	{
		PC->OpenNote(TitleKey, BodyKey);
	}
}
