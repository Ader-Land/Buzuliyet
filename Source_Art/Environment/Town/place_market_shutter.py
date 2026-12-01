"""Market problem, Phase 5.B (editor). Idempotent: clears Town/Market/Shutter first.
- ABuzShutter in the market's doorway (front faces +Y, the square side), crowbar breaks the ice, jack lifts it
- the abandoned sedan with its boot open (SM_P_Car_Sedan_OpenTrunk) parked on the street to the north of the market, with the crowbar and the jack lying in the boot"""
import unreal, math, json, os

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))
B = next(b for b in L['buildings'] if b['tag'] == 'Market')
M = META[B['type']]
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
FOLDER = 'Town/Market/Shutter'
for a in list(eas.get_all_level_actors()):
    if a.get_folder_path() == FOLDER:
        eas.destroy_actor(a)

V = unreal.Vector
ITEMS = '/Game/Buzuliyet/Survival/Items/'
item = lambda n: unreal.load_asset(ITEMS + n)
world_ = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def ground_z(x, y, fallback):
    hit = unreal.SystemLibrary.line_trace_single(world_, V(x * 100, y * 100, 5000), V(x * 100, y * 100, -2000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                 True, [], unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple() if hit else None
    return t[4].z / 100.0 if t and t[0] else fallback


# ---- the shutter: in front of the double door (door_u 4.6 from the left corner), pivot at the top of the curtain
lx = -M['W'] / 2 + M['door_u']
ly = M['D'] / 2 + 0.04
sx, sy, sz = B['x'] + lx, B['y'] + ly, B['z'] + 2.52
sh = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzShutter'), V(sx * 100, sy * 100, sz * 100), unreal.Rotator(roll=0, pitch=0, yaw=90))
sh.set_editor_property('break_item', item('DA_Item_Crowbar'))
sh.set_editor_property('lift_item', item('DA_Item_Jack'))
sh.set_actor_label('Market_Shutter')
sh.set_folder_path(FOLDER)

# ---- the abandoned sedan: north street, a few metres from the doorway, boot towards the market
CAR_X, CAR_Y, CAR_YAW = -6.5, -44.5, 90.0          # nose to the south (+Y), boot to the north (-Y)
cz = ground_z(CAR_X, CAR_Y, B['z'])
car = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(CAR_X * 100, CAR_Y * 100, (cz - 0.1) * 100), unreal.Rotator(roll=0, pitch=0, yaw=CAR_YAW))
c = car.get_component_by_class(unreal.StaticMeshComponent)
c.set_mobility(unreal.ComponentMobility.STATIC)
c.set_static_mesh(unreal.load_asset('/Game/Buzuliyet/Environment/Props/SM_P_Car_Sedan_OpenTrunk'))
car.set_actor_label('Market_AbandonedCar')
car.set_folder_path(FOLDER)

# ---- crowbar and jack in the boot (car frame: x forward, boot floor 0.5 m, spare wheel top 0.69 m)
pick_cls = unreal.load_class(None, '/Script/Buzuliyet.BuzPickupActor')
for label, it, off, yaw in (('Market_Pickup_Crowbar', 'DA_Item_Crowbar', V(-1.62, 0.18, 0.70), 90.0), ('Market_Pickup_Jack', 'DA_Item_Jack', V(-1.40, -0.42, 0.50), 0.0)):
    wp = car.get_actor_transform().transform_location(V(off.x * 100, off.y * 100, off.z * 100 + 10))
    p = eas.spawn_actor_from_class(pick_cls, wp, unreal.Rotator(roll=0, pitch=0, yaw=CAR_YAW + yaw))
    p.set_editor_property('item', item(it))
    p.set_editor_property('count', 1)
    p.set_actor_label(label)
    p.set_folder_path(FOLDER)

les.save_current_level()
print('market shutter placed; car z', round(cz, 2), 'shutter at', round(sx, 2), round(sy, 2), round(sz, 2))
