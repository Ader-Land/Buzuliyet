#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BuzInstanceActor.generated.h"

class UHierarchicalInstancedStaticMeshComponent;
class UStaticMesh;

/**
 * Holds many copies of one static mesh (trees, rocks, fence posts). The editor-side tools fill it with
 * AddInstancesFromTransforms; the instances are saved with the level.
 */
UCLASS()
class BUZULIYET_API ABuzInstanceActor : public AActor
{
	GENERATED_BODY()

public:
	ABuzInstanceActor();

	UFUNCTION(BlueprintCallable, Category = "Instances")
	void SetMesh(UStaticMesh* Mesh);

	UFUNCTION(BlueprintCallable, Category = "Instances")
	int32 AddInstancesFromTransforms(const TArray<FTransform>& Transforms);

	UFUNCTION(BlueprintCallable, Category = "Instances")
	void ClearAllInstances();

	UFUNCTION(BlueprintPure, Category = "Instances")
	int32 GetInstanceTotal() const;

	/** Distance in cm beyond which instances are culled; 0 keeps them visible. */
	UFUNCTION(BlueprintCallable, Category = "Instances")
	void SetCullDistance(int32 FarCm);

	UFUNCTION(BlueprintCallable, Category = "Instances")
	void SetCollisionEnabledForInstances(bool bEnabled);

protected:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Instances")
	TObjectPtr<UHierarchicalInstancedStaticMeshComponent> Instances;
};
