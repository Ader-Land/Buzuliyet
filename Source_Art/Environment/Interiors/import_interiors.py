"""Imports the interior furniture FBX files (SM_I_*) with snow-free material instances (editor)."""
import unreal, glob, os

SRC = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Interiors\FBX"
DST = '/Game/Buzuliyet/Environment/Interiors'
MD = '/Game/Buzuliyet/Environment/Materials/'
TD = '/Game/Buzuliyet/Environment/Textures/'
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
parent = unreal.load_asset('/Game/Buzuliyet/Environment/M_Surface')


def mi(name, tex, tiling, tint, rough=1.0):
    p = MD + name
    inst = unreal.load_asset(p) if lib.does_asset_exist(p) else tools.create_asset(name, MD, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    inst.set_editor_property('parent', parent)
    for slot, suf in (('AlbedoTex', 'D'), ('NormalTex', 'N'), ('ORMTex', 'ORM')):
        mel.set_material_instance_texture_parameter_value(inst, slot, unreal.load_asset(TD + 'T_%s_%s' % (tex, suf)))
    mel.set_material_instance_scalar_parameter_value(inst, 'Tiling', tiling)
    mel.set_material_instance_vector_parameter_value(inst, 'Tint', unreal.LinearColor(tint[0], tint[1], tint[2], 1))
    mel.set_material_instance_scalar_parameter_value(inst, 'RoughnessScale', rough)
    # furniture stands indoors, so no world-space snow or ice on it
    mel.set_material_instance_scalar_parameter_value(inst, 'SnowResponse', 0.0)
    mel.set_material_instance_scalar_parameter_value(inst, 'IceResponse', 0.0)
    lib.save_asset(p)
    return p


SLOT = {
    'Paint': mi('MI_I_Paint', 'RoofMetal', 1.5, (0.5, 0.25, 0.2), 0.6),
    'Glass': '/Game/Buzuliyet/Environment/M_Glass',
    'Metal': mi('MI_I_Metal', 'Concrete', 1.5, (0.62, 0.64, 0.68), 0.55),
    'Rubber': mi('MI_I_Rubber', 'Concrete', 1.0, (0.05, 0.05, 0.05), 1.0),
    'Wood': mi('MI_I_Wood', 'Wood', 2.0, (0.9, 0.75, 0.55), 0.9),
    'WoodDark': mi('MI_I_WoodDark', 'Wood', 2.0, (0.45, 0.32, 0.22), 0.9),
    'Stone': mi('MI_I_Stone', 'Stone', 1.0, (0.6, 0.6, 0.58), 0.8),
    'Concrete': mi('MI_I_Concrete', 'Concrete', 1.0, (0.7, 0.7, 0.68), 1.0),
    'Light': mi('MI_I_Light', 'Plaster', 1.0, (1.0, 0.95, 0.75), 1.0),
    'Plaster': mi('MI_I_Plaster', 'Plaster', 1.0, (0.85, 0.8, 0.7), 1.0),
    'Fabric': mi('MI_I_Fabric', 'Plaster', 3.0, (0.45, 0.2, 0.18), 1.0),
    'Green': mi('MI_I_Green', 'Plaster', 1.0, (0.4, 0.6, 0.52), 0.8),
    'White': mi('MI_I_White', 'Plaster', 1.0, (0.92, 0.92, 0.9), 0.7),
}
tasks = []
for f in sorted(glob.glob(os.path.join(SRC, '*.fbx'))):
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
    t.set_editor_property('filename', f)
    t.set_editor_property('destination_path', DST)
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', False)
    t.set_editor_property('options', ui)
    tasks.append(t)
tools.import_asset_tasks(tasks)

for p in lib.list_assets(DST):
    m = unreal.load_asset(p)
    if not isinstance(m, unreal.StaticMesh):
        continue
    for i, s in enumerate(list(m.static_materials)):
        n = str(s.material_slot_name)
        if n in SLOT:
            m.set_material(i, unreal.load_asset(SLOT[n]))
    lib.save_asset(p)
    b = m.get_bounds().box_extent
    g = m.get_editor_property('body_setup').get_editor_property('agg_geom')
    print(m.get_name(), '%.2f x %.2f x %.2f' % (b.x * 2 / 100, b.y * 2 / 100, b.z * 2 / 100), 'convex', len(g.get_editor_property('convex_elems')))
