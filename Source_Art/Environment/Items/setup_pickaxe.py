"""Phase 5.F pickaxe mesh, icon, DA_Item_Pickaxe and texts (same helpers as setup_fuel_items.py). Phase 5.C content in the editor (idempotent; small scripts so Monolith does not stall): FuelCan / FuelTank / Ledger meshes, the fuel can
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



t = unreal.AssetImportTask()
t.set_editor_property('filename', os.path.join(ROOT, 'UI', 'Icons', 'png', 'T_Icon_Pickaxe.png'))
t.set_editor_property('destination_path', '/Game/Buzuliyet/UI/Icons')
t.set_editor_property('automated', True)
t.set_editor_property('replace_existing', True)
t.set_editor_property('save', False)
tools.import_asset_tasks([t])
tex = unreal.load_asset('/Game/Buzuliyet/UI/Icons/T_Icon_Pickaxe')
tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
tex.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
tex.set_editor_property('srgb', True)
lib.save_asset('/Game/Buzuliyet/UI/Icons/T_Icon_Pickaxe')

tools.import_asset_tasks([import_fbx(os.path.join(ROOT, 'Environment', 'Items', 'FBX', 'SM_Item_Pickaxe.fbx'), '/Game/Buzuliyet/Environment/Items')])
SLOT = {'WoodLight': 'MI_I_WoodLight', 'Leather': 'MI_I_Leather', 'Iron': 'MI_I_Iron'}
m = unreal.load_asset('/Game/Buzuliyet/Environment/Items/SM_Item_Pickaxe')
for i, s in enumerate(list(m.static_materials)):
    m.set_material(i, unreal.load_asset(MD + SLOT[str(s.material_slot_name).replace('BI_', '')]))
lib.save_asset('/Game/Buzuliyet/Environment/Items/SM_Item_Pickaxe')

ST = unreal.load_asset('/Game/Buzuliyet/UI/ST_UI')
for k, val in {'Item_Pickaxe': 'Kazma', 'Item_Pickaxe_Desc': 'Babamın kazması.', 'Interact_Dig': 'Kaz'}.items():
    unreal.BuzTextTools.set_string_table_entry(ST, k, val)
lib.save_loaded_asset(ST)
p = '/Game/Buzuliyet/Survival/Items/DA_Item_Pickaxe'
if not lib.does_asset_exist(p):
    tools.create_asset('DA_Item_Pickaxe', '/Game/Buzuliyet/Survival/Items', unreal.BuzItemDefinition, unreal.DataAssetFactory())
d = unreal.load_asset(p)
d.set_editor_property('name_key', 'Item_Pickaxe')
d.set_editor_property('description_key', 'Item_Pickaxe_Desc')
d.set_editor_property('item_type', unreal.BuzItemType.GENERIC)
d.set_editor_property('max_stack', 1)
d.set_editor_property('icon', unreal.load_asset('/Game/Buzuliyet/UI/Icons/T_Icon_Pickaxe'))
d.set_editor_property('world_mesh', unreal.load_asset('/Game/Buzuliyet/Environment/Items/SM_Item_Pickaxe'))
lib.save_asset(p)
print('pickaxe ready', m.get_bounds().box_extent)
