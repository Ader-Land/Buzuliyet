"""Workshop interior, Phase 6.E (editor). Idempotent: clears Town/Workshop/Interior first.
- the workshop stove (ABuzFireSource, save point, 8 logs) in the back room where the layout used to put a barrel stove
- the half-finished tractor as ABuzVehicleRepair: the charged battery, the full jerrycan and the ice-breaker blade are fitted to it
- the blade body on a shelf in the hall, the connecting pin on the back-room desk, ABuzWorkbench on the middle bench (joins them)
Positions in the building's Blender frame: lx = bx, ly = -by, rotated by the building yaw (yaw 90: world = (308 + by, 185.5 + bx))."""
import unreal, json, math, os

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))
B = next(b for b in L['buildings'] if b['tag'] == 'Workshop')
M = META[B['type']]
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
FOLDER = 'Town/Workshop/Interior'
for a in list(eas.get_all_level_actors()):
    if a.get_folder_path() == FOLDER:
        eas.destroy_actor(a)

V = unreal.Vector
ang = math.radians(B['yaw'])
ca, sa = math.cos(ang), math.sin(ang)
ITEMS = '/Game/Buzuliyet/Survival/Items/'
IT = '/Game/Buzuliyet/Environment/Items/'
MD = '/Game/Buzuliyet/Environment/Materials/'
I = lambda n: unreal.load_asset(ITEMS + 'DA_Item_' + n)


def world(bx, by, z=0.0):
    lx, ly = bx, -by
    return V((B['x'] + lx * ca - ly * sa) * 100, (B['y'] + lx * sa + ly * ca) * 100, (B['z'] + z) * 100)


def label(a, name):
    a.set_actor_label(name)
    a.set_folder_path(FOLDER)
    return a


def spawn(cls_path, name, bx, by, z, phi=0.0, **props):
    a = eas.spawn_actor_from_class(unreal.load_class(None, cls_path), world(bx, by, z), unreal.Rotator(roll=0, pitch=0, yaw=B['yaw'] - phi))
    for k, v in props.items():
        a.set_editor_property(k, v)
    return label(a, name)


# ---- the stove: back room, left of the desk; wood beside it
stove = spawn('/Script/Buzuliyet.BuzFireSource', 'Workshop_Stove', -6.0, 4.8, 0.0, 0.0, accepted_fuel=[I('Wood')], lighter_item=I('Lighter'), is_save_point=True)
stove.get_component_by_class(unreal.StaticMeshComponent).set_static_mesh(unreal.load_asset(IT + 'SM_Item_Stove'))
stove.set_actor_scale3d(V(1, 1, 1))
spawn('/Script/Buzuliyet.BuzPickupActor', 'Workshop_Pickup_Wood_A', -5.1, 5.15, 0.0, 0.0, item=I('Wood'), count=4)
spawn('/Script/Buzuliyet.BuzPickupActor', 'Workshop_Pickup_Wood_B', -4.8, 5.15, 0.0, 40.0, item=I('Wood'), count=4)

# ---- the tractor (nose towards the garage doors); materials as the indoor instances of the furnishing script
tractor = spawn('/Script/Buzuliyet.BuzVehicleRepair', 'Workshop_Tractor', -4.9, -0.1, 0.0, 270.0,
                battery_item=I('BatteryCharged'), fuel_item=I('FuelCanFull'), blade_item=I('IceBlade'))
tc = tractor.get_component_by_class(unreal.StaticMeshComponent)
tmesh = unreal.load_asset('/Game/Buzuliyet/Environment/Props/SM_P_Tractor')
tc.set_static_mesh(tmesh)
for i, s in enumerate(list(tmesh.static_materials)):
    nm = str(s.material_slot_name).replace('V_', '')
    if nm == 'Paint':
        nm = 'PaintTractor'
    mp = MD + 'MI_I_' + nm
    if unreal.EditorAssetLibrary.does_asset_exist(mp):
        tc.set_material(i, unreal.load_asset(mp))
for c in tractor.get_components_by_class(unreal.StaticMeshComponent):
    n = c.get_name()
    if n == 'BatteryMesh':
        c.set_relative_location(V(175, -38, 44), False, False)        # on the front weight carrier, visible from the doors
    elif n == 'FuelMesh':
        c.set_relative_location(V(172, 40, 44), False, False)
        c.set_relative_rotation(unreal.Rotator(roll=0, pitch=0, yaw=90), False, False)
    elif n == 'BladeMesh':
        c.set_relative_location(V(215, 0, 38), False, False)           # stood up against the nose, the beam running back to it
        c.set_relative_rotation(unreal.Rotator(roll=0, pitch=-78, yaw=180), False, False)

# ---- the bench where the blade is joined (the middle one along the right wall)
spawn('/Script/Buzuliyet.BuzWorkbench', 'Workshop_AssemblyBench', 8.28, -0.9, 0.96, 180.0,
      blade_body=I('BladeBody'), blade_pin=I('BladePin'), blade=I('IceBlade'))

# ---- the two blade parts
spawn('/Script/Buzuliyet.BuzPickupActor', 'Workshop_Pickup_BladeBody', 5.0, M['D'] / 2 - 3.0 - 0.28, 0.63, 270.0, item=I('BladeBody'), count=1)
spawn('/Script/Buzuliyet.BuzPickupActor', 'Workshop_Pickup_BladePin', 2.5, M['D'] / 2 - 0.3 - 0.25, 0.78, 270.0 + 30.0, item=I('BladePin'), count=1)

# the indoor volume's floor sat exactly at the stove's base (it stood on the boundary and counted as outside): lift and heighten it
for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'Workshop_Indoor':
        loc = a.get_actor_location()
        a.set_actor_location(V(loc.x, loc.y, (B['z'] + 1.3) * 100), False, False)
        a.get_component_by_class(unreal.BoxComponent).set_box_extent(V(860, 560, 230))

les.save_current_level()
print('workshop interior placed')
