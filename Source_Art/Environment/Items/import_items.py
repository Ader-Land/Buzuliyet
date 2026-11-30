"""Imports SM_Item_* (items_kit.py) with snow-free material instances and hooks them up (editor). Idempotent.
- each DA_Item_* gets its WorldMesh (pickups take their look from it)
- BP_GasStove (the deployed camping stove) gets SM_Item_GasStove at scale 1"""
import unreal, glob, os

SRC = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Items\FBX"
DST = '/Game/Buzuliyet/Environment/Items'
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
    # items lie indoors or get carried: no world-space snow or ice on them
    mel.set_material_instance_scalar_parameter_value(inst, 'SnowResponse', 0.0)
    mel.set_material_instance_scalar_parameter_value(inst, 'IceResponse', 0.0)
    lib.save_asset(p)
    return p


SLOT = {
    'Iron': mi('MI_I_Iron', 'RoofMetal', 2.0, (0.09, 0.09, 0.1), 0.75),
    'Enamel': mi('MI_I_Enamel', 'Plaster', 1.0, (0.88, 0.85, 0.76), 0.35),
    'EnamelBlue': mi('MI_I_EnamelBlue', 'Plaster', 1.0, (0.14, 0.28, 0.58), 0.35),
    'Brass': mi('MI_I_Brass', 'RoofMetal', 2.0, (0.8, 0.58, 0.28), 0.45),
    'Metal': MD + 'MI_I_Metal',
    'Bark': mi('MI_I_Bark', 'Rock', 4.0, (0.36, 0.26, 0.18), 1.0),
    'WoodLight': mi('MI_I_WoodLight', 'Wood', 3.0, (1.0, 0.86, 0.66), 0.9),
    'Tin': mi('MI_I_Tin', 'RoofMetal', 2.0, (0.75, 0.75, 0.78), 0.4),
    'Label': mi('MI_I_Label', 'Plaster', 1.0, (0.7, 0.18, 0.1), 0.6),
    'Food': mi('MI_I_Food', 'Ground', 2.0, (0.45, 0.22, 0.1), 0.5),
    'Coat': mi('MI_I_Coat', 'Plaster', 4.0, (0.16, 0.22, 0.3), 1.0),
    'Pants': mi('MI_I_Pants', 'Plaster', 4.0, (0.2, 0.2, 0.22), 1.0),
    'Wool': mi('MI_I_Wool', 'Plaster', 8.0, (0.55, 0.14, 0.1), 1.0),
    'Leather': mi('MI_I_Leather', 'Concrete', 2.0, (0.32, 0.18, 0.09), 0.6),
    'Fur': mi('MI_I_Fur', 'Plaster', 6.0, (0.85, 0.8, 0.7), 1.0),
    'Rubber': MD + 'MI_I_Rubber',
    'Snow': mi('MI_I_Snow', 'Snow', 2.0, (1.0, 1.0, 1.0), 1.0),
    'Water': mi('MI_I_Water', 'Concrete', 1.0, (0.04, 0.07, 0.09), 0.05),
    'Paint': MD + 'MI_I_Paint',
    'Canister': mi('MI_I_Canister', 'Plaster', 1.0, (0.15, 0.3, 0.65), 0.4),
    'Light': MD + 'MI_I_Light',
    # home decor (Araz's house)
    'Curtain': mi('MI_I_Curtain', 'Plaster', 1.2, (0.46, 0.38, 0.26), 1.0),
    'Blanket': mi('MI_I_Blanket', 'Plaster', 8.0, (0.22, 0.28, 0.24), 1.0),
    'Paper': mi('MI_I_Paper', 'Plaster', 2.0, (0.8, 0.76, 0.66), 0.9),
    'Coir': mi('MI_I_Coir', 'Wood', 6.0, (0.45, 0.34, 0.2), 1.0),
    'Glass': mi('MI_I_Glass', 'Concrete', 1.0, (0.12, 0.16, 0.18), 0.05),
    'Frost': MD + 'MI_DoorIce',
}

ONLY = globals().get('ONLY')   # optional list of mesh names to re-import (exec with {'ONLY': [...]})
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

for p in lib.list_assets(DST, recursive=False):
    m = unreal.load_asset(p)
    if not isinstance(m, unreal.StaticMesh):
        continue
    for i, s in enumerate(list(m.static_materials)):
        n = str(s.material_slot_name)
        if n.startswith('BI_'):
            n = n[3:]
        if n in SLOT:
            m.set_material(i, unreal.load_asset(SLOT[n]))
        else:
            print('  unmapped slot', m.get_name(), n)
    lib.save_asset(p)
    b = m.get_bounds().box_extent
    g = m.get_editor_property('body_setup').get_editor_property('agg_geom')
    print(m.get_name(), '%.3f x %.3f x %.3f m' % (b.x * 2 / 100, b.y * 2 / 100, b.z * 2 / 100), 'convex', len(g.get_editor_property('convex_elems')))

# item -> world mesh
WM = {'Coat': 'Coat', 'CoatThick': 'Coat', 'Pants': 'Pants', 'Gloves': 'Gloves', 'HatBoots': 'HatBoots', 'Lighter': 'Lighter',
      'Wood': 'Wood', 'CannedFood': 'CannedFood', 'CannedFoodHot': 'CanOpen', 'CupEmpty': 'Cup', 'CupSnow': 'CupSnow',
      'CupWater': 'CupWater', 'GasStove': 'GasStove', 'GasCanister': 'GasCanister'}
for item, mesh in WM.items():
    p = '/Game/Buzuliyet/Survival/Items/DA_Item_' + item
    if not lib.does_asset_exist(p):
        print('missing', p)
        continue
    it = unreal.load_asset(p)
    it.set_editor_property('world_mesh', unreal.load_asset(DST + '/SM_Item_' + mesh))
    lib.save_asset(p)

# the deployed camping stove
bp = unreal.load_asset('/Game/Buzuliyet/Survival/BP_GasStove')
cdo = unreal.get_default_object(bp.generated_class())
c = next(c for c in cdo.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == 'Mesh')
c.set_editor_property('static_mesh', unreal.load_asset(DST + '/SM_Item_GasStove'))
c.set_editor_property('relative_scale3d', unreal.Vector(1, 1, 1))
for lc in cdo.get_components_by_class(unreal.PointLightComponent):
    lc.set_editor_property('relative_location', unreal.Vector(0, 6, 25))    # over the burner, not 80 cm up like the stove's
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
lib.save_asset('/Game/Buzuliyet/Survival/BP_GasStove')
print('items imported')
