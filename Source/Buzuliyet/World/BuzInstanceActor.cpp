#include "World/BuzInstanceActor.h"

#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"

ABuzInstanceActor::ABuzInstanceActor()
{
	Instances = CreateDefaultSubobject<UHierarchicalInstancedStaticMeshComponent>(TEXT("Instances"));
	RootComponent = Instances;
	Instances->SetMobility(EComponentMobility::Static);
	Instances->SetCollisionProfileName(TEXT("BlockAll"));
}

void ABuzInstanceActor::SetMesh(UStaticMesh* Mesh)
{
	Instances->SetStaticMesh(Mesh);
}

int32 ABuzInstanceActor::AddInstancesFromTransforms(const TArray<FTransform>& Transforms)
{
	Instances->AddInstances(Transforms, /*bShouldReturnIndices*/ false, /*bWorldSpace*/ true);
	return Instances->GetInstanceCount();
}

void ABuzInstanceActor::ClearAllInstances()
{
	Instances->ClearInstances();
}

int32 ABuzInstanceActor::GetInstanceTotal() const
{
	return Instances->GetInstanceCount();
}

void ABuzInstanceActor::SetCullDistance(int32 FarCm)
{
	Instances->InstanceEndCullDistance = FarCm;
}

void ABuzInstanceActor::SetCollisionEnabledForInstances(bool bEnabled)
{
	Instances->SetCollisionEnabled(bEnabled ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
}
