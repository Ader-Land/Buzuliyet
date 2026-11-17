"""Places vehicles, street furniture and yard props on L_Town (editor; needs layout_final.json and the Props meshes)."""
import unreal, json, math, os, array, random

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))
HM = json.load(open(os.path.join(HERE, 'Terrain', 'height_meta.json')))
HEIGHT = array.array('f')
with open(os.path.join(HERE, 'Terrain', 'height.bin'), 'rb') as f:
    HEIGHT.frombytes(f.read())
R = random.Random(404)
M = 100.0


def tz(x, y):
    fx = (x - HM['x0']) / HM['cell']
    fy = (y - HM['y0']) / HM['cell']
    ix = max(0, min(int(math.floor(fx)), HM['nx'] - 2))
    iy = max(0, min(int(math.floor(fy)), HM['ny'] - 2))
    tx, ty = fx - ix, fy - iy
    n = HM['nx']
    a, b = HEIGHT[iy * n + ix], HEIGHT[iy * n + ix + 1]
    c, d = HEIGHT[(iy + 1) * n + ix], HEIGHT[(iy + 1) * n + ix + 1]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty


def inside_building(x, y, pad=1.2):
    for b in L['buildings']:
        m = META[b['type']]
        if math.hypot(x - b['x'], y - b['y']) > math.hypot(m['W'], m['D']) / 2 + 3:
            continue
        a = math.radians(b['yaw'])
        dx, dy = x - b['x'], y - b['y']
        rx = dx * math.cos(a) + dy * math.sin(a)
        ry = -dx * math.sin(a) + dy * math.cos(a)
        if abs(rx) < m['W'] / 2 + pad and abs(ry) < m['D'] / 2 + pad:
            return True
    return False


les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
inst_cls = unreal.load_class(None, '/Script/Buzuliyet.BuzInstanceActor')
P = '/Game/Buzuliyet/Environment/Props/'
les.load_level('/Game/Buzuliyet/Maps/L_Town')
for a in eas.get_all_level_actors():
    if a.get_folder_path() == 'Town/Props':
        eas.destroy_actor(a)
bins = {}
singles = []


def put(mesh, x, y, yaw, scale=1.0, dz=0.0, tilt=0.0):
    z = tz(x, y) + dz
    bins.setdefault(mesh, []).append(unreal.Transform(unreal.Vector(x * M, y * M, z * M),
                                                      unreal.Rotator(roll=R.uniform(-tilt, tilt), pitch=R.uniform(-tilt, tilt), yaw=yaw),
                                                      unreal.Vector(scale, scale, scale)))


def road_samples(name, step, off, side):
    pts = L['roads'][name]['pts']
    out = []
    acc = R.uniform(0, step)
    for a, b in zip(pts[:-1], pts[1:]):
        Lg = math.hypot(b[0] - a[0], b[1] - a[1])
        tdx, tdy = (b[0] - a[0]) / Lg, (b[1] - a[1]) / Lg
        while acc < Lg:
            o = L['roads'][name]['w'] / 2 + off
            # (x, y, road heading, outward normal angle): the normal points from the road towards this side
            out.append((a[0] + tdx * acc - tdy * side * o, a[1] + tdy * acc + tdx * side * o, math.degrees(math.atan2(tdy, tdx)),
                        math.degrees(math.atan2(tdx * side, -tdy * side))))
            acc += step
        acc -= Lg
    return out


# ---- utility poles and street lamps along the main streets
n = {'pole': 0, 'lamp': 0}
pole_runs = []
for name in ('main_west', 'main_east', 'south', 'north', 'to_workshop'):
    run = []
    for (x, y, yaw, nang) in road_samples(name, 38.0, 1.4, 1):
        if not inside_building(x, y) and math.hypot(x, y) > 30:
            put('SM_P_UtilityPole', x, y, nang, dz=-0.05)       # the cross arm lies across the road
            n['pole'] += 1
            run.append((x, y, tz(x, y) - 0.05, nang))
        else:
            run.append(None)
    pole_runs.append(run)
    for (x, y, yaw, nang) in road_samples(name, 26.0, 1.0, -1):
        if not inside_building(x, y) and math.hypot(x, y) > 30 and name != 'to_workshop':
            put('SM_P_StreetLamp', x, y, nang + 180)            # the lamp arm (+X) reaches over the road
            n['lamp'] += 1
