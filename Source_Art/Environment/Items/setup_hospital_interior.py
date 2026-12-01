"""Phase 6.C content in the editor (idempotent, small): the battery, charger, first-aid case and clipboard meshes, the battery icon, and
DA_Item_Battery / DA_Item_BatteryCharged (texts already in ST_UI from setup_hospital_content.py)."""
import unreal, os

ROOT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art"
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary
MD = '/Game/Buzuliyet/Environment/Materials/'
ITEMS = '/Game/Buzuliyet/Environment/Items'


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


NAMES = ['SM_Item_Battery', 'SM_Item_Charger', 'SM_Item_FirstAid', 'SM_Item_Clipboard']
tools.import_asset_tasks([import_fbx(os.path.join(ROOT, 'Environment', 'Items', 'FBX', n + '.fbx'), ITEMS) for n in NAMES])
ISLOT = {'Enamel': 'MI_I_Enamel', 'EnamelBlue': 'MI_I_EnamelBlue', 'Iron': 'MI_I_Iron', 'Metal': 'MI_I_Metal', 'Rubber': 'MI_I_Rubber', 'Light': 'MI_I_Light',
         'Label': 'MI_I_Label', 'WoodLight': 'MI_I_WoodLight', 'Paper': 'MI_I_Paper'}
for n in NAMES:
    m = unreal.load_asset(ITEMS + '/' + n)
    for i, s in enumerate(list(m.static_materials)):
        m.set_material(i, unreal.load_asset(MD + ISLOT[str(s.material_slot_name).replace('BI_', '')]))
    lib.save_asset(ITEMS + '/' + n)
    b = m.get_bounds().box_extent
    print(n, round(b.x * 2 / 100, 3), round(b.y * 2 / 100, 3), round(b.z * 2 / 100, 3))

t = unreal.AssetImportTask()
t.set_editor_property('filename', os.path.join(ROOT, 'UI', 'Icons', 'png', 'T_Icon_Battery.png'))
t.set_editor_property('destination_path', '/Game/Buzuliyet/UI/Icons')
t.set_editor_property('automated', True)
t.set_editor_property('replace_existing', True)
t.set_editor_property('save', False)
tools.import_asset_tasks([t])
tex = unreal.load_asset('/Game/Buzuliyet/UI/Icons/T_Icon_Battery')
tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
tex.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
tex.set_editor_property('srgb', True)
lib.save_asset('/Game/Buzuliyet/UI/Icons/T_Icon_Battery')

for n in ('Battery', 'BatteryCharged'):
    p = '/Game/Buzuliyet/Survival/Items/DA_Item_' + n
    if not lib.does_asset_exist(p):
        tools.create_asset('DA_Item_' + n, '/Game/Buzuliyet/Survival/Items', unreal.BuzItemDefinition, unreal.DataAssetFactory())
    d = unreal.load_asset(p)
    d.set_editor_property('name_key', 'Item_' + n)
    d.set_editor_property('description_key', 'Item_%s_Desc' % n)
    d.set_editor_property('item_type', unreal.BuzItemType.GENERIC)
    d.set_editor_property('max_stack', 1)
    d.set_editor_property('icon', unreal.load_asset('/Game/Buzuliyet/UI/Icons/T_Icon_Battery'))
    d.set_editor_property('world_mesh', unreal.load_asset(ITEMS + '/SM_Item_Battery'))
    lib.save_asset(p)
print('hospital interior content ready')
