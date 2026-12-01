"""Phase 5.C content in the editor (idempotent; small scripts so Monolith does not stall): FuelCan / FuelTank / Ledger meshes, the fuel can
icon, DA_Item_FuelCanEmpty / DA_Item_FuelCanFull and their ST_UI texts (item descriptions from the GDD "Esya aciklamalari")."""
import unreal, os

ROOT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art"
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary
MD = '/Game/Buzuliyet/Environment/Materials/'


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


# icon
t = unreal.AssetImportTask()
t.set_editor_property('filename', os.path.join(ROOT, 'UI', 'Icons', 'png', 'T_Icon_FuelCan.png'))
t.set_editor_property('destination_path', '/Game/Buzuliyet/UI/Icons')
t.set_editor_property('automated', True)
t.set_editor_property('replace_existing', True)
t.set_editor_property('save', False)
tools.import_asset_tasks([t])
tex = unreal.load_asset('/Game/Buzuliyet/UI/Icons/T_Icon_FuelCan')
tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
tex.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
tex.set_editor_property('srgb', True)
lib.save_asset('/Game/Buzuliyet/UI/Icons/T_Icon_FuelCan')

# meshes
NAMES = ['SM_Item_FuelCan', 'SM_Item_FuelTank', 'SM_Item_Ledger']
tools.import_asset_tasks([import_fbx(os.path.join(ROOT, 'Environment', 'Items', 'FBX', n + '.fbx'), '/Game/Buzuliyet/Environment/Items') for n in NAMES])
SLOT = {'Iron': 'MI_I_Iron', 'Metal': 'MI_I_Metal', 'Paint': 'MI_I_Paint', 'Leather': 'MI_I_Leather', 'Paper': 'MI_I_Paper', 'Bark': 'MI_I_Bark'}
for n in NAMES:
    m = unreal.load_asset('/Game/Buzuliyet/Environment/Items/' + n)
    for i, s in enumerate(list(m.static_materials)):
        k = str(s.material_slot_name).replace('BI_', '')
        m.set_material(i, unreal.load_asset(MD + SLOT[k]))
    lib.save_asset('/Game/Buzuliyet/Environment/Items/' + n)
    b = m.get_bounds().box_extent
    print(n, round(b.x * 2 / 100, 2), round(b.y * 2 / 100, 2), round(b.z * 2 / 100, 2))

# texts and item definitions
ST = unreal.load_asset('/Game/Buzuliyet/UI/ST_UI')
TEXT = {
    'Item_FuelCanEmpty': 'Boş bidon', 'Item_FuelCanEmpty_Desc': 'Boş bir yakıt bidonu.',
    'Item_FuelCanFull': 'Dolu bidon', 'Item_FuelCanFull_Desc': 'Ağır, dolu bir bidon. Kokusu keskin.',
    'Interact_FuelFill': 'Doldur',
}
for k, val in TEXT.items():
    unreal.BuzTextTools.set_string_table_entry(ST, k, val)
lib.save_loaded_asset(ST)
for n in ('FuelCanEmpty', 'FuelCanFull'):
    p = '/Game/Buzuliyet/Survival/Items/DA_Item_' + n
    if not lib.does_asset_exist(p):
        tools.create_asset('DA_Item_' + n, '/Game/Buzuliyet/Survival/Items', unreal.BuzItemDefinition, unreal.DataAssetFactory())
    d = unreal.load_asset(p)
    d.set_editor_property('name_key', 'Item_' + n)
    d.set_editor_property('description_key', 'Item_%s_Desc' % n)
    d.set_editor_property('item_type', unreal.BuzItemType.GENERIC)
    d.set_editor_property('max_stack', 1)
    d.set_editor_property('icon', unreal.load_asset('/Game/Buzuliyet/UI/Icons/T_Icon_FuelCan'))
    d.set_editor_property('world_mesh', unreal.load_asset('/Game/Buzuliyet/Environment/Items/SM_Item_FuelCan'))
    lib.save_asset(p)
print('fuel items ready')
