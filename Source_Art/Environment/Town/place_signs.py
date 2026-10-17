"""Imports the rendered sign lettering and hangs ABuzSign actors on L_Town (editor). Idempotent.
Strings live in ST_UI (Sign_* keys); render_signs.py turns them into the PNGs imported here."""
import unreal, json, math, os, glob

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
SIGNS = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Signs"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))

STRINGS = {
    'Sign_Grocery': 'BAKKAL',
    'Sign_Clinic': 'SA\u011eLIK OCA\u011eI',
    'Sign_Workshop': 'TAM\u0130RHANE',
    'Sign_TeaHouse': '\u00c7AY OCA\u011eI',
    'Sign_BusStop': 'DURAK',
}
st = unreal.load_asset('/Game/Buzuliyet/UI/ST_UI')
for k, v in STRINGS.items():
    unreal.BuzTextTools.set_string_table_entry(st, k, v)
unreal.EditorAssetLibrary.save_loaded_asset(st)

tools = unreal.AssetToolsHelpers.get_asset_tools()
tasks = []
for f in sorted(glob.glob(os.path.join(SIGNS, 'T_SignText_*.png'))):
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', f)
    t.set_editor_property('destination_path', '/Game/Buzuliyet/Environment/Textures/Signs')
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', True)
    tasks.append(t)
tools.import_asset_tasks(tasks)

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
for a in list(eas.get_all_level_actors()):
    if a.get_folder_path() == 'Town/Signs':
        eas.destroy_actor(a)
cls = unreal.load_class(None, '/Script/Buzuliyet.BuzSign')
mat = unreal.load_asset('/Game/Buzuliyet/Environment/M_SignText')
BOARD_MAT = unreal.load_asset('/Game/Buzuliyet/Environment/Materials/MI_S_PlasterCream')

# tag -> (key, u centre m, z centre m, lettering width cm, board (w, h) cm or None, outward offset m)
SPEC = {
    'Market': ('Sign_Grocery', 6.0, 3.45, 340.0, (390.0, 62.0), 0.16),
    'Hospital': ('Sign_Clinic', 10.0, 3.65, 400.0, (450.0, 66.0), 0.16),
    'Workshop': ('Sign_Workshop', 9.0, 4.15, 520.0, (600.0, 90.0), 0.06),
    'TeaHouse': ('Sign_TeaHouse', 3.75, 2.35, 260.0, (300.0, 54.0), 0.06),
}
n = 0
for b in L['buildings']:
    if b['tag'] not in SPEC:
        continue
    key, u, z, width, board, off = SPEC[b['tag']]
    m = META[b['type']]
    a = math.radians(b['yaw'])
    lx, ly = -m['W'] / 2 + u, m['D'] / 2 + off
    x = b['x'] + lx * math.cos(a) - ly * math.sin(a)
    y = b['y'] + lx * math.sin(a) + ly * math.cos(a)
    s = eas.spawn_actor_from_class(cls, unreal.Vector(x * 100, y * 100, (b['z'] + z) * 100), unreal.Rotator(roll=0, pitch=0, yaw=b['yaw'] + 90))
    s.set_editor_property('text_key', key)
    s.set_editor_property('text_texture', unreal.load_asset('/Game/Buzuliyet/Environment/Textures/Signs/T_SignText_' + key))
    s.set_editor_property('face_material', mat)
    s.set_editor_property('face_width', width)
    if board:
        s.set_editor_property('draw_board', True)
        s.set_editor_property('board_size', unreal.Vector2D(board[0], board[1]))
        # Pale board: the lettering is near black and vanishes on the dark default cube material.
        for c in s.get_components_by_class(unreal.StaticMeshComponent):
            if c.get_name() == 'Board':
                c.set_material(0, BOARD_MAT)
    s.set_actor_label('Sign_' + b['tag'])
    s.set_folder_path('Town/Signs')
    n += 1
les.save_current_level()
print('signs placed', n)
