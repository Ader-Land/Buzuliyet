"""Scatters spruce forests, bare plane trees and rocks over the town terrain (runs in the editor; needs L_Town open)."""
import unreal, json, math, os, array, random

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))
HM = json.load(open(os.path.join(HERE, 'Terrain', 'height_meta.json')))
HEIGHT = array.array('f')
with open(os.path.join(HERE, 'Terrain', 'height.bin'), 'rb') as f:
    HEIGHT.frombytes(f.read())
R = random.Random(77)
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


def slope_deg(x, y):
    dx = (tz(x + 3, y) - tz(x - 3, y)) / 6.0
    dy = (tz(x, y + 3) - tz(x, y - 3)) / 6.0
    return math.degrees(math.atan(math.hypot(dx, dy)))


# ---- lattice noise for forest patches
_lat = [[R.random() for _ in range(64)] for _ in range(64)]


def vn(x, y, s):
    u, v = x / s, y / s
    iu, iv = int(math.floor(u)), int(math.floor(v))
    fu, fv = u - iu, v - iv
    fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
    a = _lat[iv % 64][iu % 64]
    b = _lat[iv % 64][(iu + 1) % 64]
    c = _lat[(iv + 1) % 64][iu % 64]
    d = _lat[(iv + 1) % 64][(iu + 1) % 64]
    return (a * (1 - fu) + b * fu) * (1 - fv) + (c * (1 - fu) + d * fu) * fv


# ---- clearance: roads, buildings, creek, square, via a spatial hash
CELL = 12.0
bucket = {}


def add_pt(x, y, r):
    bucket.setdefault((int(x // CELL), int(y // CELL)), []).append((x, y, r))


for rd in L['roads'].values():
    pts = rd['pts']
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 3))
        for k in range(n + 1):
            add_pt(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, rd['w'] / 2 + 3.0)
for a, b in zip(L['creek']['pts'][:-1], L['creek']['pts'][1:]):
    n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 3))
    for k in range(n + 1):
        add_pt(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, L['creek']['w'] / 2 + 2.5)
for bd in L['buildings']:
    m = META[bd['type']]
    r = math.hypot(m['W'], m['D']) / 2 + 2.0
    add_pt(bd['x'], bd['y'], r)
    # long buildings: add the ends too
    a = math.radians(bd['yaw'])
    for s in (-0.3, 0.3):
        add_pt(bd['x'] + math.cos(a) * m['W'] * s, bd['y'] + math.sin(a) * m['W'] * s, m['D'] / 2 + 2.5)


