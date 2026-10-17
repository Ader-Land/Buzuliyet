#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BuzSign.generated.h"

class UStaticMeshComponent;
class UMaterialInterface;
class UTexture2D;

/**
 * A shop or street sign. The lettering is a texture rendered from the ST_UI string (TextKey) by
 * Source_Art/Environment/Signs/render_signs.py, because the editor's text-render fonts lack Turkish letters.
 * The face looks along the actor's +X axis. A sign shows only what the place is (never a town name, never a
 * pointer to an objective).
 */
UCLASS()
class BUZULIYET_API ABuzSign : public AActor
{
	GENERATED_BODY()

public:
	ABuzSign();

	virtual void OnConstruction(const FTransform& Transform) override;

	/** Key in ST_UI this lettering was rendered from (kept so the texture can be regenerated). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Sign")
	FName TextKey;

	/** Lettering texture (transparent background, 8:1). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Sign")
	TObjectPtr<UTexture2D> TextTexture;

	/** Parent material with a texture parameter called "Lettering". */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Sign")
	TObjectPtr<UMaterialInterface> FaceMaterial;

	/** Width of the lettering in cm; the height is an eighth of it, matching the 8:1 texture. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Sign", meta = (ClampMin = "10.0"))
	float FaceWidth = 300.f;

	/** Draw a backing board of BoardSize (width, height in cm); off when the building already has a board. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Sign")
	bool bDrawBoard = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Sign")
	FVector2D BoardSize = FVector2D(300.f, 60.f);

protected:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Sign")
	TObjectPtr<UStaticMeshComponent> Board;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Sign")
	TObjectPtr<UStaticMeshComponent> Face;
};
