#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interaction/BuzInteractable.h"
#include "BuzSnowSource.generated.h"

class UBuzItemDefinition;
class UStaticMeshComponent;

/** A place with snow (window sill, drift). Interacting fills an empty container with snow. */
UCLASS()
class BUZULIYET_API ABuzSnowSource : public AActor, public IBuzInteractable
{
	GENERATED_BODY()

public:
	ABuzSnowSource();

	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual FText GetInteractionLabel_Implementation(AActor* Interactor) const override;
	virtual void Interact_Implementation(AActor* Interactor) override;
	virtual FBuzArmsRequest GetArmsRequest_Implementation(AActor* Interactor) const override;

	/** Container the player must carry. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Snow")
	TObjectPtr<UBuzItemDefinition> EmptyContainer;

	/** What the empty container becomes once filled. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Snow")
	TObjectPtr<UBuzItemDefinition> FilledContainer;

protected:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Snow")
	TObjectPtr<UStaticMeshComponent> Mesh;
};
