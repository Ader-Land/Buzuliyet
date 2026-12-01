"""Family house, Phase 5.D (editor). Idempotent: clears Town/FamilyHouse/Interior first.
- the front door melts from a burning fire source near it (45 s): ABuzFrozenDoor heat mode; a wind-shelter volume on the doorstep lets the camping stove burn there
- stove (save point, wood), the bed (ABuzBed, usable after the Midpoint flag) in place of the plain bed mesh, a half-finished table, kettle, blanket: empty but recently left
- an entry trigger inside the door: inner-voice lines on the first step in (no recorder hint here; the message is Phase 5.E)
Positions in the building's frame like place_araz_house.py: world(lx, ly) with lx = bx, ly = -by (Blender frame)."""
import unreal, json, math, os

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
B = next(b for b in L['buildings'] if b['tag'] == 'FamilyHouse')
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
FOLDER = 'Town/FamilyHouse/Interior'
for a in list(eas.get_all_level_actors()):
    if a.get_folder_path() == FOLDER:
        eas.destroy_actor(a)

ang = math.radians(B['yaw'])
ca, sa = math.cos(ang), math.sin(ang)
V = unreal.Vector
ITEMS = '/Game/Buzuliyet/Survival/Items/'
I = lambda n: unreal.load_asset(ITEMS + n)
IT = '/Game/Buzuliyet/Environment/Items/'
wood, lighter = I('DA_Item_Wood'), I('DA_Item_Lighter')


def world(lx, ly, lz=0.0):
    return V((B['x'] + lx * ca - ly * sa) * 100, (B['y'] + lx * sa + ly * ca) * 100, (B['z'] + lz) * 100)


def spawn(cls_path, label, lx, ly, lz, yaw_off=0.0, mesh=None, **props):
    a = eas.spawn_actor_from_class(unreal.load_class(None, cls_path), world(lx, ly, lz), unreal.Rotator(roll=0, pitch=0, yaw=B['yaw'] + yaw_off))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    for k, v in props.items():
        a.set_editor_property(k, v)
    if mesh:
        a.get_component_by_class(unreal.StaticMeshComponent).set_static_mesh(unreal.load_asset(mesh))
        a.set_actor_scale3d(V(1, 1, 1))
    return a


# ---- the stove against the living room's back wall (left of the door), wood beside it (GDD: 6-8 logs in every shelter)
spawn('/Script/Buzuliyet.BuzFireSource', 'FamilyHouse_Stove', -3.0, -2.7, 0.0, mesh=IT + 'SM_Item_Stove', accepted_fuel=[wood], lighter_item=lighter, is_save_point=True)
spawn('/Script/Buzuliyet.BuzPickupActor', 'FamilyHouse_Pickup_Wood_A', -2.3, -2.9, 0.0, item=wood, count=4)
spawn('/Script/Buzuliyet.BuzPickupActor', 'FamilyHouse_Pickup_Wood_B', -2.0, -2.9, 0.0, 40.0, item=wood, count=4)

# ---- the bed upstairs (the layout leaves the big room's bed out for it); usable only after the Midpoint
spawn('/Script/Buzuliyet.BuzBed', 'FamilyHouse_Bed', -1.7, -2.14, 2.6, -270.0, mesh='/Game/Buzuliyet/Environment/Interiors/SM_I_BedDouble', required_flag='Midpoint')

# ---- lived-in leftovers, placed on the interior pieces that furnish_interiors.py put in the house
HISM = unreal.HierarchicalInstancedStaticMeshComponent


def pieces(mesh_label):
    out = []
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == 'Interiors_' + mesh_label:
            c = a.get_component_by_class(HISM)
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                if math.hypot(t.translation.x / 100 - B['x'], t.translation.y / 100 - B['y']) < 6.0 and t.translation.z / 100 < B['z'] + 1.5:
                    out.append(t)
    return out


def decor(label, mesh_path, loc, yaw):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, loc, unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    c.set_mobility(unreal.ComponentMobility.STATIC)
    c.set_static_mesh(unreal.load_asset(mesh_path))
    c.set_collision_profile_name('NoCollision')
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def top(mesh_path):
    b = unreal.load_asset(mesh_path).get_bounds()
    return b.origin.z + b.box_extent.z


tabs = pieces('Table')
for k, t in enumerate(tabs[:2]):
    z = t.translation.z + top('/Game/Buzuliyet/Environment/Interiors/SM_I_Table')
    decor('FamilyHouse_TableSet_%d' % k, IT + 'SM_Item_TableSet', V(t.translation.x, t.translation.y, z), t.rotation.rotator().yaw + 20 * k)
