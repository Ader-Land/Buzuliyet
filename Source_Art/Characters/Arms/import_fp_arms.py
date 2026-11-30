"""Imports the first-person arms (editor): four skinned meshes on one shared skeleton SK_FPArms_Skeleton, the A_FP_* animations
and snow-free materials. Idempotent (re-import replaces). Source: fp_arms.py / fp_arms_anims.py (FBX in centimetres, scale 1)."""
import unreal, os

SRC = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Characters\Arms\FBX"
DST = '/Game/Buzuliyet/Characters/FPArms'
MD = '/Game/Buzuliyet/Environment/Materials/'
TD = '/Game/Buzuliyet/Environment/Textures/'
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
MESHES = ['SK_FPArms_Sweater', 'SK_FPArms_Coat', 'SK_FPHands_Bare', 'SK_FPHands_Glove']
ANIMS = ['A_FP_Pickup', 'A_FP_LightFire', 'A_FP_Drink', 'A_FP_Pour', 'A_FP_RadioRaise', 'A_FP_RadioHold', 'A_FP_RadioLower', 'A_FP_LieDown']


def task(fn, ui, name=None):
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', os.path.join(SRC, fn + '.fbx'))
    t.set_editor_property('destination_path', DST)
    if name:
        t.set_editor_property('destination_name', name)
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', False)
    t.set_editor_property('options', ui)
    return t


def mesh_ui(skeleton=None):
    ui = unreal.FbxImportUI()
    ui.set_editor_property('import_mesh', True)
    ui.set_editor_property('import_as_skeletal', True)
    ui.set_editor_property('import_animations', False)
    ui.set_editor_property('import_materials', False)
    ui.set_editor_property('import_textures', False)
    ui.set_editor_property('create_physics_asset', False)
    ui.set_editor_property('automated_import_should_detect_type', False)
    ui.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    if skeleton:
        ui.set_editor_property('skeleton', skeleton)
    ui.skeletal_mesh_import_data.set_editor_property('import_uniform_scale', 1.0)
    return ui


def mi(name, tex, tiling, tint, rough):
    p = MD + name
    inst = unreal.load_asset(p) if lib.does_asset_exist(p) else tools.create_asset(name, MD[:-1], unreal.MaterialInstanceConstant,
                                                                                    unreal.MaterialInstanceConstantFactoryNew())
    inst.set_editor_property('parent', unreal.load_asset('/Game/Buzuliyet/Environment/M_Surface'))
    for slot, suf in (('AlbedoTex', 'D'), ('NormalTex', 'N'), ('ORMTex', 'ORM')):
        mel.set_material_instance_texture_parameter_value(inst, slot, unreal.load_asset(TD + 'T_%s_%s' % (tex, suf)))
    mel.set_material_instance_scalar_parameter_value(inst, 'Tiling', tiling)
    mel.set_material_instance_vector_parameter_value(inst, 'Tint', unreal.LinearColor(tint[0], tint[1], tint[2], 1))
    mel.set_material_instance_scalar_parameter_value(inst, 'RoughnessScale', rough)
    # the arms are seen in every light, indoors and out: never take world-space snow or ice
    mel.set_material_instance_scalar_parameter_value(inst, 'SnowResponse', 0.0)
    mel.set_material_instance_scalar_parameter_value(inst, 'IceResponse', 0.0)
    lib.save_asset(p)
    return inst


# skeleton comes from the first mesh; the others bind to it
tools.import_asset_tasks([task(MESHES[0], mesh_ui())])
skeleton = unreal.load_asset(DST + '/' + MESHES[0]).get_editor_property('skeleton')
tools.import_asset_tasks([task(n, mesh_ui(skeleton)) for n in MESHES[1:]])
old = DST + '/' + MESHES[0] + '_Skeleton'
if lib.does_asset_exist(old) and not lib.does_asset_exist(DST + '/SK_FPArms_Skeleton'):
    lib.rename_asset(old, DST + '/SK_FPArms_Skeleton')
skeleton = unreal.load_asset(DST + '/' + MESHES[0]).get_editor_property('skeleton')

ua = unreal.FbxImportUI()
ua.set_editor_property('import_mesh', False)
ua.set_editor_property('import_animations', True)
ua.set_editor_property('automated_import_should_detect_type', False)
ua.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_ANIMATION)
ua.set_editor_property('skeleton', skeleton)
ua.anim_sequence_import_data.set_editor_property('import_uniform_scale', 1.0)
tools.import_asset_tasks([task(n, ua, n) for n in ANIMS])

SLOT = {
    'FP_Sweater': mi('MI_FP_Sweater', 'Plaster', 6.0, (0.42, 0.46, 0.38), 1.0),
    'FP_Coat': MD + 'MI_I_Coat',
    'FP_Skin': mi('MI_FP_Skin', 'Plaster', 2.0, (0.86, 0.66, 0.56), 0.6),
    'FP_Wool': MD + 'MI_I_Wool',
}
for n in MESHES:
    p = DST + '/' + n
    sk = unreal.load_asset(p)
    mats = sk.get_editor_property('materials')
    for m in mats:
        slot = str(m.get_editor_property('material_slot_name'))
        if slot in SLOT:
            target = SLOT[slot]
            m.set_editor_property('material_interface', target if not isinstance(target, str) else unreal.load_asset(target))
    sk.set_editor_property('materials', mats)
    lib.save_asset(p)
    b = sk.get_bounds()
    print(n, 'extent', b.box_extent, 'skeleton', sk.get_editor_property('skeleton').get_name())
for n in ANIMS:
    p = DST + '/' + n
    if lib.does_asset_exist(p):
        a = unreal.load_asset(p)
        lib.save_asset(p)
        print(n, round(a.get_play_length(), 2), 's')
    else:
        print('MISSING', n)
lib.save_asset(DST + '/SK_FPArms_Skeleton')
print('fp arms imported')
