"""Hospital door, heat and interior, Phase 6.C (editor). Idempotent: clears Town/Hospital/Interior first.
- the automatic sliding door (ABuzAutoDoor) replaces the swing doors: opens near the player only while the generator runs (GeneratorOn)
- electric lamps: ABuzInteriorFill with PowerFlag GeneratorOn (warm light on top of the daylight fill) in the halls and on the upper floor
- a usable bed (ABuzBed) where the layout leaves a gap (furnish_interiors.py skips the bed at bx 3.3)
- the backup power corner: a workbench with the battery charger (ABuzCharger), a shelf with the flat battery and a first-aid case
- doctors' clipboards and first-aid cases as decor (the written report itself is Phase 7)
Positions in the building's Blender frame like furnish_interiors.py: lx = bx, ly = -by, rotated by the building yaw."""
import unreal, json, math, os

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))
B = next(b for b in L['buildings'] if b['tag'] == 'Hospital')
M = META[B['type']]
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
FOLDER = 'Town/Hospital/Interior'
for a in list(eas.get_all_level_actors()):
    if a.get_folder_path() == FOLDER or (a.get_folder_path() == 'Town/Doors' and a.get_actor_label().startswith('Hospital_Door')):
        eas.destroy_actor(a)

V = unreal.Vector
ang = math.radians(B['yaw'])
ca, sa = math.cos(ang), math.sin(ang)
ITEMS = '/Game/Buzuliyet/Survival/Items/'
IT = '/Game/Buzuliyet/Environment/Items/'
INT = '/Game/Buzuliyet/Environment/Interiors/SM_I_'


def world(bx, by, z=0.0):
    lx, ly = bx, -by
    return V((B['x'] + lx * ca - ly * sa) * 100, (B['y'] + lx * sa + ly * ca) * 100, (B['z'] + z) * 100)


def label(a, name):
    a.set_actor_label(name)
    a.set_folder_path(FOLDER)
    return a


def static(name, mesh_path, bx, by, phi, z=0.0, collide=True):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, world(bx, by, z), unreal.Rotator(roll=0, pitch=0, yaw=B['yaw'] - phi))
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    c.set_mobility(unreal.ComponentMobility.STATIC)
    c.set_static_mesh(unreal.load_asset(mesh_path))
    c.set_collision_profile_name('BlockAll' if collide else 'NoCollision')
    return label(a, name)


# ---- the automatic door in the doorway (centre of the opening, floor level)
dx, dy = 0.0, M['D'] / 2 - 0.15
door = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzAutoDoor'),
                                  V((B['x'] + dx * ca - dy * sa) * 100, (B['y'] + dx * sa + dy * ca) * 100, (B['z'] + 0.04) * 100), unreal.Rotator(roll=0, pitch=0, yaw=B['yaw']))
door.set_editor_property('opening_width', 200.0)
label(door, 'Hospital_AutoDoor')

# ---- electric lamps: daylight fill as everywhere, warm electric light once the generator runs
fill = unreal.load_class(None, '/Script/Buzuliyet.BuzInteriorFill')
for name, bx, by, z, day in (('Hall_West', -5.0, -2.6, 2.2, 380.0), ('Hall_East', 5.0, -2.6, 2.2, 380.0), ('Back_West', -4.5, 3.2, 2.2, 330.0),
                             ('Back_East', 4.5, 3.2, 2.2, 330.0), ('Power_Corner', 8.2, 3.0, 2.2, 260.0), ('Upper', 0.0, 0.0, 3.3 + 2.2, 330.0)):
    f = eas.spawn_actor_from_class(fill, world(bx, by, z))
    f.set_editor_property('day_intensity', day)
    f.set_editor_property('night_intensity', day * 0.08)
    f.set_editor_property('radius', 700.0)
    f.set_editor_property('power_flag', 'GeneratorOn')
    f.set_editor_property('powered_intensity', 650.0)
    label(f, 'Hospital_Lamp_' + name)

# ---- a usable bed at the gap the layout leaves (back room, bx 3.3)
bed = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzBed'), world(3.3, M['D'] / 2 - 0.3 - 1.04, 0.0), unreal.Rotator(roll=0, pitch=0, yaw=B['yaw'] - 270))
bed.get_component_by_class(unreal.StaticMeshComponent).set_static_mesh(unreal.load_asset(INT + 'HospitalBed'))
bed.set_actor_scale3d(V(1, 1, 1))
label(bed, 'Hospital_Bed')

# ---- the backup power corner: bench with the charger, shelf with the battery
static('Hospital_PowerBench', INT + 'Workbench', 9.2, 2.1, 0)
btz = 0.95                      # the bench top (the mesh bounds include the vise, 14 cm higher)
charger = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzCharger'), world(9.1, 2.1, btz), unreal.Rotator(roll=0, pitch=0, yaw=B['yaw'] - 180))
charger.set_editor_property('flat_battery', unreal.load_asset(ITEMS + 'DA_Item_Battery'))
charger.set_editor_property('charged_battery', unreal.load_asset(ITEMS + 'DA_Item_BatteryCharged'))
charger.set_editor_property('charge_seconds', 60.0)
label(charger, 'Hospital_Charger')
static('Hospital_PowerShelf', INT + 'ShelfWall', 9.465, 4.3, 180)
battery = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzPickupActor'), world(9.45, 4.3, 0.62), unreal.Rotator(roll=0, pitch=0, yaw=B['yaw'] - 180 + 20))
battery.set_editor_property('item', unreal.load_asset(ITEMS + 'DA_Item_Battery'))
battery.set_editor_property('count', 1)
label(battery, 'Hospital_Pickup_Battery')
spare = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzPickupActor'), world(9.45, 4.85, 0.62), unreal.Rotator(roll=0, pitch=0, yaw=B['yaw'] - 180))
spare.set_editor_property('item', unreal.load_asset(ITEMS + 'DA_Item_GasCanister'))
spare.set_editor_property('count', 1)
label(spare, 'Hospital_Pickup_SpareGas')          # a spare gas cartridge: the family door needs gas and there is one cartridge in the market

# ---- decor: first-aid cases and the doctors' clipboards (no pickups; the report text comes in phase 7)
static('Hospital_FirstAid_Shelf', IT + 'SM_Item_FirstAid', 9.45, 3.7, 180, 1.08, False)
static('Hospital_FirstAid_Desk', IT + 'SM_Item_FirstAid', -3.2, 3.2, 270, 0.76, False)
static('Hospital_FirstAid_Reception', IT + 'SM_Item_FirstAid', 4.2, -1.1, 270, 1.1, False)
static('Hospital_Clipboard_Reception', IT + 'SM_Item_Clipboard', 4.2, -2.45, 250, 1.1, False)
static('Hospital_Clipboard_Desk_A', IT + 'SM_Item_Clipboard', -3.2, 2.6, 280, 0.76, False)
static('Hospital_Clipboard_Desk_B', IT + 'SM_Item_Clipboard', -3.0, -2.3, 260, 0.76, False)

les.save_current_level()
print('hospital interior placed; charger bench top z', round(btz, 2))
