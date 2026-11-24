"""Builds /Game/Buzuliyet/Maps/L_MainMenu (editor): an empty persistent level that streams L_Town in, a camera tagged
MenuCamera looking over the frozen town at dusk, and ABuzMenuGameMode as its game mode. Idempotent."""
import unreal, json, os, math, array

MAP = '/Game/Buzuliyet/Maps/L_MainMenu'
TOWN = '/Game/Buzuliyet/Maps/L_Town'
HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town\Terrain"
HM = json.load(open(os.path.join(HERE, 'height_meta.json')))
H = array.array('f')
with open(os.path.join(HERE, 'height.bin'), 'rb') as f:
    H.frombytes(f.read())


def tz(x, y):
    fx, fy = (x - HM['x0']) / HM['cell'], (y - HM['y0']) / HM['cell']
    ix, iy = int(fx), int(fy)
    return H[iy * HM['nx'] + ix]


les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if unreal.EditorAssetLibrary.does_asset_exist(MAP):
    les.load_level(MAP)
else:
    les.new_level(MAP)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for a in list(eas.get_all_level_actors()):
    if isinstance(a, unreal.CameraActor):
        eas.destroy_actor(a)

# stream the town in, always loaded
if not any(str(l.get_world_asset_package_name()) == TOWN for l in unreal.EditorLevelUtils.get_levels(world) if hasattr(l, 'get_world_asset_package_name')):
    try:
        unreal.EditorLevelUtils.add_level_to_world(world, TOWN, unreal.LevelStreamingAlwaysLoaded)
    except Exception as e:
        print('add level', e)

# camera: on the slope north of the square, looking south over the roofs towards the east lobe
cx, cy = 35.0, -118.0
cz = tz(cx, cy) + 16.0
target = (40.0, 10.0, 3.0)
yaw = math.degrees(math.atan2(target[1] - cy, target[0] - cx))
pitch = math.degrees(math.atan2(target[2] - cz, math.hypot(target[0] - cx, target[1] - cy)))
cam = eas.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(cx * 100, cy * 100, cz * 100), unreal.Rotator(roll=0, pitch=pitch, yaw=yaw))
cam.set_actor_label('MenuCamera')
cam.tags = ['MenuCamera']
cc = cam.get_component_by_class(unreal.CameraComponent)
cc.set_editor_property('field_of_view', 62.0)

ws = world.get_world_settings()
ws.set_editor_property('default_game_mode', unreal.load_class(None, '/Script/Buzuliyet.BuzMenuGameMode'))
les.save_current_level()
print('menu level ready; camera', round(cx), round(cy), round(cz, 1), 'yaw', round(yaw, 1), 'pitch', round(pitch, 1))
