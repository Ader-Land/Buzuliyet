"""Renders the game-icons.net SVGs in Icons/game-icons as 256 px white-on-transparent PNGs (runs inside Blender).
Writes Icons/png/T_Icon_<Name>.png; import_icons.py brings them into Unreal. Icons: game-icons.net, CC BY 3.0 (see Docs/Credits.md)."""
import bpy, os, math

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\UI"
SRC = os.path.join(HERE, 'Icons', 'game-icons')
OUT = os.path.join(HERE, 'Icons', 'png')
os.makedirs(OUT, exist_ok=True)
SIZE = 256
PAD = 0.06          # empty border as a fraction of the 512 px canvas

# game-icons file -> texture name (CamelCase, English)
NAMES = {
    'delapouite_thermometer-cold': 'Heat', 'delapouite_thermometer-hot': 'Warm', 'delapouite_meal': 'Hunger', 'lorc_drop': 'Thirst',
    'delapouite_night-sleep': 'Fatigue', 'delapouite_moncler-jacket': 'Coat', 'lorc_trousers': 'Pants', 'delapouite_winter-gloves': 'Gloves',
    'delapouite_winter-hat': 'HatBoots', 'lorc_walking-boot': 'Boot', 'delapouite_lighter': 'Lighter', 'delapouite_wood-pile': 'Wood',
    'delapouite_canned-fish': 'CannedFood', 'delapouite_hot-meal': 'CannedFoodHot', 'delapouite_coffee-cup': 'Cup', 'lorc_snow-bottle': 'CupSnow',
    'delapouite_steam': 'Steam', 'delapouite_gas-stove': 'GasStove', 'delapouite_fuel-tank': 'GasCanister', 'delapouite_walkie-talkie': 'Radio',
    'delapouite_person': 'Person', 'delapouite_save': 'Save', 'delapouite_settings-knobs': 'Settings', 'delapouite_speaker': 'Sound',
    'delapouite_mouse': 'Mouse', 'badges_eye': 'Eye', 'delapouite_exit-door': 'Exit', 'guard13007_pause-button': 'Pause',
    'guard13007_play-button': 'Play', 'lorc_snowflake-2': 'Snowflake', 'lorc_campfire': 'Campfire', 'delapouite_person-in-bed': 'Bed',
    'lorc_hand': 'Hand', 'delapouite_trash-can': 'Drop', 'delapouite_backpack': 'Backpack', 'badges_arrow-up': 'ArrowUp',
    'badges_arrow-down': 'ArrowDown', 'lorc_person-in-blizzard': 'Blizzard',
}


def engine_ids():
    return [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]


def setup_scene():
    sc = bpy.context.scene
    ids = engine_ids()
    sc.render.engine = 'BLENDER_WORKBENCH' if 'BLENDER_WORKBENCH' in ids else ids[0]
    sc.render.resolution_x = sc.render.resolution_y = SIZE
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.view_settings.view_transform = 'Standard'
    sh = sc.display.shading
    sh.light = 'FLAT'
    sh.color_type = 'SINGLE'
    sh.single_color = (1, 1, 1)
    sc.display.render_aa = '16'
    return sc


def render_icon(sc, svg, out_png):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.curves):
        bpy.data.curves.remove(c)
    bpy.ops.import_curve.svg(filepath=svg)
    objs = [o for o in bpy.data.objects if o.type == 'CURVE']
    # the first path in every game-icons file is the black 512 x 512 background square: use it to frame, then drop it
    frame = max(objs, key=lambda o: o.dimensions.x * o.dimensions.y)
    bb = [frame.matrix_world @ v.co for s in frame.data.splines for v in s.bezier_points] or [frame.location]
    xs, ys = [p.x for p in bb], [p.y for p in bb]
    cx, cy, span = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(max(xs) - min(xs), max(ys) - min(ys))
    bpy.data.objects.remove(frame, do_unlink=True)
    cam_data = bpy.data.cameras.new('IconCam')
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = span * (1 + 2 * PAD)
    cam = bpy.data.objects.new('IconCam', cam_data)
    sc.collection.objects.link(cam)
    cam.location = (cx, cy, 1.0)
    sc.camera = cam
    sc.render.filepath = out_png
    bpy.ops.render.render(write_still=True)


sc = setup_scene()
done = 0
for f in sorted(os.listdir(SRC)):
    key = f[:-4]
    if key not in NAMES:
        continue
    render_icon(sc, os.path.join(SRC, f), os.path.join(OUT, 'T_Icon_%s.png' % NAMES[key]))
    done += 1
print('icons rendered', done)
