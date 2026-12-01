"""Phase 6.B content in the editor (idempotent; kept small so Monolith does not stall): the ambulance with its own white paint, the generator shed,
the fuse / blown fuse / switch lever meshes, the fuse icon and DA_Item_Fuse, and the ST_UI texts (item names and descriptions, interaction labels
for all of phase 6; approved 2026-12-02, GDD "Faz 6 metinleri")."""
import unreal, os

ROOT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art"
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
MD = '/Game/Buzuliyet/Environment/Materials/'
TD = '/Game/Buzuliyet/Environment/Textures/'


def import_fbx(path, dst, nanite=False):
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
    sm.set_editor_property('build_nanite', nanite)
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', path)
    t.set_editor_property('destination_path', dst)
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', False)
    t.set_editor_property('options', ui)
    return t


# ---- the ambulance paint (white, worn) as in make_vehicle_paints.py
parent = unreal.load_asset('/Game/Buzuliyet/Environment/M_Surface')
p = MD + 'MI_S_PaintAmbulance'
inst = unreal.load_asset(p) if lib.does_asset_exist(p) else tools.create_asset('MI_S_PaintAmbulance', MD, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
inst.set_editor_property('parent', parent)
for slot, suf in (('AlbedoTex', 'D'), ('NormalTex', 'N'), ('ORMTex', 'ORM')):
    mel.set_material_instance_texture_parameter_value(inst, slot, unreal.load_asset(TD + 'T_Concrete_' + suf))
mel.set_material_instance_scalar_parameter_value(inst, 'Tiling', 0.7)
mel.set_material_instance_vector_parameter_value(inst, 'Tint', unreal.LinearColor(0.82, 0.84, 0.86, 1))
mel.set_material_instance_scalar_parameter_value(inst, 'RoughnessScale', 0.55)
mel.set_material_instance_scalar_parameter_value(inst, 'NormalStrength', 0.25)
mel.set_material_instance_scalar_parameter_value(inst, 'SnowResponse', 0.9)
mel.set_material_instance_scalar_parameter_value(inst, 'SnowEdgeShift', 0.5)
mel.set_material_instance_scalar_parameter_value(inst, 'IceResponse', 0.1)
lib.save_asset(p)

# ---- ambulance and shed meshes
PROPS = '/Game/Buzuliyet/Environment/Props'
tools.import_asset_tasks([import_fbx(os.path.join(ROOT, 'Environment', 'Props', 'FBX', 'SM_P_Ambulance.fbx'), PROPS, False),
                          import_fbx(os.path.join(ROOT, 'Environment', 'Props', 'FBX', 'SM_P_GeneratorShed.fbx'), PROPS, False)])
VSLOT = {'Glass': '/Game/Buzuliyet/Environment/M_Glass', 'Metal': MD + 'MI_S_Metal', 'Rubber': MD + 'MI_S_Rubber', 'Light': MD + 'MI_S_PlasterWhite',
         'Chrome': MD + 'MI_S_Chrome', 'TailRed': MD + 'MI_S_TailRed', 'Amber': MD + 'MI_S_Amber', 'Interior': MD + 'MI_S_Interior', 'Paint': MD + 'MI_S_PaintAmbulance'}
v = unreal.load_asset(PROPS + '/SM_P_Ambulance')
for i, s in enumerate(list(v.static_materials)):
    k = str(s.material_slot_name).replace('V_', '')
    if k in VSLOT:
        v.set_material(i, unreal.load_asset(VSLOT[k]))
lib.save_asset(PROPS + '/SM_P_Ambulance')
SSLOT = {'Paint': MD + 'MI_S_CarPaint', 'Glass': '/Game/Buzuliyet/Environment/M_Glass', 'Metal': MD + 'MI_S_Metal', 'Rubber': MD + 'MI_S_Rubber', 'Wood': MD + 'MI_S_Wood',
         'Stone': MD + 'MI_S_Stone', 'Concrete': MD + 'MI_S_Concrete', 'Light': MD + 'MI_S_PlasterWhite', 'Plaster': MD + 'MI_S_PlasterCream'}
sh = unreal.load_asset(PROPS + '/SM_P_GeneratorShed')
for i, s in enumerate(list(sh.static_materials)):
    k = str(s.material_slot_name)
    if k in SSLOT:
        sh.set_material(i, unreal.load_asset(SSLOT[k]))
lib.save_asset(PROPS + '/SM_P_GeneratorShed')
for n in ('SM_P_Ambulance', 'SM_P_GeneratorShed'):
    b = unreal.load_asset(PROPS + '/' + n).get_bounds().box_extent
    print(n, round(b.x * 2 / 100, 2), round(b.y * 2 / 100, 2), round(b.z * 2 / 100, 2))

# ---- fuse items (indoor-style materials, no snow response)
ITEMS = '/Game/Buzuliyet/Environment/Items'
NAMES = ['SM_Item_Fuse', 'SM_Item_FuseBlown', 'SM_Item_GeneratorSwitch']
tools.import_asset_tasks([import_fbx(os.path.join(ROOT, 'Environment', 'Items', 'FBX', n + '.fbx'), ITEMS) for n in NAMES])
ISLOT = {'Enamel': 'MI_I_Enamel', 'Brass': 'MI_I_Brass', 'Bark': 'MI_I_Bark', 'Iron': 'MI_I_Iron', 'Metal': 'MI_I_Metal', 'Paint': 'MI_I_Paint', 'Rubber': 'MI_I_Rubber'}
for n in NAMES:
    m = unreal.load_asset(ITEMS + '/' + n)
    for i, s in enumerate(list(m.static_materials)):
        m.set_material(i, unreal.load_asset(MD + ISLOT[str(s.material_slot_name).replace('BI_', '')]))
    lib.save_asset(ITEMS + '/' + n)

# ---- icon, definition, texts
t = unreal.AssetImportTask()
t.set_editor_property('filename', os.path.join(ROOT, 'UI', 'Icons', 'png', 'T_Icon_Fuse.png'))
t.set_editor_property('destination_path', '/Game/Buzuliyet/UI/Icons')
t.set_editor_property('automated', True)
t.set_editor_property('replace_existing', True)
t.set_editor_property('save', False)
tools.import_asset_tasks([t])
tex = unreal.load_asset('/Game/Buzuliyet/UI/Icons/T_Icon_Fuse')
tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
tex.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
tex.set_editor_property('srgb', True)
lib.save_asset('/Game/Buzuliyet/UI/Icons/T_Icon_Fuse')

ST = unreal.load_asset('/Game/Buzuliyet/UI/ST_UI')
TEXT = {
    'Item_Fuse': 'Sigorta', 'Item_Fuse_Desc': 'Yeni bir sigorta. Kutusunda hâlâ ambalajı var.',
    'Item_Battery': 'Akü', 'Item_Battery_Desc': 'Ağır bir akü. Şarjı bitmiş.',
    'Item_BatteryCharged': 'Şarjlı akü', 'Item_BatteryCharged_Desc': 'Ağır bir akü. Şarjlı; tutması bile iyi geliyor.',
    'Item_BladeBody': 'Bıçak gövdesi', 'Item_BladeBody_Desc': 'Kalın çelikten bir bıçak. Bir parçası eksik.',
    'Item_BladePin': 'Bağlantı pimi', 'Item_BladePin_Desc': 'Kalın bir pim. Bir yere oturması gerek.',
    'Item_IceBlade': 'Buz kırıcı bıçak', 'Item_IceBlade_Desc': 'Ağır ve keskin. Buzu kırmak için yapılmış.',
    'Interact_FuseFit': 'Sigortayı tak', 'Interact_SwitchOn': 'Şalteri aç', 'Interact_Start': 'Marş',
    'Interact_ChargeIn': 'Şarja tak', 'Interact_ChargeTake': 'Aküyü al', 'Interact_Climb': 'Tırman', 'Interact_EnterHatch': 'İçeri gir',
    'Interact_Chain': 'Zinciri çek', 'Interact_Assemble': 'Birleştir', 'Interact_Fit': 'Tak',
}
for k, val in TEXT.items():
    unreal.BuzTextTools.set_string_table_entry(ST, k, val)
lib.save_loaded_asset(ST)
dp = '/Game/Buzuliyet/Survival/Items/DA_Item_Fuse'
if not lib.does_asset_exist(dp):
    tools.create_asset('DA_Item_Fuse', '/Game/Buzuliyet/Survival/Items', unreal.BuzItemDefinition, unreal.DataAssetFactory())
d = unreal.load_asset(dp)
d.set_editor_property('name_key', 'Item_Fuse')
d.set_editor_property('description_key', 'Item_Fuse_Desc')
d.set_editor_property('item_type', unreal.BuzItemType.GENERIC)
d.set_editor_property('max_stack', 1)
d.set_editor_property('icon', unreal.load_asset('/Game/Buzuliyet/UI/Icons/T_Icon_Fuse'))
d.set_editor_property('world_mesh', unreal.load_asset(ITEMS + '/SM_Item_Fuse'))
lib.save_asset(dp)
print('hospital content ready')
