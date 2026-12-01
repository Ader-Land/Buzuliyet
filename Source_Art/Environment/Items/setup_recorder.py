"""Phase 5.E recorder mesh and its prompt text (same helpers as setup_fuel_items.py). Phase 5.C content in the editor (idempotent; small scripts so Monolith does not stall): FuelCan / FuelTank / Ledger meshes, the fuel can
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



tools.import_asset_tasks([import_fbx(os.path.join(ROOT, 'Environment', 'Items', 'FBX', 'SM_Item_Recorder.fbx'), '/Game/Buzuliyet/Environment/Items')])
SLOT = {'Iron': 'MI_I_Iron', 'Metal': 'MI_I_Metal', 'Leather': 'MI_I_Leather'}
m = unreal.load_asset('/Game/Buzuliyet/Environment/Items/SM_Item_Recorder')
for i, s in enumerate(list(m.static_materials)):
    m.set_material(i, unreal.load_asset(MD + SLOT[str(s.material_slot_name).replace('BI_', '')]))
lib.save_asset('/Game/Buzuliyet/Environment/Items/SM_Item_Recorder')
ST = unreal.load_asset('/Game/Buzuliyet/UI/ST_UI')
unreal.BuzTextTools.set_string_table_entry(ST, 'Interact_Listen', 'Dinle')
lib.save_loaded_asset(ST)
print('recorder ready', m.get_bounds().box_extent)
