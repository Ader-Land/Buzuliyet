"""Imports Icons/png/T_Icon_*.png into /Game/Buzuliyet/UI/Icons with UI texture settings (editor). Idempotent."""
import unreal, glob, os

SRC = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\UI\Icons\png"
DST = '/Game/Buzuliyet/UI/Icons'
tasks = []
for f in sorted(glob.glob(os.path.join(SRC, 'T_Icon_*.png'))):
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', f)
    t.set_editor_property('destination_path', DST)
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', False)
    tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
n = 0
for f in sorted(glob.glob(os.path.join(SRC, 'T_Icon_*.png'))):
    p = DST + '/' + os.path.basename(f)[:-4]
    tex = unreal.load_asset(p)
    tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    tex.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property('srgb', True)
    unreal.EditorAssetLibrary.save_asset(p)
    n += 1
print('icons imported', n)
