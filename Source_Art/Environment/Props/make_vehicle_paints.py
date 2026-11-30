"""Per-vehicle paint instances (editor): MI_S_PaintSedan / Pickup / Minibus / Tractor, assigned to each vehicle mesh's 'Paint' slot.
Worn, matte, mottled (concrete noise instead of the corrugated roof-metal texture, which read as ribbed sheet metal on a car body).
Run after import_props.py has imported the vehicles. Idempotent."""
import unreal

MD = '/Game/Buzuliyet/Environment/Materials/'
TD = '/Game/Buzuliyet/Environment/Textures/'
lib = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
parent = unreal.load_asset('/Game/Buzuliyet/Environment/M_Surface')


def paint(name, tint, snow=0.9):
    p = MD + name
    inst = unreal.load_asset(p) if lib.does_asset_exist(p) else tools.create_asset(name, MD, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    inst.set_editor_property('parent', parent)
    for slot, suf in (('AlbedoTex', 'D'), ('NormalTex', 'N'), ('ORMTex', 'ORM')):
        mel.set_material_instance_texture_parameter_value(inst, slot, unreal.load_asset(TD + 'T_Concrete_' + suf))
    mel.set_material_instance_scalar_parameter_value(inst, 'Tiling', 0.7)
    mel.set_material_instance_vector_parameter_value(inst, 'Tint', unreal.LinearColor(tint[0], tint[1], tint[2], 1))
    mel.set_material_instance_scalar_parameter_value(inst, 'RoughnessScale', 0.55)
    mel.set_material_instance_scalar_parameter_value(inst, 'NormalStrength', 0.25)
    mel.set_material_instance_scalar_parameter_value(inst, 'SnowResponse', snow)
    mel.set_material_instance_scalar_parameter_value(inst, 'SnowEdgeShift', 0.5)
    mel.set_material_instance_scalar_parameter_value(inst, 'IceResponse', 0.1)
    lib.save_asset(p)
    return inst


PAINT = {'SM_P_Car_Sedan': paint('MI_S_PaintSedan', (0.2, 0.36, 0.4)), 'SM_P_Pickup': paint('MI_S_PaintPickup', (0.66, 0.6, 0.46)),
         'SM_P_Minibus': paint('MI_S_PaintMinibus', (0.74, 0.72, 0.66)), 'SM_P_Tractor': paint('MI_S_PaintTractor', (0.62, 0.2, 0.1))}
for n, inst in PAINT.items():
    m = unreal.load_asset('/Game/Buzuliyet/Environment/Props/' + n)
    for i, s in enumerate(list(m.static_materials)):
        if str(s.material_slot_name).endswith('Paint'):
            m.set_material(i, inst)
    lib.save_asset('/Game/Buzuliyet/Environment/Props/' + n)
# the workshop tractor stands indoors: no snow on its paint or chrome (furnish_interiors.py picks these up by slot name)
paint('MI_I_PaintTractor', (0.62, 0.2, 0.1), snow=0.0)
chrome = unreal.load_asset(MD + 'MI_S_Chrome')
ichrome = unreal.load_asset(MD + 'MI_I_Chrome') if lib.does_asset_exist(MD + 'MI_I_Chrome') else tools.create_asset('MI_I_Chrome', MD, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
ichrome.set_editor_property('parent', parent)
for slot, suf in (('AlbedoTex', 'D'), ('NormalTex', 'N'), ('ORMTex', 'ORM')):
    mel.set_material_instance_texture_parameter_value(ichrome, slot, unreal.load_asset(TD + 'T_RoofMetal_' + suf))
mel.set_material_instance_scalar_parameter_value(ichrome, 'Tiling', 2.0)
mel.set_material_instance_vector_parameter_value(ichrome, 'Tint', unreal.LinearColor(0.82, 0.82, 0.85, 1))
mel.set_material_instance_scalar_parameter_value(ichrome, 'RoughnessScale', 0.25)
mel.set_material_instance_scalar_parameter_value(ichrome, 'SnowResponse', 0.0)
mel.set_material_instance_scalar_parameter_value(ichrome, 'IceResponse', 0.0)
lib.save_asset(MD + 'MI_I_Chrome')
print('vehicle paints ready')
