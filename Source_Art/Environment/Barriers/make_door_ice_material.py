"""MI_DoorIce (editor): rime-white, slightly glossy ice for the frozen-door strips (SM_DoorIce_*). M_Ice reads as a
dark blue pipe in a door's shade; the player has to notice that the door is iced shut. Idempotent."""
import unreal

P = '/Game/Buzuliyet/Environment/Materials/MI_DoorIce'
lib = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
TD = '/Game/Buzuliyet/Environment/Textures/'

inst = unreal.load_asset(P) if lib.does_asset_exist(P) else tools.create_asset(
    'MI_DoorIce', '/Game/Buzuliyet/Environment/Materials', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
inst.set_editor_property('parent', unreal.load_asset('/Game/Buzuliyet/Environment/M_Surface'))
for slot, suf in (('AlbedoTex', 'D'), ('NormalTex', 'N'), ('ORMTex', 'ORM')):
    mel.set_material_instance_texture_parameter_value(inst, slot, unreal.load_asset(TD + 'T_Snow_' + suf))
mel.set_material_instance_scalar_parameter_value(inst, 'Tiling', 6.0)
mel.set_material_instance_vector_parameter_value(inst, 'Tint', unreal.LinearColor(0.80, 0.90, 1.0, 1.0))
mel.set_material_instance_scalar_parameter_value(inst, 'RoughnessScale', 0.35)
mel.set_material_instance_scalar_parameter_value(inst, 'NormalStrength', 1.5)
# the strip is the ice itself: no extra world-space snow or glaze on top
mel.set_material_instance_scalar_parameter_value(inst, 'SnowResponse', 0.0)
mel.set_material_instance_scalar_parameter_value(inst, 'IceResponse', 0.0)
lib.save_asset(P)
for n in ('SM_DoorIce_Edge', 'SM_DoorIce_Sill'):
    p = '/Game/Buzuliyet/Environment/Barriers/' + n
    m = unreal.load_asset(p)
    m.set_material(0, inst)
    lib.save_asset(p)
print('MI_DoorIce ready')
