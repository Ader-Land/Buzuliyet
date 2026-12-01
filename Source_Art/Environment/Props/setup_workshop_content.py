"""Phase 6.D content in the editor (idempotent, small): the workshop props (garage door, ice crust, ladder, roof hatch, chain) from workshop_kit.py
with their materials (the door gets its own worn paint, the crust the door-ice material)."""
import unreal, os

ROOT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art"
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
MD = '/Game/Buzuliyet/Environment/Materials/'
TD = '/Game/Buzuliyet/Environment/Textures/'
PROPS = '/Game/Buzuliyet/Environment/Props'


def import_fbx(path, dst):
    ui = unreal.FbxImportUI()
    ui.set_editor_property('import_mesh', True)
    ui.set_editor_property('import_as_skeletal', False)
    ui.set_editor_property('import_materials', False)
    ui.set_editor_property('import_textures', False)
    ui.set_editor_property('automated_import_should_detect_type', False)
    ui.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_STATIC_MESH)
    sm = ui.static_mesh_import_data
    sm.set_editor_property('import_uniform_scale', 1.0)
    sm.set_editor_property('combine_meshes', False)
    sm.set_editor_property('auto_generate_collision', True)
    sm.set_editor_property('build_nanite', False)
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', path)
    t.set_editor_property('destination_path', dst)
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', False)
    t.set_editor_property('options', ui)
    return t


# the garage door's worn paint (as the vehicle paints: concrete noise, matte)
parent = unreal.load_asset('/Game/Buzuliyet/Environment/M_Surface')
p = MD + 'MI_S_PaintGarage'
inst = unreal.load_asset(p) if lib.does_asset_exist(p) else tools.create_asset('MI_S_PaintGarage', MD, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
inst.set_editor_property('parent', parent)
for slot, suf in (('AlbedoTex', 'D'), ('NormalTex', 'N'), ('ORMTex', 'ORM')):
    mel.set_material_instance_texture_parameter_value(inst, slot, unreal.load_asset(TD + 'T_Concrete_' + suf))
mel.set_material_instance_scalar_parameter_value(inst, 'Tiling', 0.8)
mel.set_material_instance_vector_parameter_value(inst, 'Tint', unreal.LinearColor(0.2, 0.3, 0.26, 1))
mel.set_material_instance_scalar_parameter_value(inst, 'RoughnessScale', 0.6)
mel.set_material_instance_scalar_parameter_value(inst, 'NormalStrength', 0.25)
mel.set_material_instance_scalar_parameter_value(inst, 'SnowResponse', 0.8)
mel.set_material_instance_scalar_parameter_value(inst, 'SnowEdgeShift', 0.5)
mel.set_material_instance_scalar_parameter_value(inst, 'IceResponse', 0.1)
lib.save_asset(p)

NAMES = ['SM_P_GarageDoor', 'SM_P_GarageIce', 'SM_P_Ladder', 'SM_P_RoofHatch', 'SM_P_Chain']
tools.import_asset_tasks([import_fbx(os.path.join(ROOT, 'Environment', 'Props', 'FBX', n + '.fbx'), PROPS) for n in NAMES])
SSLOT = {'Paint': MD + 'MI_S_CarPaint', 'Glass': '/Game/Buzuliyet/Environment/M_Glass', 'Metal': MD + 'MI_S_Metal', 'Rubber': MD + 'MI_S_Rubber', 'Wood': MD + 'MI_S_Wood',
         'Stone': MD + 'MI_S_Stone', 'Concrete': MD + 'MI_S_Concrete', 'Light': MD + 'MI_S_PlasterWhite', 'Plaster': MD + 'MI_S_PlasterCream'}
for n in NAMES:
    m = unreal.load_asset(PROPS + '/' + n)
    for i, s in enumerate(list(m.static_materials)):
        k = str(s.material_slot_name)
        if n == 'SM_P_GarageIce':
            m.set_material(i, unreal.load_asset(MD + 'MI_DoorIce'))
        elif n == 'SM_P_GarageDoor' and k == 'Paint':
            m.set_material(i, unreal.load_asset(MD + 'MI_S_PaintGarage'))
        elif k in SSLOT:
            m.set_material(i, unreal.load_asset(SSLOT[k]))
    lib.save_asset(PROPS + '/' + n)
    b = m.get_bounds().box_extent
    print(n, round(b.x * 2 / 100, 2), round(b.y * 2 / 100, 2), round(b.z * 2 / 100, 2))
print('workshop content ready')
