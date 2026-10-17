"""Town layout generator (plain Python, no Blender/Unreal needed). Writes layout.json.

World frame (metres): +X east, +Y south; the square is at the origin. A building's local front is its +Y side at yaw 0.
yaw (degrees) rotates local +X towards +Y. To make the front face direction f: yaw = atan2(-fx, fy).
"""
import math, random, json, os

HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
R = random.Random(2026)
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))

# ------------------------------------------------------------------------------------------------ streets
ROADS = {
    'main_west': dict(w=7.5, pts=[(-212, 6), (-196, 5), (-170, 0), (-140, -7), (-108, -9), (-76, -5), (-50, -2), (-30, 0)]),
    'main_east': dict(w=7.5, pts=[(30, 0), (58, 4), (92, 9), (128, 7), (165, -1), (205, -7), (232, -4), (252, 2)]),
    'north': dict(w=6.0, pts=[(0, -30), (-1, -40), (0, -50)]),
    'south': dict(w=6.5, pts=[(0, 30), (1, 55), (2, 80), (0, 98)]),
    'back_north_w': dict(w=4.2, pts=[(-205, -38), (-170, -42), (-130, -40), (-92, -36), (-62, -30), (-40, -18)]),
    'back_south_w': dict(w=4.2, pts=[(-200, 44), (-165, 40), (-130, 36), (-95, 34), (-64, 28), (-40, 16)]),
    'back_north_e': dict(w=4.2, pts=[(42, -22), (75, -34), (115, -36), (152, -34), (190, -36), (226, -30)]),
    'back_south_e': dict(w=4.2, pts=[(44, 22), (78, 34), (118, 36), (150, 32), (186, 38), (222, 32)]),
    'link_w1': dict(w=3.6, pts=[(-170, 0), (-168, -20), (-170, -42)]),
    'link_w2': dict(w=3.6, pts=[(-108, -9), (-106, 12), (-100, 28), (-95, 34)]),
    'link_e1': dict(w=3.6, pts=[(128, 7), (124, 22), (118, 36)]),
    'link_e2': dict(w=3.6, pts=[(92, 9), (96, -10), (100, -30), (115, -36)]),
    'to_workshop': dict(w=7.0, pts=[(240, 0), (238, 30), (244, 62), (258, 86), (278, 98), (294, 104), (294, 172)]),
    'to_exit': dict(w=7.0, pts=[(294, 172), (297, 200), (288, 250), (272, 310), (258, 370), (251, 430), (250, 485)]),
}
SQUARE_R = 26.0
CREEK = dict(w=6.0, pts=[(-176, -165), (-160, -120), (-146, -80), (-126, -40), (-121, 0), (-117, 40), (-108, 90),
                         (-92, 150), (-64, 210), (-22, 270), (30, 330), (88, 400), (150, 470)])
BRIDGES = [dict(road='main_west', at=(-121, -7.5), len=11.0, w=8.5)]


def seg_dist(p, a, b):
    ax, ay = a
    bx, by = b
    px, py = p
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / max(dx * dx + dy * dy, 1e-9)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def poly_dist(p, pts):
    return min(seg_dist(p, a, b) for a, b in zip(pts[:-1], pts[1:]))


def road_clearance(p):
    d = 1e9
    for r in ROADS.values():
        d = min(d, poly_dist(p, r['pts']) - r['w'] / 2)
    d = min(d, math.hypot(p[0], p[1]) - SQUARE_R)
    return d


def smooth_poly(pts, step=2.0):
    """Catmull-Rom resample so roads and the creek curve smoothly."""
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        n = max(2, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / step))
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(pts[-1])
    return out


# ------------------------------------------------------------------------------------------------ buildings
def rot(v, deg):
    a = math.radians(deg)
    return (v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a))


def yaw_facing(f):
    return math.degrees(math.atan2(-f[0], f[1]))


def footprint(name, cx, cy, yaw, margin=0.0):
    m = META[name]
    hw, hd = m['W'] / 2 + margin, m['D'] / 2 + margin
    pts = [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]
    return [(cx + rot(p, yaw)[0], cy + rot(p, yaw)[1]) for p in pts]


def obb_overlap(a, b):
    for poly in (a, b):
        for i in range(4):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % 4]
            nx, ny = y1 - y2, x2 - x1
            pa = [nx * px + ny * py for px, py in a]
            pb = [nx * px + ny * py for px, py in b]
            if max(pa) < min(pb) or max(pb) < min(pa):
                return False
    return True


PLACED = []


def door_local(name):
    m = META[name]
    return (-m['W'] / 2 + m['door_u'], m['D'] / 2)


def place_by_door(name, door, f, tint='Cream', roofc='Gray', tag=None):
    yaw = yaw_facing(f)
    dl = rot(door_local(name), yaw)
    cx, cy = door[0] - dl[0], door[1] - dl[1]
    b = dict(type=name, x=cx, y=cy, yaw=yaw, tint=tint, roof=roofc, hero=True, tag=tag or name)
    PLACED.append(b)
    return b


def free(name, cx, cy, yaw, margin=2.0):
    fp = footprint(name, cx, cy, yaw, margin)
    for p in fp:
        if road_clearance(p) < 1.2:
            return False
        if poly_dist(p, CREEK['pts']) < CREEK['w'] / 2 + 3.0:
            return False
    for b in PLACED:
        if math.hypot(cx - b['x'], cy - b['y']) > 40:
            continue
        if obb_overlap(fp, footprint(b['type'], b['x'], b['y'], b['yaw'], margin)):
            return False
    return True


