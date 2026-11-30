import unreal, glob, os

SRC = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Props\FBX"
DST = '/Game/Buzuliyet/Environment/Props'
MD = '/Game/Buzuliyet/Environment/Materials/'
TD = '/Game/Buzuliyet/Environment/Textures/'
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
parent = unreal.load_asset('/Game/Buzuliyet/Environment/M_Surface')


def mi(name, tex, tiling, tint, rough=1.0, snow=0.5, ice=0.0, shift=0.5):
    p = MD + name
    inst = unreal.load_asset(p) if lib.does_asset_exist(p) else tools.create_asset(name, MD, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    inst.set_editor_property('parent', parent)
    for slot, suf in (('AlbedoTex', 'D'), ('NormalTex', 'N'), ('ORMTex', 'ORM')):
        mel.set_material_instance_texture_parameter_value(inst, slot, unreal.load_asset(TD + 'T_%s_%s' % (tex, suf)))
    mel.set_material_instance_scalar_parameter_value(inst, 'Tiling', tiling)
    mel.set_material_instance_vector_parameter_value(inst, 'Tint', unreal.LinearColor(tint[0], tint[1], tint[2], 1))
    mel.set_material_instance_scalar_parameter_value(inst, 'RoughnessScale', rough)
    mel.set_material_instance_scalar_parameter_value(inst, 'SnowResponse', snow)
    mel.set_material_instance_scalar_parameter_value(inst, 'SnowEdgeShift', shift)
    mel.set_material_instance_scalar_parameter_value(inst, 'IceResponse', ice)
    lib.save_asset(p)
    return p


SLOT = {
    'Paint': mi('MI_S_CarPaint', 'RoofMetal', 1.5, (0.55, 0.25, 0.2), 0.5, 0.9, 0.2),
    'Glass': '/Game/Buzuliyet/Environment/M_Glass',
    'Metal': MD + 'MI_S_Metal',
    'Rubber': mi('MI_S_Rubber', 'Concrete', 1.0, (0.06, 0.06, 0.06), 1.0, 0.4),
    'Wood': MD + 'MI_S_Wood',
    'Stone': MD + 'MI_S_Stone',
    'Concrete': MD + 'MI_S_Concrete',
    'Light': MD + 'MI_S_PlasterWhite',
    'Plaster': MD + 'MI_S_PlasterCream',
    'Chrome': mi('MI_S_Chrome', 'RoofMetal', 2.0, (0.82, 0.82, 0.85), 0.25, 0.4),
    'TailRed': mi('MI_S_TailRed', 'Plaster', 1.0, (0.5, 0.04, 0.03), 0.3, 0.0),
    'Amber': mi('MI_S_Amber', 'Plaster', 1.0, (0.75, 0.42, 0.06), 0.3, 0.0),
    'Interior': mi('MI_S_Interior', 'Concrete', 1.0, (0.05, 0.05, 0.055), 0.9, 0.0),
}
ONLY = globals().get('ONLY')   # optional list of FBX names to import (exec with {'ONLY': [...]})
tasks = []
for f in sorted(glob.glob(os.path.join(SRC, '*.fbx'))):
    if ONLY and os.path.splitext(os.path.basename(f))[0] not in ONLY:
        continue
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
    sm.set_editor_property('build_nanite', False if 'Car_Sedan' in f or 'Pickup' in f or 'Minibus' in f or 'Tractor' in f else True)   # vehicles carry translucent glass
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
    print(m.get_name(), '%.1f x %.1f x %.1f' % (b.x * 2 / 100, b.y * 2 / 100, b.z * 2 / 100), 'convex', len(g.get_editor_property('convex_elems')))