# square: fountain, monument, benches, lamps, bus shelter
put('SM_P_Fountain', 0, 0, 0)
put('SM_P_Monument', -9, 10, 20)
for k in range(8):
    a = 2 * math.pi * k / 8 + 0.4
    put('SM_P_Bench', math.cos(a) * 16, math.sin(a) * 16, math.degrees(a) + 90)
for k in range(10):
    a = 2 * math.pi * k / 10
    put('SM_P_StreetLamp', math.cos(a) * 24, math.sin(a) * 24, math.degrees(a) + 180)
put('SM_P_BusShelter', 30, 14, 90)
put('SM_P_TrashBin', 14, -12, 0)
put('SM_P_TrashBin', -13, 15, 0)

# ---- abandoned vehicles: on the roads, slightly askew, some half-buried
cars = 0
for name in ('main_west', 'main_east', 'south', 'north', 'to_workshop', 'to_exit', 'back_north_w', 'back_south_w', 'back_north_e', 'back_south_e'):
    for (x, y, yaw, _n) in road_samples(name, R.uniform(55, 90), R.uniform(-0.8, 1.4), R.choice((-1, 1))):
        if inside_building(x, y, 2.0) or math.hypot(x, y) < 28:
            continue
        kind = R.choices(['SM_P_Car_Sedan', 'SM_P_Pickup', 'SM_P_Minibus', 'SM_P_Tractor'], [0.5, 0.25, 0.15, 0.1])[0]
        if name in ('main_west', 'main_east', 'to_exit') and R.random() < 0.3:
            kind = 'SM_P_Minibus'
        put(kind, x, y, yaw + R.uniform(-14, 14) + (180 if R.random() < 0.5 else 0), dz=R.uniform(-0.25, 0.02), tilt=1.2)
        cars += 1
# a jam on the exit road near the ice wall
for k in range(7):
    t = 395 + k * 12
    put(R.choice(['SM_P_Car_Sedan', 'SM_P_Pickup', 'SM_P_Minibus']), 251 + R.uniform(-2, 2), t, 90 + R.uniform(-10, 10), dz=-0.15, tilt=1.0)
    cars += 1