TINTS = ['Cream', 'Cream', 'Ochre', 'Sage', 'Rose', 'Blue', 'White', 'Gray']
ROOFS = ['Gray', 'Green', 'Red', 'Blue']

# --- hero buildings
place_by_door('SM_B_Cottage_01', (-211, 6), (1, 0), 'Cream', 'Green', 'ArazHouse')
place_by_door('SM_B_Shop_01', (0, -49), (0, 1), 'White', 'Gray', 'Market')
place_by_door('SM_B_Hospital_01', (0, 99), (0, -1), 'White', 'Gray', 'Hospital')
place_by_door('SM_B_TeaHouse_01', (33, -12), (-1, 0), 'Ochre', 'Red', 'TeaHouse')
place_by_door('SM_B_Mosque_01', (40, -42), (-0.55, 0.83), 'White', 'Gray', 'Mosque')
place_by_door('SM_B_House2F_02', (253, 3), (-1, 0), 'Cream', 'Red', 'FamilyHouse')
place_by_door('SM_B_Workshop_01', (293, 172.5), (-1, 0), 'Gray', 'Gray', 'Workshop')

# --- lots along the streets
LOTS = ['SM_B_Cottage_02', 'SM_B_Cottage_03', 'SM_B_Cottage_04', 'SM_B_Cottage_05', 'SM_B_Cottage_01']
TWO = ['SM_B_House2F_01', 'SM_B_House2F_02', 'SM_B_House2F_03']


def choose(px, py):
    d = math.hypot(px, py)
    r = R.random()
    if d < 110:
        if r < 0.5:
            return R.choice(TWO)
        if r < 0.62:
            return R.choice(['SM_B_Apartment_01', 'SM_B_Apartment_02'])
        return R.choice(LOTS)
    if r < 0.2:
        return R.choice(TWO)
    return R.choice(LOTS)


def sample_poly(pts, step):
    out = []
    acc = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        while acc < L:
            t = acc / L
            out.append(((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), ((b[0] - a[0]) / L, (b[1] - a[1]) / L)))
            acc += step
        acc -= L
    return out


for rname, rd in ROADS.items():
    if rname in ('to_exit',):
        continue
    sm = smooth_poly(rd['pts'], 3.0)
    for side in (-1, 1):
        for (p, t) in sample_poly(sm, 1.0)[::1]:
            pass
        pos = 0.0
        samples = sample_poly(sm, 1.0)
        i = R.randint(4, 14)
        while i < len(samples):
            (p, t) = samples[i]
            n = (-t[1] * side, t[0] * side)       # unit normal towards this side
            if R.random() < 0.22:
                i += 7
                continue
            name = choose(*p)
            m = META[name]
            setback = rd['w'] / 2 + 2.6 + m['D'] / 2 + R.uniform(0.0, 7.0)
            cx, cy = p[0] + n[0] * setback, p[1] + n[1] * setback
            f = (-n[0], -n[1])                     # front faces the street
            yaw = yaw_facing(f) + R.uniform(-4, 4)
            if free(name, cx, cy, yaw, 1.8):
                PLACED.append(dict(type=name, x=cx, y=cy, yaw=yaw, tint=R.choice(TINTS), roof=R.choice(ROOFS), hero=False, tag=rname))
                i += int(m['W'] + R.uniform(3.0, 11.0))
            else:
                i += 3

# a few outbuildings behind houses
base = [b for b in PLACED if not b['hero'] and ('Cottage' in b['type'] or 'House2F' in b['type'])]
for b in list(base):
    if R.random() < 0.22:
        f = (math.sin(math.radians(b['yaw'])) * -1, math.cos(math.radians(b['yaw'])))
        f = (-math.sin(math.radians(b['yaw'])), math.cos(math.radians(b['yaw'])))
        back = (-f[0], -f[1])
        side = (f[1], -f[0])
        m = META[b['type']]
        name = R.choice(['SM_B_Shed_01', 'SM_B_Shed_02'])
        ms = META[name]
        d = m['D'] / 2 + ms['D'] / 2 + R.uniform(2.5, 5.0)
        cx = b['x'] + back[0] * d + side[0] * R.uniform(-3, 3)
        cy = b['y'] + back[1] * d + side[1] * R.uniform(-3, 3)
        yaw = b['yaw'] + R.choice((0, 180)) + R.uniform(-8, 8)
        if free(name, cx, cy, yaw, 1.0):
            PLACED.append(dict(type=name, x=cx, y=cy, yaw=yaw, tint='Gray', roof='Gray', hero=False, tag='shed'))

out = dict(roads={k: dict(w=v['w'], pts=smooth_poly(v['pts'], 2.0)) for k, v in ROADS.items()},
           creek=dict(w=CREEK['w'], pts=smooth_poly(CREEK['pts'], 2.0)),
           bridges=BRIDGES, square_r=SQUARE_R, buildings=PLACED)
json.dump(out, open(os.path.join(HERE, 'layout.json'), 'w'), indent=0)
from collections import Counter
print(len(PLACED), 'buildings;', dict(Counter(b['type'] for b in PLACED)))
