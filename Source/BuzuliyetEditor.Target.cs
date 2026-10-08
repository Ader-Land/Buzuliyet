using UnrealBuildTool;
using System.Collections.Generic;

public class BuzuliyetEditorTarget : TargetRules
{
	public BuzuliyetEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("Buzuliyet");
	}
}