# ---- per-house yard props: fences, woodpiles, barrels, crates
yard = 0
for b in L['buildings']:
    if b['type'].startswith('SM_B_Shed'):
        continue
    m = META[b['type']]
    a = math.radians(b['yaw'])
    fwd = (-math.sin(a), math.cos(a))
    side = (math.cos(a), math.sin(a))
    if R.random() < 0.5 and 'Cottage' in b['type'] + 'Cottage':
        # woodpile beside the house wall
        sx = R.choice((-1, 1))
        px = b['x'] + side[0] * sx * (m['W'] / 2 + 1.5) + fwd[0] * R.uniform(-1, 1)
        py = b['y'] + side[1] * sx * (m['W'] / 2 + 1.5) + fwd[1] * R.uniform(-1, 1)
        if not inside_building(px, py, 0.4):
            put('SM_P_Woodpile', px, py, b['yaw'] + 90 * sx)
            yard += 1
    if R.random() < 0.3:
        px = b['x'] - fwd[0] * (m['D'] / 2 + 1.8)
        py = b['y'] - fwd[1] * (m['D'] / 2 + 1.8)
        if not inside_building(px, py, 0.4):
            put(R.choice(['SM_P_Barrel', 'SM_P_Crate']), px, py, R.uniform(0, 360))
            yard += 1
    # front fence line with a gap at the door for ~45% of the lots
    if b['hero'] or R.random() > 0.45:
        continue
    kind = R.choice(['SM_P_Fence_Picket', 'SM_P_Fence_Wire', 'SM_P_Wall_Stone'])
    off = m['D'] / 2 + 3.2
    nseg = int(m['W'] // 3)
    for i in range(nseg):
        u = -m['W'] / 2 + 1.5 + i * 3.0
        if abs(u - (-m['W'] / 2 + m['door_u'])) < 2.3:
            continue
        px = b['x'] + side[0] * u + fwd[0] * off
        py = b['y'] + side[1] * u + fwd[1] * off
        if not inside_building(px, py, 0.2):
            put(kind, px, py, b['yaw'])
            yard += 1

# ---- landmarks
put('SM_P_WaterTower', -170, -62, 0)
for k in range(6):
    put(R.choice(['SM_P_Barrel', 'SM_P_Crate']), 280 + R.uniform(-4, 4), 183 + R.uniform(-1.5, 1.5), R.uniform(0, 360))
put('SM_P_Tractor', 284, 188, 20)

# ---- wires: sagging catenary segments between consecutive poles of one road (cube instances)
WIRE = []
HP = 9.0
for run in pole_runs:
    for p0, p1 in zip(run[:-1], run[1:]):
        if not p0 or not p1 or math.hypot(p1[0] - p0[0], p1[1] - p0[1]) > 60:
            continue
        for zi in (HP - 0.2, HP - 1.0):
            for lx in (-0.85, -0.3, 0.3, 0.85):
                pts = []
                for p in (p0, p1):
                    a = math.radians(p[3])
                    pts.append((p[0] + lx * math.cos(a), p[1] + lx * math.sin(a), p[2] + zi))
                SEG = 6
                prev = None
                for k in range(SEG + 1):
                    t = k / SEG
                    x = pts[0][0] + (pts[1][0] - pts[0][0]) * t
                    y = pts[0][1] + (pts[1][1] - pts[0][1]) * t
                    z = pts[0][2] + (pts[1][2] - pts[0][2]) * t - 0.7 * 4 * t * (1 - t)
                    if prev:
                        dx, dy, dz = x - prev[0], y - prev[1], z - prev[2]
                        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
                        WIRE.append(unreal.Transform(unreal.Vector((x + prev[0]) / 2 * M, (y + prev[1]) / 2 * M, (z + prev[2]) / 2 * M),
                                                     unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(dz, math.hypot(dx, dy))), yaw=math.degrees(math.atan2(dy, dx))),
                                                     unreal.Vector(ln * M / 100.0 * 1.02, 0.012, 0.012)))
                    prev = (x, y, z)
if WIRE:
    wa = eas.spawn_actor_from_class(inst_cls, unreal.Vector(0, 0, 0))
    wa.set_actor_label('Props_Wires')
    wa.set_folder_path('Town/Props')
    wa.set_mesh(unreal.load_asset('/Engine/BasicShapes/Cube'))
    wa.add_instances_from_transforms(WIRE)
    wa.set_collision_enabled_for_instances(False)
    wa.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent).set_material(0, unreal.load_asset('/Game/Buzuliyet/Environment/Materials/MI_S_Rubber'))
    print('wire segments', len(WIRE))

for mesh, tr in bins.items():
    a = eas.spawn_actor_from_class(inst_cls, unreal.Vector(0, 0, 0))
    a.set_actor_label('Props_' + mesh.replace('SM_P_', ''))
    a.set_folder_path('Town/Props')
    a.set_mesh(unreal.load_asset(P + mesh))
    a.add_instances_from_transforms(tr)
    print(mesh, len(tr))
les.save_current_level()
print('props placed; poles', n['pole'], 'lamps', n['lamp'], 'cars', cars, 'yard', yard)
