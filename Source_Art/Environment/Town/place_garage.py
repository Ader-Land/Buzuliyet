"""The father's garage, Phase 5.F (editor). Idempotent: clears Town/FamilyHouse/Garage first.
The shed 25 m south of the family house (layout tag 'shed' at (261, 30)) becomes the garage: a double door in its doorway, an indoor volume, a faint fill
light, a workbench with the father's pickaxe on it (takes one slot; sets PickaxeTaken), a tool rack, tyres and crates.
The workshop road's ice heap (294, 168) can be dug out with the pickaxe once the Midpoint flag is set (8 s hold); the exit wall (250, 497) stays closed.
Positions use the building's Blender frame like furnish_interiors.py: world x = B.x + bx*cos - (-by)*sin ..., i.e. lx = bx, ly = -by."""
import unreal, json, math, os

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))
B = next(b for b in L['buildings'] if b['type'] == 'SM_B_Shed_01' and abs(b['x'] - 261) < 6 and abs(b['y'] - 30) < 6)
M = META[B['type']]
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
FOLDER = 'Town/FamilyHouse/Garage'
for a in list(eas.get_all_level_actors()):
    if a.get_folder_path() == FOLDER:
        eas.destroy_actor(a)

V = unreal.Vector
ang = math.radians(B['yaw'])
ca, sa = math.cos(ang), math.sin(ang)
INT = '/Game/Buzuliyet/Environment/Interiors/SM_I_'


def world(bx, by, z=0.0):
    lx, ly = bx, -by
    return V((B['x'] + lx * ca - ly * sa) * 100, (B['y'] + lx * sa + ly * ca) * 100, (B['z'] + z) * 100)


def label(a, name):
    a.set_actor_label(name)
    a.set_folder_path(FOLDER)
    return a


def prop(name, mesh, bx, by, phi, z=0.0):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, world(bx, by, z), unreal.Rotator(roll=0, pitch=0, yaw=B['yaw'] - phi))
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    c.set_mobility(unreal.ComponentMobility.STATIC)
    c.set_static_mesh(unreal.load_asset(INT + mesh))
    return label(a, name)


# ---- the double door in the front doorway (as place_doors.py hangs them)
LEAF = unreal.load_asset('/Game/Buzuliyet/Environment/Kit/SM_Kit_Door_90')
DOOR = unreal.load_class(None, '/Script/Buzuliyet.BuzDoor')
OW, OH = 1.76, 2.0          # measured on the doorway
u = M['door_u']
for side, (du, hinge_left) in (('L', (-OW / 4 + 0.0, True)), ('R', (OW / 4, False))):
    uu = u - OW / 2 + 0.02 if hinge_left else u + OW / 2 - 0.02
    lx = -M['W'] / 2 + uu
    ly = M['D'] / 2 - 0.15
    x = B['x'] + lx * ca - ly * sa
    y = B['y'] + lx * sa + ly * ca
    d = eas.spawn_actor_from_class(DOOR, V(x * 100, y * 100, (B['z'] + 0.04) * 100), unreal.Rotator(roll=0, pitch=0, yaw=B['yaw'] + (0 if hinge_left else 180)))
    d.set_actor_scale3d(V((OW / 2 - 0.04) / 0.88, 1.0, (OH - 0.03) / 2.08))
    d.get_component_by_class(unreal.StaticMeshComponent).set_static_mesh(LEAF)
    d.set_editor_property('default_swing_sign', 1.0)
    label(d, 'Garage_Door%s' % side)

# ---- indoor volume (cold stays out of the shed's heat model like every other building) and a faint fill
vol = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzIndoorVolume'), world(0, 0, 1.3), unreal.Rotator(roll=0, pitch=0, yaw=B['yaw']))
vol.get_component_by_class(unreal.BoxComponent).set_box_extent(V((M['W'] / 2 - 0.3) * 100, (M['D'] / 2 - 0.3) * 100, 130))
label(vol, 'Garage_Indoor')
fill = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzInteriorFill'), world(0, 0, 2.1))
fill.set_editor_property('day_intensity', 330.0)
fill.set_editor_property('radius', 550.0)
fill.set_editor_property('night_intensity', 330.0 * 0.08)
label(fill, 'Garage_Fill')

# ---- furnishing: bench along the back wall, tool rack on the left wall, tyres and crates on the right
prop('Garage_Workbench', 'Workbench', 0.9, 1.55, 270)
prop('Garage_ToolRack', 'ToolRack', -2.67, 0.4, 0)
prop('Garage_Tyres', 'TireStack', 2.3, -1.4, 0)
prop('Garage_Crates', 'CrateStack', 2.3, 0.2, 0)
prop('Garage_Boxes', 'Boxes', -2.3, 1.55, 0)

# ---- the father's pickaxe on the bench
bench_top = unreal.load_asset(INT + 'Workbench').get_bounds()
bz = (bench_top.origin.z + bench_top.box_extent.z) / 100.0
pick = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzPickupActor'), world(0.9, 1.55, bz + 0.02), unreal.Rotator(roll=0, pitch=0, yaw=B['yaw'] - 270 + 20))
pick.set_editor_property('item', unreal.load_asset('/Game/Buzuliyet/Survival/Items/DA_Item_Pickaxe'))
pick.set_editor_property('count', 1)
pick.set_editor_property('flag_on_pickup', 'PickaxeTaken')
label(pick, 'Garage_Pickup_Pickaxe')

# ---- the workshop road's ice heap: digging with the pickaxe after the midpoint; the exit wall is left alone
for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'IceBarrier_WorkshopRoad':
        a.set_editor_property('clearable_with_tool', True)
        a.set_editor_property('tool_item', unreal.load_asset('/Game/Buzuliyet/Survival/Items/DA_Item_Pickaxe'))
        a.set_editor_property('dig_seconds', 8.0)
        a.set_editor_property('required_flag', 'Midpoint')
        a.set_editor_property('flag_on_open', 'WorkshopRoadOpen')
    elif a.get_class().get_name() == 'BuzIceBarrier':
        a.set_editor_property('clearable_with_tool', False)
        print('left closed:', a.get_actor_label())

les.save_current_level()
print('garage placed; bench top z', round(bz, 2))
