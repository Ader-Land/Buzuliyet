"""Builds the town's building meshes with building_lib and exports one FBX each (run inside Blender)."""
import bpy, bmesh, math, os, json, random, sys

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Buildings"
exec(open(os.path.join(HERE, "building_lib.py"), encoding="utf-8").read())
OUT = os.path.join(HERE, "FBX")
os.makedirs(OUT, exist_ok=True)
META = {}
ONLY = globals().get('ONLY', None)   # optionally set before running: list of names to (re)build


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me)


def want(name):
    return ONLY is None or name in ONLY


# --------------------------------------------------------------------------------------------- cottage
def cottage(name, W=9.0, D=6.0, seed=1, roof='Roof', ang=30.0, stove=True, chim=True, porch_w=2.0, ground_ops=None, plan='two_room'):
    rng = random.Random(seed)
    m = MB(name)
    r = (-W / 2, W / 2, -D / 2, D / 2)
    # door position on the front, windows distributed around it
    du = W * rng.choice((0.35, 0.5, 0.62))
    front = [O('door', du)]
    wx = [u for u in (W * 0.16, W * 0.28, W * 0.75, W * 0.86) if abs(u - du) > 1.8]
    for u in wx[:3]:
        front.append(O('window', u))
    back = [O('window', u) for u in (W * 0.22, W * 0.5, W * 0.78)][:rng.choice((2, 3))]
    if rng.random() < 0.5:
        pass  # a back door used to be added here; houses now have a single entrance
    left = [O('smallwindow', D * 0.5)] if rng.random() < 0.6 else []
    right = [O('window', D * 0.35), O('window', D * 0.7)] if rng.random() < 0.7 else [O('window', D * 0.5)]
    ops = dict(front=front, back=back, left=left, right=right)
    if ground_ops:
        ops.update(ground_ops)
    foundation(m, r)
    for side in ('front', 'back', 'left', 'right'):
        build_wall(m, side, r, 0.0, H1, ops[side], True, rng=rng)
    floor_slab(m, r, 0.0)
    zr = gable_roof(m, r, H1, ang=ang, mat=roof)
    # a stone chimney on the gable side and, sometimes, a stovepipe through the roof
    if chim:
        cx = r[1] - 1.0 if rng.random() < 0.5 else r[0] + 1.0
        chimney(m, cx, 0.0, H1 + 0.15, zr + 0.95)
    if stove:
        px, py = rng.uniform(-W * 0.2, W * 0.2), rng.choice((-1, 1)) * D * 0.18
        zroof = roof_height_at(py, r, H1, ang) + 0.18
        stovepipe(m, px, py, H1 + 0.15, zroof + 0.95)
    porch(m, r, 'front', du, width=porch_w)
    part_x = None
    if plan == 'two_room':
        px = rng.choice((-1, 1)) * W * 0.18
        door_x = -W / 2 + du
        if abs(px - door_x) < 2.4:
            px = -px
        if abs(px - door_x) < 2.4:
            px = door_x + (2.6 if door_x < 0 else -2.6)
        partition(m, 'x', px, r, 0.0, H1, [(-0.5, 0.45)])
        part_x = px
    m.finish(OUT)
    META[name] = dict(W=W, D=D, door_u=du, front='-Y', part_x=part_x)


exec(open(os.path.join(HERE, "archetypes_more.py"), encoding="utf-8").read())

BUILD = [
    ('SM_B_Cottage_01', lambda n: cottage(n, 9.0, 6.0, seed=3, roof='Roof')),
    ('SM_B_Cottage_02', lambda n: cottage(n, 8.0, 5.5, seed=5, roof='RoofTile')),
    ('SM_B_Cottage_03', lambda n: cottage(n, 10.0, 6.0, seed=8, roof='RoofTile', ang=35.0, stove=False)),
    ('SM_B_Cottage_04', lambda n: cottage(n, 7.5, 5.5, seed=11, roof='Roof', porch_w=1.6)),
    ('SM_B_Cottage_05', lambda n: cottage(n, 9.5, 6.5, seed=14, roof='RoofTile')),
    ('SM_B_House2F_01', lambda n: house2f(n, 8.0, 7.0, seed=1, roof='RoofTile', bay=True)),
    ('SM_B_House2F_02', lambda n: house2f(n, 9.0, 7.0, seed=2, roof='RoofTile', bay=False)),
    ('SM_B_House2F_03', lambda n: house2f(n, 7.5, 6.5, seed=3, roof='Roof', bay=True)),
    ('SM_B_Apartment_01', lambda n: apartment(n, 14.0, 10.0, 3, seed=1)),
    ('SM_B_Apartment_02', lambda n: apartment(n, 16.0, 10.0, 4, seed=2)),
    ('SM_B_Shop_01', lambda n: shop(n, 12.0, 9.0, seed=1)),
    ('SM_B_Hospital_01', lambda n: hospital(n, 20.0, 12.0, seed=1)),
    ('SM_B_Workshop_01', lambda n: workshop(n, 18.0, 12.0, seed=1)),
    ('SM_B_TeaHouse_01', lambda n: teahouse(n, 7.5, 6.0, seed=1)),
    ('SM_B_Shed_01', lambda n: shed(n, 6.0, 4.5, seed=1)),
    ('SM_B_Shed_02', lambda n: shed(n, 5.0, 4.0, seed=2)),
    ('SM_B_Mosque_01', lambda n: mosque(n, seed=1)),
]

clear()
for nm, fn in BUILD:
    if want(nm):
        fn(nm)
meta_path = os.path.join(HERE, 'meta.json')
old = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
old.update(META)
json.dump(old, open(meta_path, 'w'), indent=1)
print('built', list(META))
