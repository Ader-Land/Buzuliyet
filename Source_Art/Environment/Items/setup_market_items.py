"""Phase 5.B content in the editor (idempotent, small enough not to stall Monolith): icons, the crowbar / jack / shutter meshes with their
materials, the open-trunk sedan, DA_Item_Crowbar and DA_Item_Jack, and their ST_UI texts. Texts approved 2026-12-01 (GDD "Faz 5 metinleri")."""
import unreal, os

ROOT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art"
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary
MD = '/Game/Buzuliyet/Environment/Materials/'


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


# ---- icons (own silhouettes rendered from the item models: make_item_icons.py)
icon_tasks = []
for n in ('Crowbar', 'Jack'):
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', os.path.join(ROOT, 'UI', 'Icons', 'png', 'T_Icon_%s.png' % n))
    t.set_editor_property('destination_path', '/Game/Buzuliyet/UI/Icons')
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', False)
    icon_tasks.append(t)
tools.import_asset_tasks(icon_tasks)
for n in ('Crowbar', 'Jack'):
    p = '/Game/Buzuliyet/UI/Icons/T_Icon_' + n
    tex = unreal.load_asset(p)
    tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    tex.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property('srgb', True)
    lib.save_asset(p)

# ---- item meshes
ITEMS = ['SM_Item_Crowbar', 'SM_Item_Jack', 'SM_Item_RollerShutter', 'SM_Item_ShutterIce', 'SM_Item_ShutterBox']
tools.import_asset_tasks([import_fbx(os.path.join(ROOT, 'Environment', 'Items', 'FBX', n + '.fbx'), '/Game/Buzuliyet/Environment/Items') for n in ITEMS])
SLOT = {'Iron': 'MI_I_Iron', 'Metal': 'MI_I_Metal', 'Paint': 'MI_I_Paint', 'Rubber': 'MI_I_Rubber', 'Frost': 'MI_DoorIce'}
for n in ITEMS:
    m = unreal.load_asset('/Game/Buzuliyet/Environment/Items/' + n)
    for i, s in enumerate(list(m.static_materials)):
        k = str(s.material_slot_name).replace('BI_', '')
        m.set_material(i, unreal.load_asset(MD + SLOT[k]))
    lib.save_asset('/Game/Buzuliyet/Environment/Items/' + n)
    b = m.get_bounds().box_extent
    print(n, round(b.x * 2 / 100, 2), round(b.y * 2 / 100, 2), round(b.z * 2 / 100, 2))

# ---- the open-trunk sedan (paint as the other sedans)
tools.import_asset_tasks([import_fbx(os.path.join(ROOT, 'Environment', 'Props', 'FBX', 'SM_P_Car_Sedan_OpenTrunk.fbx'), '/Game/Buzuliyet/Environment/Props')])
VSLOT = {'Glass': '/Game/Buzuliyet/Environment/M_Glass', 'Metal': MD + 'MI_S_Metal', 'Rubber': MD + 'MI_S_Rubber', 'Light': MD + 'MI_S_PlasterWhite',
         'Chrome': MD + 'MI_S_Chrome', 'TailRed': MD + 'MI_S_TailRed', 'Amber': MD + 'MI_S_Amber', 'Interior': MD + 'MI_S_Interior', 'Paint': MD + 'MI_S_PaintSedan'}
v = unreal.load_asset('/Game/Buzuliyet/Environment/Props/SM_P_Car_Sedan_OpenTrunk')
for i, s in enumerate(list(v.static_materials)):
    k = str(s.material_slot_name).replace('V_', '')
    if k in VSLOT:
        v.set_material(i, unreal.load_asset(VSLOT[k]))
lib.save_asset('/Game/Buzuliyet/Environment/Props/SM_P_Car_Sedan_OpenTrunk')

# ---- item definitions and texts
ST = unreal.load_asset('/Game/Buzuliyet/UI/ST_UI')
TEXT = {
    'Item_Crowbar': 'Levye', 'Item_Crowbar_Desc': 'Ağır bir levye. Buza vurunca çınlıyor.',
    'Item_Jack': 'Kriko', 'Item_Jack_Desc': 'Eski bir kriko. Pas tutmuş ama pompası çalışıyor.',
    'Interact_BreakIce': 'Buzu kır', 'Interact_Lift': 'Kaldır',
}
for k, val in TEXT.items():
    unreal.BuzTextTools.set_string_table_entry(ST, k, val)
lib.save_loaded_asset(ST)
for n, name in (('Crowbar', 'Crowbar'), ('Jack', 'Jack')):
    p = '/Game/Buzuliyet/Survival/Items/DA_Item_' + n
    if not lib.does_asset_exist(p):
        tools.create_asset('DA_Item_' + n, '/Game/Buzuliyet/Survival/Items', unreal.BuzItemDefinition, unreal.DataAssetFactory())
    d = unreal.load_asset(p)
    d.set_editor_property('name_key', 'Item_' + n)
    d.set_editor_property('description_key', 'Item_%s_Desc' % n)
    d.set_editor_property('item_type', unreal.BuzItemType.GENERIC)
    d.set_editor_property('max_stack', 1)
    d.set_editor_property('icon', unreal.load_asset('/Game/Buzuliyet/UI/Icons/T_Icon_' + n))
    d.set_editor_property('world_mesh', unreal.load_asset('/Game/Buzuliyet/Environment/Items/SM_Item_' + n))
    lib.save_asset(p)
print('market items ready')