for k, t in enumerate(pieces('KitchenUnit')[:1]):
    z = t.translation.z + top('/Game/Buzuliyet/Environment/Interiors/SM_I_KitchenUnit')
    decor('FamilyHouse_Kettle', IT + 'SM_Item_Kettle', V(t.translation.x, t.translation.y, z), t.rotation.rotator().yaw)
for k, t in enumerate(pieces('Sofa')[:1]):
    z = t.translation.z + 0.43 * 100
    decor('FamilyHouse_Blanket', IT + 'SM_Item_Blanket', V(t.translation.x, t.translation.y, z), t.rotation.rotator().yaw + 90)
# the recorder at the end of the table, away from the leftovers (not a pickup: it takes no slot)
for k, t in enumerate(tabs[:1]):
    yaw = t.rotation.rotator().yaw
    off = V(math.cos(math.radians(yaw)) * 42, math.sin(math.radians(yaw)) * 42, 0)
    z = t.translation.z + top('/Game/Buzuliyet/Environment/Interiors/SM_I_Table')
    rec = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzVoiceRecorder'), V(t.translation.x + off.x, t.translation.y + off.y, z), unreal.Rotator(roll=0, pitch=0, yaw=yaw + 200))
    rec.set_actor_label('FamilyHouse_Recorder')
    rec.set_folder_path(FOLDER)
print('tables', len(tabs))

# ---- the front door: heat mode (hot water is not enough), melts in 45 s beside a burning fire; sets FamilyDoorOpen
door = next(a for a in eas.get_all_level_actors() if a.get_actor_label() == 'FamilyHouse_Door_5')
door.set_editor_property('heat_thaw', True)
door.set_editor_property('heat_thaw_seconds', 45.0)
door.set_editor_property('thaw_radius', 250.0)
door.set_editor_property('flag_on_open', 'FamilyDoorOpen')
dl = door.get_actor_location()

# ---- a wind-shelter volume on the doorstep (the GDD "kapi girintisi"): only fires use it, the player's heat model is unchanged
vol = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzIndoorVolume'), V(dl.x - 160, dl.y, dl.z + 100))
vol.set_editor_property('affects_player_heat', False)
vol.get_component_by_class(unreal.BoxComponent).set_box_extent(V(130, 150, 150))
vol.set_actor_label('FamilyHouse_DoorAlcove')
vol.set_folder_path(FOLDER)

# ---- first steps inside: the call and the empty house
trig = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzStoryTrigger'), V(dl.x + 120, dl.y + 20, dl.z + 100), unreal.Rotator(roll=0, pitch=0, yaw=0))
trig.set_editor_property('extent', V(110, 160, 150))
trig.set_editor_property('lines', ['FamilyHouse_Call', 'FamilyHouse_Empty', 'FamilyHouse_Lamp'])
trig.set_actor_label('FamilyHouse_EntryTrigger')
trig.set_folder_path(FOLDER)

# ---- leaving the house after the message: the midpoint (a zone just outside the door, armed by MessageHeard)
mid = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzStoryTrigger'), V(dl.x - 280, dl.y, dl.z + 100), unreal.Rotator(roll=0, pitch=0, yaw=0))
mid.set_editor_property('extent', V(120, 220, 150))
mid.set_editor_property('required_flag', 'MessageHeard')
mid.set_editor_property('set_flag', 'Midpoint')
mid.set_editor_property('lines', ['Message_After_1', 'Message_After_2', 'Radio_B5_1', 'Radio_B5_2', 'Radio_B5_3'])
mid.set_actor_label('FamilyHouse_MidpointTrigger')
mid.set_folder_path(FOLDER)

# the window lamp burns low (oil nearly out)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'FamilyHouse_LampLight':
        a.get_component_by_class(unreal.PointLightComponent).set_editor_property('intensity', 22.0)

# faint daylight fill, like the other rooms (cold, shadowless; nearly dark at night)
fill = unreal.load_class(None, '/Script/Buzuliyet.BuzInteriorFill')
for label, lx, ly, lz, day in (('FamilyHouse_Fill_Living', -2.0, 0.0, 2.2, 420.0), ('FamilyHouse_Fill_Kitchen', 2.5, 0.0, 2.2, 300.0), ('FamilyHouse_Fill_Upstairs', -1.5, 0.0, 4.8, 250.0)):
    f = eas.spawn_actor_from_class(fill, world(lx, ly, lz))
    f.set_editor_property('day_intensity', day)
    f.set_editor_property('radius', 650.0)
    f.set_editor_property('night_intensity', day * 0.08)
    f.set_actor_label(label)
    f.set_folder_path(FOLDER)

les.save_current_level()
print('family house furnished')
