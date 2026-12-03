"""Imports the cinematic figures (editor, idempotent): SK_Fig_* skinned meshes on one shared skeleton SK_Figure_Skeleton, the A_Fig_*
animations, and one snow-free material instance per colour slot (MI_Fig_<Figure>_<Slot>, M_Surface over the plaster texture, tinted with the
figure's colour from figures.py). Source: figures.py / figures_anims.py (FBX in centimetres, scale 1)."""
import os, re
import unreal

SRC = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Characters\Figures\FBX"
DST = '/Game/Buzuliyet/Characters/Figures'
TD = '/Game/Buzuliyet/Environment/Textures/'
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
G = {'__name__': 'figures_data'}
# only the colour table is needed from figures.py (it needs bpy to run, so read the FIGURES literal by executing its data block)
src = open(os.path.join(os.path.dirname(SRC), 'figures.py'), encoding='utf-8').read()
block = src[src.index('FIGURES = {'):src.index('def build_figure')]
exec(block, G)
FIGURES = G['FIGURES']
MESHES = sorted(os.path.splitext(f)[0] for f in os.listdir(SRC) if f.startswith('SK_Fig_'))
ANIMS = sorted(os.path.splitext(f)[0] for f in os.listdir(SRC) if f.startswith('A_Fig_'))
# ONLY = ['SK_Fig_Ayse', 'A_Fig_Walk'] in the exec globals imports a subset (the whole set at once ran an 8 GB machine out of memory)
ONLY = globals().get('ONLY')
if ONLY:
    MESHES = [m for m in MESHES if m in ONLY]
    ANIMS = [a for a in ANIMS if a in ONLY]
# the plaster albedo averages about 0.75 grey: the tint lifts the colour back to the figure's value
TEX = {'Skin': ('Plaster', 2.0, 0.6), 'Hair': ('Wood', 3.0, 0.9), 'Top': ('Plaster', 4.0, 1.0), 'Bottom': ('Plaster', 4.0, 1.0),
       'Shoes': ('Plaster', 4.0, 0.8), 'Accent': ('Plaster', 4.0, 1.0)}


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


def mi(figure, slot):
    name = 'MI_Fig_%s_%s' % (figure, slot)
    p = '%s/Materials/%s' % (DST, name)
    inst = unreal.load_asset(p) if lib.does_asset_exist(p) else tools.create_asset(name, DST + '/Materials', unreal.MaterialInstanceConstant,
                                                                                    unreal.MaterialInstanceConstantFactoryNew())
    inst.set_editor_property('parent', unreal.load_asset('/Game/Buzuliyet/Environment/M_Surface'))
    tex, tiling, rough = TEX[slot]
    for param, suf in (('AlbedoTex', 'D'), ('NormalTex', 'N'), ('ORMTex', 'ORM')):
        mel.set_material_instance_texture_parameter_value(inst, param, unreal.load_asset(TD + 'T_%s_%s' % (tex, suf)))
    c = FIGURES[figure]['colors'][slot]
    k = 1.0 / 0.75 if tex == 'Plaster' else 1.6
    mel.set_material_instance_vector_parameter_value(inst, 'Tint', unreal.LinearColor(c[0] * k, c[1] * k, c[2] * k, 1))
    mel.set_material_instance_scalar_parameter_value(inst, 'Tiling', tiling)
    mel.set_material_instance_scalar_parameter_value(inst, 'RoughnessScale', rough)
    mel.set_material_instance_scalar_parameter_value(inst, 'NormalStrength', 0.4)
    # people are filmed in summer and in the cold alike; the snow on them would come from world-space normals and look like dandruff
    mel.set_material_instance_scalar_parameter_value(inst, 'SnowResponse', 0.0)
    mel.set_material_instance_scalar_parameter_value(inst, 'IceResponse', 0.0)
    lib.save_asset(p)
    return inst


SKEL = DST + '/SK_Figure_Skeleton'
skeleton = unreal.load_asset(SKEL) if lib.does_asset_exist(SKEL) else None
if skeleton is None:
    tools.import_asset_tasks([task(MESHES[0], mesh_ui())])
    lib.rename_asset(DST + '/' + MESHES[0] + '_Skeleton', SKEL)
    skeleton = unreal.load_asset(SKEL)
tools.import_asset_tasks([task(n, mesh_ui(skeleton)) for n in MESHES])

ua = unreal.FbxImportUI()
ua.set_editor_property('import_mesh', False)
ua.set_editor_property('import_animations', True)
ua.set_editor_property('automated_import_should_detect_type', False)
ua.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_ANIMATION)
ua.set_editor_property('skeleton', skeleton)
ua.anim_sequence_import_data.set_editor_property('import_uniform_scale', 1.0)
tools.import_asset_tasks([task(n, ua, n) for n in ANIMS])

for n in MESHES:
    figure = n[len('SK_Fig_'):]
    p = DST + '/' + n
    sk = unreal.load_asset(p)
    # the list holds struct copies: build new entries rather than editing them in place (edits were silently dropped)
    new = []
    for m in sk.get_editor_property('materials'):
        slot = str(m.get_editor_property('material_slot_name'))
        mm = re.match(r'^%s_(\w+?)(_\d+)?$' % figure, slot)
        target = mi(figure, mm.group(1)) if mm and mm.group(1) in TEX else m.get_editor_property('material_interface')
        new.append(unreal.SkeletalMaterial(material_interface=target, material_slot_name=slot))
    sk.set_editor_property('materials', new)
    lib.save_asset(p)
    b = sk.get_bounds()
    print(n, 'extent', [round(x) for x in (b.box_extent.x, b.box_extent.y, b.box_extent.z)], 'origin z', round(b.origin.z),
          'skeleton', sk.get_editor_property('skeleton').get_name())
for n in ANIMS:
    p = DST + '/' + n
    if lib.does_asset_exist(p):
        a = unreal.load_asset(p)
        lib.save_asset(p)
        print(n, round(a.get_play_length(), 2), 's')
    else:
        print('MISSING', n)
lib.save_asset(SKEL)
print('figures imported')
