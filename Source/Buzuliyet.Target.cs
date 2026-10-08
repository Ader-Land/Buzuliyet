using UnrealBuildTool;
using System.Collections.Generic;

public class BuzuliyetTarget : TargetRules
{
	public BuzuliyetTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("Buzuliyet");
	}
}
