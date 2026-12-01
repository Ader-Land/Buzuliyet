"""Snow along the walk from Araz's house to the family house (editor). Idempotent: clears Town/RouteSnow first.
- road banks along both edges of main_west (from x -150, where place_araz_exterior.py stops) and main_east, skipping the square, the bridge and buildings
- a snow cap on every bench seat and backrest, and a small mound at the foot of every street lamp and utility pole
All instanced (ABuzInstanceActor, no collision), SM_Item_SnowBank / SM_Item_SnowDriftShort."""
import unreal, math, json, os, random

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
FOLDER = 'Town/RouteSnow'
for a in list(eas.get_all_level_actors()):
    if a.get_folder_path() == FOLDER:
        eas.destroy_actor(a)

V = unreal.Vector
ITEMS = '/Game/Buzuliyet/Environment/Items/SM_Item_'
world_ = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
inst_cls = unreal.load_class(None, '/Script/Buzuliyet.BuzInstanceActor')
rng = random.Random(41)
centres = [(b['x'], b['y'], 7.0) for b in L['buildings']]
exec(open(os.path.join(HERE, 'snow_obstacles.py'), encoding='utf-8').read())   # blocked(x, y): trees, fences, vehicles, props
BRIDGE_X = L['bridges'][0]['at'][0]


def ground_z(x, y, fallback=0.0):
    hit = unreal.SystemLibrary.line_trace_single(world_, V(x * 100, y * 100, 5000), V(x * 100, y * 100, -2000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                 True, [], unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple() if hit else None
    return t[4].z / 100.0 if t and t[0] else fallback


def make_actor(label, mesh, transforms):
    a = eas.spawn_actor_from_class(inst_cls, V(0, 0, 0))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    a.set_mesh(unreal.load_asset(ITEMS + mesh))
    a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent).set_collision_profile_name('NoCollision')
    a.add_instances_from_transforms(transforms)
    a.set_cull_distance(9000)
    return len(transforms)


# ---- road banks
banks = []
square_r = L['square_r']
for road, x_from, x_to in (('main_west', -150.0, -28.0), ('main_east', 28.0, 240.0)):
    pts = L['roads'][road]['pts']
    half = L['roads'][road]['w'] / 2.0
    next_at = 0.0
    dist = 0.0
    for p0, p1 in zip(pts[:-1], pts[1:]):
        seg = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        tx, ty = (p1[0] - p0[0]) / seg, (p1[1] - p0[1]) / seg
        d = 0.0
        while d < seg:
            if dist + d >= next_at:
                next_at += 3.4 + rng.random() * 2.4
                cx, cy = p0[0] + tx * d, p0[1] + ty * d
                if x_from <= cx <= x_to and not (road == 'main_west' and abs(cx - BRIDGE_X) < 10.0) and math.hypot(cx, cy) > square_r + 3:
                    for side in (-1, 1):
                        off = half + 0.9 + rng.random() * 0.8
                        px, py = cx - ty * off * side, cy + tx * off * side
                        if any(math.hypot(px - bx, py - by) < r for bx, by, r in centres) or blocked(px, py) or rng.random() < 0.25:
                            continue
                        yaw = math.degrees(math.atan2(ty, tx)) + (rng.random() - 0.5) * 24.0
                        s = 0.7 + rng.random() * 0.6
                        banks.append(unreal.Transform(V(px * 100, py * 100, (ground_z(px, py) - 0.12) * 100), unreal.Rotator(roll=0, pitch=0, yaw=yaw),
                                                      V(s, s * (0.9 + rng.random() * 0.3), s)))
            d += 0.5
        dist += seg
n_banks = make_actor('RouteSnow_Banks', 'SnowBank', banks)


def instances_of(label):
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == label and a.get_class().get_name() == 'BuzInstanceActor':
            c = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
            return [c.get_instance_transform(i, True) for i in range(c.get_instance_count())]
    return []


# ---- bench caps (bench: 1.8 m long along X, seat top 0.48, back rail top 0.95 at y -0.22)
caps = []
for T in instances_of('Props_Bench'):
    s = T.scale3d
    caps.append(unreal.Transform(T.transform_location(V(0, 0, 48)), T.rotation.rotator(), V(1.3 * s.x, 0.5 * s.y, 0.2 * s.z)))
    caps.append(unreal.Transform(T.transform_location(V(0, -22, 95)), T.rotation.rotator(), V(1.3 * s.x, 0.07 * s.y, 0.14 * s.z)))
n_caps = make_actor('RouteSnow_BenchCaps', 'SnowDriftShort', caps)

# ---- mounds at the foot of lamps and poles
mounds = []
for label in ('Props_StreetLamp', 'Props_UtilityPole'):
    for T in instances_of(label):
        loc = T.translation
        mounds.append(unreal.Transform(V(loc.x, loc.y, loc.z - 6), unreal.Rotator(roll=0, pitch=0, yaw=rng.random() * 360), V(0.5, 0.5, 0.5)))
n_mounds = make_actor('RouteSnow_PostMounds', 'SnowDriftShort', mounds)

les.save_current_level()
print('route snow: banks', n_banks, 'bench caps', n_caps, 'mounds', n_mounds)
