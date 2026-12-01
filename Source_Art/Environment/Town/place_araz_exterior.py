"""Snow drifts, icicles and road banks around Araz's house on L_Town (editor). Idempotent: clears Town/ArazHouse/Exterior first.
House drifts and icicles use the plan frame of place_araz_decor.py (lx, ly metres from the house centre; the door wall is ly +3.0, porch
roof reaches ly +4.6, eaves hang at z 2.25). Road banks follow the main_west road for its first stretch, both sides, and skip buildings."""
import unreal, math, json, os, random

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
B = next(b for b in L['buildings'] if b['tag'] == 'ArazHouse')
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
FOLDER = 'Town/ArazHouse/Exterior'
for a in list(eas.get_all_level_actors()):
    if a.get_folder_path() == FOLDER:
        eas.destroy_actor(a)

ca, sa = math.cos(math.radians(B['yaw'])), math.sin(math.radians(B['yaw']))
V = unreal.Vector
ITEMS = '/Game/Buzuliyet/Environment/Items/SM_Item_'
GROUND = -0.05                  # relative to the house base level


def world(lx, ly, lz=0.0):
    return V((B['x'] + lx * ca - ly * sa) * 100, (B['y'] + lx * sa + ly * ca) * 100, (B['z'] + lz) * 100)


def place(mesh, label, lx, ly, lz, theta=0.0, scale=1.0):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, world(lx, ly, lz), unreal.Rotator(roll=0, pitch=0, yaw=B['yaw'] + theta))
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    c.set_mobility(unreal.ComponentMobility.STATIC)
    c.set_static_mesh(unreal.load_asset(ITEMS + mesh))
    c.set_collision_profile_name('NoCollision')
    a.set_actor_scale3d(V(scale, scale, scale))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


# ---- drifts against the walls: the door wall either side of the porch (porch spans lx -2.4..-0.4), and the two gable ends
for lbl, mesh, lx, ly, th in (
        ('Drift_FrontW', 'SnowDriftLong', -3.5, 3.4, 4.0), ('Drift_FrontE1', 'SnowDriftLong', 1.5, 3.42, -3.0),
        ('Drift_FrontE2', 'SnowDriftShort', 3.7, 3.36, 6.0), ('Drift_Porch', 'SnowDriftShort', -1.4, 4.7, 0.0),
        ('Drift_GableE', 'SnowDriftLong', 4.9, -0.6, 90.0), ('Drift_GableW', 'SnowDriftShort', -4.9, 1.2, 90.0),
        ('Drift_Back', 'SnowDriftLong', -1.0, -3.6, 177.0)):
    place(mesh, 'ArazHouse_' + lbl, lx, ly, GROUND, th)

# ---- icicles hanging from the eaves of the door wall (eave z 2.25; main roof edge at ly +3.67, porch roof edge at ly +4.6)
for lbl, lx, ly in (('FrontW', -3.5, 3.62), ('Porch', -1.4, 4.56), ('FrontE1', 1.5, 3.62), ('FrontE2', 3.5, 3.62)):
    place('Icicles', 'ArazHouse_Icicles_' + lbl, lx, ly, 2.25, 270.0)

# ---- banks along the road edges
roads = L['roads']['main_west']
pts = roads['pts']
half = roads['w'] / 2.0
rng = random.Random(5)
centres = [(b['x'], b['y'], 7.0) for b in L['buildings']]
exec(open(os.path.join(HERE, 'snow_obstacles.py'), encoding='utf-8').read())   # blocked(x, y): trees, fences, vehicles, props
world_ = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def ground_z(x, y, fallback):
    hit = unreal.SystemLibrary.line_trace_single(world_, V(x * 100, y * 100, 5000), V(x * 100, y * 100, -2000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                 True, [], unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple() if hit else None
    return t[4].z / 100.0 if t and t[0] else fallback


transforms = []
dist = 0.0
next_at = 0.0
for p0, p1 in zip(pts[:-1], pts[1:]):
    seg = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    tx, ty = (p1[0] - p0[0]) / seg, (p1[1] - p0[1]) / seg
    d = 0.0
    while d < seg:
        if dist + d >= next_at:
            next_at += 3.4 + rng.random() * 2.4
            cx, cy = p0[0] + tx * d, p0[1] + ty * d
            if cx < -207.0:
                d += 0.5
                continue
            if cx > -150.0:
                break
            for side in (-1, 1):
                off = half + 0.9 + rng.random() * 0.8
                px, py = cx - ty * off * side, cy + tx * off * side
                if any(math.hypot(px - bx, py - by) < r for bx, by, r in centres) or blocked(px, py):
                    continue
                if rng.random() < 0.25:
                    continue
                yaw = math.degrees(math.atan2(ty, tx)) + (rng.random() - 0.5) * 24.0
                s = 0.7 + rng.random() * 0.6
                transforms.append(unreal.Transform(V(px * 100, py * 100, (ground_z(px, py, B['z']) - 0.12) * 100), unreal.Rotator(roll=0, pitch=0, yaw=yaw), V(s, s * (0.9 + rng.random() * 0.3), s)))
        d += 0.5
    dist += seg
inst = unreal.load_class(None, '/Script/Buzuliyet.BuzInstanceActor')
a = eas.spawn_actor_from_class(inst, V(0, 0, 0))
a.set_actor_label('ArazHouse_RoadBanks')
a.set_folder_path(FOLDER)
a.set_mesh(unreal.load_asset(ITEMS + 'SnowBank'))
a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent).set_collision_profile_name('NoCollision')
a.add_instances_from_transforms(transforms)
a.set_cull_distance(9000)

les.save_current_level()
print('araz exterior placed, banks', len(transforms))
