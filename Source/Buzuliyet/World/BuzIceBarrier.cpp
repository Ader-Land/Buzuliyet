#include "World/BuzIceBarrier.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "UObject/ConstructorHelpers.h"

ABuzIceBarrier::ABuzIceBarrier()
{
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	RootComponent = Mesh;
	// Gray-box block until the real ice art exists.
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeFinder(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (CubeFinder.Succeeded())
	{
		Mesh->SetStaticMesh(CubeFinder.Object);
	}
	Mesh->SetCollisionProfileName(TEXT("BlockAll"));
}

void ABuzIceBarrier::BeginPlay()
{
	Super::BeginPlay();
	ApplyState();
}

void ABuzIceBarrier::Open()
{
	bOpen = true;
	ApplyState();
}

void ABuzIceBarrier::Close()
{
	bOpen = false;
	ApplyState();
}

void ABuzIceBarrier::ApplyState()
{
	Mesh->SetVisibility(!bOpen);
	Mesh->SetCollisionEnabled(bOpen ? ECollisionEnabled::NoCollision : ECollisionEnabled::QueryAndPhysics);
}

void ABuzIceBarrier::SerializeSaveState(FArchive& Ar)
{
	Ar << bOpen;
	if (Ar.IsLoading())
	{
		ApplyState();
	}
}
