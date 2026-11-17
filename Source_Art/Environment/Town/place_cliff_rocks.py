"""Clads the steep rock walls around the basin with overlapping rock pieces so they read as natural cliffs (editor; needs L_Town open).
Pieces sit on every terrain cell steeper than STEEP_DEG, tilted towards the wall normal and sunk into it, with no collision
(the terrain mesh stays the only collision, so the sealed gaps are unaffected). Idempotent: clears folder Town/CliffRocks.
Run after the terrain is (re)imported; reads Terrain/height.bin."""
import unreal, json, math, os, array, random

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
HM = json.load(open(os.path.join(HERE, 'Terrain', 'height_meta.json')))
H = array.array('f')
with open(os.path.join(HERE, 'Terrain', 'height.bin'), 'rb') as f:
    H.frombytes(f.read())
N, CELL, X0, Y0, NY = HM['nx'], HM['cell'], HM['x0'], HM['y0'], HM['ny']
M = 100.0
NAT = '/Game/Buzuliyet/Environment/Nature/'
R = random.Random(2026)
STEEP_DEG = 36.0
# limit to the playable surroundings: the walls are only seen from inside, never far outside the basin
X_RANGE, Y_RANGE = (-330.0, 430.0), (-210.0, 770.0)


L = json.load(open(os.path.join(HERE, 'layout_final.json')))
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))
RECTS = []
for b in L['buildings']:
    m_ = META[b['type']]
    RECTS.append((b['x'], b['y'], math.radians(b['yaw']), m_['W'] / 2, m_['D'] / 2))


def building_gap(px, py):
    """Smallest distance from a point to any building footprint (negative inside)."""
    best = 1e9
    for (cx, cy, a, hw, hd) in RECTS:
        dx, dy = px - cx, py - cy
        if abs(dx) > 40 or abs(dy) > 40:
            continue
        rx, ry = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        ox, oy = max(abs(rx) - hw, 0.0), max(abs(ry) - hd, 0.0)
        best = min(best, math.hypot(ox, oy) if (ox or oy) else -1.0)
    return best


def h(ix, iy):
    return H[iy * N + ix]


def tz(x, y):
    fx, fy = (x - X0) / CELL, (y - Y0) / CELL
    ix, iy = max(0, min(int(math.floor(fx)), N - 2)), max(0, min(int(math.floor(fy)), NY - 2))
    tx, ty = fx - ix, fy - iy
    return (h(ix, iy) * (1 - tx) + h(ix + 1, iy) * tx) * (1 - ty) + (h(ix, iy + 1) * (1 - tx) + h(ix + 1, iy + 1) * tx) * ty


# (mesh, weight, scale range): footprints of roughly 6-14 m after scaling
KINDS = [('SM_N_Boulder_C', 0.26, (1.3, 2.5)), ('SM_N_Boulder_B', 0.24, (1.6, 3.1)), ('SM_N_Boulder_A', 0.2, (2.0, 3.6)),
         ('SM_N_Cliff_A', 0.2, (0.4, 0.8)), ('SM_N_Cliff_B', 0.1, (0.3, 0.55))]
EXT = {}
for name, _w, _s in KINDS:
    e = unreal.load_asset(NAT + name).get_bounds().box_extent
    EXT[name] = (e.x * 2 / M, e.z * 2 / M)

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
for a in list(eas.get_all_level_actors()):
    if str(a.get_folder_path()) == 'Town/CliffRocks':
        eas.destroy_actor(a)
inst_cls = unreal.load_class(None, '/Script/Buzuliyet.BuzInstanceActor')

bins = {}
n_total = 0
for iy in range(1, NY - 2):
    wy = Y0 + iy * CELL
    if not (Y_RANGE[0] <= wy <= Y_RANGE[1]):
        continue
    for ix in range(1, N - 2):
        wx = X0 + ix * CELL
        if not (X_RANGE[0] <= wx <= X_RANGE[1]):
            continue
        gx = (h(ix + 1, iy) - h(ix - 1, iy)) / (2 * CELL)
        gy = (h(ix, iy + 1) - h(ix, iy - 1)) / (2 * CELL)
        sl = math.degrees(math.atan(math.hypot(gx, gy)))
        if sl < STEEP_DEG:
            continue
        area = CELL * CELL * math.sqrt(1 + gx * gx + gy * gy)
        k = area / 20.0
        n = int(k) + (1 if R.random() < k - int(k) else 0)
        for _ in range(n):
            px, py = wx + R.uniform(-CELL / 2, CELL / 2), wy + R.uniform(-CELL / 2, CELL / 2)
            ax = (tz(px + 1.5, py) - tz(px - 1.5, py)) / 3.0
            ay = (tz(px, py + 1.5) - tz(px, py - 1.5)) / 3.0
            nrm = unreal.Vector(-ax, -ay, 1.0)
            nrm = nrm / math.sqrt(ax * ax + ay * ay + 1.0)
            # lean the piece towards vertical a little so stacked pieces look like strata, not tiles
            nrm = unreal.Vector(nrm.x * 0.8, nrm.y * 0.8, nrm.z * 0.8 + 0.2)
            nl = math.sqrt(nrm.x ** 2 + nrm.y ** 2 + nrm.z ** 2)
            nrm = unreal.Vector(nrm.x / nl, nrm.y / nl, nrm.z / nl)
            ang = R.uniform(0, 6.2832)
            rot = unreal.MathLibrary.make_rot_from_zx(nrm, unreal.Vector(math.cos(ang), math.sin(ang), 0.0))
            name = R.choices([k_[0] for k_ in KINDS], [k_[1] for k_ in KINDS])[0]
            lo, hi = next(k_[2] for k_ in KINDS if k_[0] == name)
            sc = R.uniform(lo, hi)
            sx = sc * R.uniform(0.85, 1.25)
            sz = sc * R.uniform(0.7, 1.1)
            # keep every piece (its whole footprint) clear of buildings: they must never end up inside rock
            if building_gap(px, py) < EXT[name][0] * sx * 0.5 * 1.1 + 2.0:
                continue
            sink = EXT[name][1] * sz * 0.32
            pos = unreal.Vector((px + nrm.x * -0.0) * M, (py) * M, (tz(px, py) - sink * nrm.z) * M)
            bins.setdefault(name, []).append(unreal.Transform(pos, rot, unreal.Vector(sx, sx * R.uniform(0.85, 1.2), sz)))
            n_total += 1

for name, tr in bins.items():
    for part in range(0, len(tr), 4000):
        a = eas.spawn_actor_from_class(inst_cls, unreal.Vector(0, 0, 0))
        a.set_actor_label('CliffRocks_%s_%d' % (name.replace('SM_N_', ''), part // 4000))
        a.set_folder_path('Town/CliffRocks')
        a.set_mesh(unreal.load_asset(NAT + name))
        a.add_instances_from_transforms(tr[part:part + 4000])
        a.set_collision_enabled_for_instances(False)
        a.set_cull_distance(80000.0)
    print(name, len(tr))
les.save_current_level()
print('cliff rocks placed', n_total)
