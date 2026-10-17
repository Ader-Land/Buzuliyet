#include "World/BuzSign.h"

#include "Components/SceneComponent.h"
#include "Math/RotationMatrix.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"

ABuzSign::ABuzSign()
{
	USceneComponent* Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent = Root;

	Board = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Board"));
	Board->SetupAttachment(Root);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeFinder(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (CubeFinder.Succeeded())
	{
		Board->SetStaticMesh(CubeFinder.Object);
	}
	Board->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Board->SetVisibility(false);

	Face = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Face"));
	Face->SetupAttachment(Root);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> PlaneFinder(TEXT("/Engine/BasicShapes/Plane.Plane"));
	if (PlaneFinder.Succeeded())
	{
		Face->SetStaticMesh(PlaneFinder.Object);
	}
	Face->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Face->SetCastShadow(false);
	// The engine plane faces +Z and its U axis follows mesh X. Map mesh X to world -Y (so the text reads left to right when seen from +X),
	// mesh Y to world -Z and the normal to +X, a little in front of the board.
	Face->SetRelativeLocation(FVector(2.5f, 0.f, 0.f));
	Face->SetRelativeRotation(FRotationMatrix::MakeFromXZ(FVector(0.f, -1.f, 0.f), FVector(1.f, 0.f, 0.f)).Rotator());
}

void ABuzSign::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);

	if (FaceMaterial && TextTexture)
	{
		UMaterialInstanceDynamic* Mid = UMaterialInstanceDynamic::Create(FaceMaterial, this);
		Mid->SetTextureParameterValue(TEXT("Lettering"), TextTexture);
		Face->SetMaterial(0, Mid);
	}
	// The plane is 100 x 100 cm: mesh X is the width, mesh Y the height (an eighth of the width).
	Face->SetRelativeScale3D(FVector(FaceWidth / 100.f, FaceWidth / 800.f, 1.f));
	Face->SetVisibility(TextTexture != nullptr);

	Board->SetVisibility(bDrawBoard);
	if (bDrawBoard)
	{
		// The cube is 100 cm: X is the board thickness, Y the width, Z the height.
		Board->SetRelativeScale3D(FVector(0.04f, BoardSize.X / 100.f, BoardSize.Y / 100.f));
	}
}