def clearance(x, y):
    """Distance to the nearest 'keep clear' disc edge (negative inside)."""
    best = 1e9
    cx, cy = int(x // CELL), int(y // CELL)
    for i in range(cx - 3, cx + 4):
        for j in range(cy - 3, cy + 4):
            for (px, py, r) in bucket.get((i, j), ()):
                d = math.hypot(x - px, y - py) - r
                if d < best:
                    best = d
    d = math.hypot(x, y) - (L['square_r'] + 2)
    return min(best, d)


def town_dist(x, y):
    """Coarse distance to the built-up area, from the clearance search extended by a wider grid scan."""
    best = 1e9
    cx, cy = int(x // CELL), int(y // CELL)
    for i in range(cx - 14, cx + 15):
        for j in range(cy - 14, cy + 15):
            for (px, py, r) in bucket.get((i, j), ()):
                d = math.hypot(x - px, y - py)
                if d < best:
                    best = d
    return best


les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
inst_cls = unreal.load_class(None, '/Script/Buzuliyet.BuzInstanceActor')
NAT = '/Game/Buzuliyet/Environment/Nature/'
for a in eas.get_all_level_actors():
    if a.get_folder_path() == 'Town/Nature':
        eas.destroy_actor(a)

bins = {}


def put(mesh, x, y, z, yaw=None, scale=1.0, tilt=2.5):
    t = unreal.Transform(unreal.Vector(x * M, y * M, z * M),
                         unreal.Rotator(roll=R.uniform(-tilt, tilt), pitch=R.uniform(-tilt, tilt), yaw=R.uniform(0, 360) if yaw is None else yaw),
                         unreal.Vector(scale, scale, scale * R.uniform(0.92, 1.1)))
    bins.setdefault(mesh, []).append(t)


# ---- spruce forest on foothills and valley edges
x0, x1, y0, y1 = HM['x0'] + 6, HM['x0'] + HM['cell'] * (HM['nx'] - 3), HM['y0'] + 6, HM['y0'] + HM['cell'] * (HM['ny'] - 3)
STEP = 7.0
VAR = ['SM_N_Spruce_A', 'SM_N_Spruce_B', 'SM_N_Spruce_C', 'SM_N_Spruce_D', 'SM_N_Spruce_E']
WTS = [0.28, 0.2, 0.17, 0.12, 0.23]
n_tree = 0
y = y0
while y < y1:
    x = x0
    while x < x1:
        px, py = x + R.uniform(-3.2, 3.2), y + R.uniform(-3.2, 3.2)
        x += STEP
        z = tz(px, py)
        sl = slope_deg(px, py)
        if sl > 40:
            continue
        if clearance(px, py) < 1.0:
            continue
        td = town_dist(px, py)
        patch = vn(px, py, 140.0) * 0.6 + vn(px, py, 45.0) * 0.4
        treeline = 1.0 - min(1.0, max(0.0, (z - 55.0) / 90.0))
        if td < 40:
            dens = 0.035 * patch
        elif td < 95:
            dens = 0.25 * patch * ((td - 40) / 55.0) + 0.02
        else:
            dens = (0.85 if patch > 0.38 else 0.12) * treeline
        dens *= 1.0 - max(0.0, (sl - 28) / 14.0)
        if R.random() > dens:
            continue
        v = R.choices(VAR, WTS)[0]
        sc = R.uniform(0.75, 1.3)
        if td < 95:
            sc *= 0.8
        put(v, px, py, z - 0.15, scale=sc)
        n_tree += 1
    y += STEP
print('spruce', n_tree)

# ---- bare plane trees: square ring, along the main streets and in yards
n_plane = 0
for k in range(14):
    a = 2 * math.pi * k / 14 + 0.1
    put(R.choice(['SM_N_Plane_A', 'SM_N_Plane_B']), math.cos(a) * 22.5, math.sin(a) * 22.5, tz(math.cos(a) * 22.5, math.sin(a) * 22.5) - 0.1, scale=R.uniform(0.9, 1.15))
    n_plane += 1
for name in ('main_west', 'main_east', 'north', 'south'):
    pts = L['roads'][name]['pts']
    acc = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        Lg = math.hypot(b[0] - a[0], b[1] - a[1])
        tdx, tdy = (b[0] - a[0]) / Lg, (b[1] - a[1]) / Lg
        s = R.uniform(0, 8)
        while s < Lg:
            for side in (-1, 1):
                if R.random() < 0.38:
                    off = L['roads'][name]['w'] / 2 + 2.2
                    px = a[0] + tdx * s - tdy * side * off
                    py = a[1] + tdy * s + tdx * side * off
                    if math.hypot(px, py) > 28:
                        # keep a gap from building walls
                        blocked = False
                        for bd in L['buildings']:
                            m = META[bd['type']]
                            if math.hypot(px - bd['x'], py - bd['y']) < math.hypot(m['W'], m['D']) / 2 + 2.5:
                                blocked = True
                                break
                        if not blocked:
                            put(R.choice(['SM_N_Plane_A', 'SM_N_Plane_B', 'SM_N_Plane_C']), px, py, tz(px, py) - 0.1, scale=R.uniform(0.8, 1.1))
                            n_plane += 1
            s += R.uniform(9, 20)
print('plane', n_plane)

# ---- rocks: boulders in the valley, bigger chunks on steep ground
n_rock = 0
y = y0
while y < y1:
    x = x0
    while x < x1:
        px, py = x + R.uniform(-5, 5), y + R.uniform(-5, 5)
        x += 14.0
        sl = slope_deg(px, py)
        z = tz(px, py)
        if clearance(px, py) < 3.0:
            continue
        td = town_dist(px, py)
        if sl > 34 and R.random() < 0.14:
            put(R.choice(['SM_N_Cliff_A', 'SM_N_Cliff_B', 'SM_N_Boulder_C']), px, py, z - 0.8, scale=R.uniform(0.7, 1.4), tilt=8)
            n_rock += 1
        elif 12 < sl <= 34 and R.random() < 0.10:
            put(R.choice(['SM_N_Boulder_A', 'SM_N_Boulder_B', 'SM_N_Boulder_C', 'SM_N_Boulder_D']), px, py, z - 0.15, scale=R.uniform(0.6, 1.8), tilt=6)
            n_rock += 1
        elif sl <= 12 and td > 30 and R.random() < 0.035:
            put(R.choice(['SM_N_Boulder_A', 'SM_N_Boulder_D', 'SM_N_Boulder_B']), px, py, z - 0.1, scale=R.uniform(0.5, 1.4), tilt=5)
            n_rock += 1
    y += 14.0
print('rocks', n_rock)

for mesh, tr in bins.items():
    a = eas.spawn_actor_from_class(inst_cls, unreal.Vector(0, 0, 0))
    a.set_actor_label('Inst_' + mesh.replace('SM_N_', ''))
    a.set_folder_path('Town/Nature')
    a.set_mesh(unreal.load_asset(NAT + mesh))
    a.add_instances_from_transforms(tr)
    print(mesh, len(tr))
les.save_current_level()
print('nature placed')
