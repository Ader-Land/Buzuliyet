"""Town terrain (runs inside Blender): valley + mountains, graded building pads, roads, a carved creek.
Reads layout.json; writes SM_Terrain_Town.fbx, SM_Creek_Ice.fbx, height.bin/height_meta.json and layout_final.json (pad heights).
UE frame in metres: +X east, +Y south. Blender +Y is Unreal -Y, so vertices are written with y = -y_ue.
"""
import bpy, bmesh, numpy as np, json, math, os, time

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
OUT = os.path.join(HERE, "Terrain")
os.makedirs(OUT, exist_ok=True)
L = json.load(open(os.path.join(HERE, 'layout.json')))
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))
t0 = time.time()

X0, X1, Y0, Y1, CELL = -520.0, 640.0, -380.0, 940.0, 3.0
nx = int(round((X1 - X0) / CELL)) + 1
ny = int(round((Y1 - Y0) / CELL)) + 1
xs = (X0 + np.arange(nx) * CELL).astype(np.float32)
ys = (Y0 + np.arange(ny) * CELL).astype(np.float32)
GX, GY = np.meshgrid(xs, ys)           # shape (ny, nx)


def smooth01(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ noise (lattice value noise, wrapped)
_rng = np.random.default_rng(5)
LAT = [_rng.random((256, 256)).astype(np.float32) for _ in range(4)]


def vnoise(x, y, scale, k=0):
    u = x / scale
    v = y / scale
    iu = np.floor(u).astype(np.int64)
    iv = np.floor(v).astype(np.int64)
    fu = (u - iu).astype(np.float32)
    fv = (v - iv).astype(np.float32)
    fu = fu * fu * (3 - 2 * fu)
    fv = fv * fv * (3 - 2 * fv)
    a = LAT[k][iv % 256, iu % 256]
    b = LAT[k][iv % 256, (iu + 1) % 256]
    c = LAT[k][(iv + 1) % 256, iu % 256]
    d = LAT[k][(iv + 1) % 256, (iu + 1) % 256]
    return (a * (1 - fu) + b * fu) * (1 - fv) + (c * (1 - fu) + d * fu) * fv


def fbm(x, y, scale, octs=5, k=0, gain=0.5):
    s, amp, tot, n = scale, 1.0, 0.0, 0.0
    for o in range(octs):
        n += vnoise(x + 31.7 * o, y - 17.3 * o, s, (k + o) % 4) * amp
        tot += amp
        amp *= gain
        s *= 0.5
    return n / tot


def bilerp(arr, x, y):
    fx = (x - X0) / CELL
    fy = (y - Y0) / CELL
    ix = int(np.clip(np.floor(fx), 0, nx - 2))
    iy = int(np.clip(np.floor(fy), 0, ny - 2))
    tx, ty = fx - ix, fy - iy
    return (arr[iy, ix] * (1 - tx) + arr[iy, ix + 1] * tx) * (1 - ty) + (arr[iy + 1, ix] * (1 - tx) + arr[iy + 1, ix + 1] * tx) * ty


# ------------------------------------------------------------------ analytic shape (same function for the core grid and the far mountains)
# The playable basin is closed by steep rock walls (RIM) so the two ice barriers cannot be walked around.
# Two thin outside strips cut it into three parts joined by 16 m gaps: the town, the workshop pocket (gap at the
# workshop road, x 286..302 at y 163..173) and the exit corridor (gap at x 242..258 at y 491..503). The barriers fill the gaps.
BASIN = [(-300, -110), (-100, -175), (150, -165), (330, -110), (400, -20), (400, 163), (302, 163), (302, 172), (400, 172),
         (345, 230), (335, 360), (332, 491), (258, 491), (258, 503), (322, 503), (320, 740), (185, 740), (185, 503),
         (242, 503), (242, 491), (190, 491), (205, 330), (228, 173), (286, 173), (286, 163), (-150, 163), (-230, 90), (-300, 40)]
RIM_H, RIM_W = 45.0, 7.0


def base_height(GXa, GYa):
    dist = np.full(GXa.shape, 1e9, np.float32)
    inside = np.zeros(GXa.shape, bool)
    for a_, b_ in zip(BASIN, BASIN[1:] + BASIN[:1]):
        ax, ay = a_
        bx, by = b_
        dx_, dy_ = bx - ax, by - ay
        t = np.clip(((GXa - ax) * dx_ + (GYa - ay) * dy_) / (dx_ * dx_ + dy_ * dy_), 0, 1)
        dist = np.minimum(dist, np.hypot(GXa - (ax + t * dx_), GYa - (ay + t * dy_)))
        cross = ((ay > GYa) != (by > GYa)) & (GXa < (bx - ax) * (GYa - ay) / (by - ay + 1e-9) + ax)
        inside ^= cross
    wob = (fbm(GXa, GYa, 220.0, 3, 1) - 0.5) * 140.0 + (fbm(GXa, GYa, 70.0, 2, 2) - 0.5) * 30.0
    d = np.where(inside, 0.0, np.clip(dist + wob, 0, None)).astype(np.float32)
    # domain-warped coordinates give ridges that bend like real ranges
    wx = GXa + (fbm(GXa, GYa, 700.0, 3, 0) - 0.5) * 900.0
    wy = GYa + (fbm(GXa, GYa, 700.0, 3, 3) - 0.5) * 900.0
    ridge = 1.0 - np.abs(vnoise(wx, wy, 420.0, 1) * 2 - 1)
    ridge2 = 1.0 - np.abs(vnoise(wx, wy, 170.0, 2) * 2 - 1)
    mass = fbm(wx, wy, 1500.0, 4, 2)
    peaks = 160.0 + 780.0 * mass ** 1.15 + 260.0 * ridge ** 2.2 + 70.0 * ridge2 ** 2.0 + 35.0 * fbm(wx, wy, 60.0, 3, 0)
    foot = smooth01((d - 25.0) / 140.0) * (1.0 - 0.55 * smooth01((d - 450.0) / 600.0)) * (18.0 + 70.0 * fbm(GXa, GYa, 260.0, 4, 1))
    mount = smooth01((d - 260.0) / 1500.0) ** 1.35 * peaks
    valley = -0.03 * GYa + 3.0 * fbm(GXa, GYa, 160.0, 3, 3) - 1.5
    rimw = RIM_W * (0.8 + 0.5 * fbm(GXa, GYa, 35.0, 2, 2))
    rim = RIM_H * (0.85 + 0.3 * fbm(GXa, GYa, 40.0, 3, 1)) * smooth01(np.where(inside, 0.0, dist) / rimw)
    # rock wall right at the basin edge (nearly vertical, rough top); kept separate so pads and roads ignore it
    return (valley + foot + mount).astype(np.float32), rim.astype(np.float32)


base, RIM = base_height(GX, GY)
base_orig = base.copy()

H = base.copy()
road_mask = np.zeros_like(H)
creek_mask = np.zeros_like(H)
pad_mask = np.zeros_like(H)


def window(cx, cy, r):
    ix0 = max(int((cx - r - X0) / CELL), 0)
    ix1 = min(int((cx + r - X0) / CELL) + 2, nx)
    iy0 = max(int((cy - r - Y0) / CELL), 0)
    iy1 = min(int((cy + r - Y0) / CELL) + 2, ny)
    return ix0, ix1, iy0, iy1


# ------------------------------------------------------------------ building pads
for b in L['buildings']:
    m = META[b['type']]
    hw, hd = m['W'] / 2 + 1.0, m['D'] / 2 + 1.0
    a = math.radians(b['yaw'])
    c, s = math.cos(a), math.sin(a)
    # pad height: mean of the base terrain over the footprint corners and centre
    zs = []
    for (lx, ly) in ((0, 0), (-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)):
        zs.append(bilerp(base_orig, b['x'] + lx * c - ly * s, b['y'] + lx * s + ly * c))
    pad = float(np.mean(zs))
    b['z'] = pad + 0.12
    R = max(hw, hd) * 1.5 + 8
    ix0, ix1, iy0, iy1 = window(b['x'], b['y'], R)
    gx, gy = GX[iy0:iy1, ix0:ix1], GY[iy0:iy1, ix0:ix1]
    rx = (gx - b['x']) * c + (gy - b['y']) * s
    ry = -(gx - b['x']) * s + (gy - b['y']) * c
    # front side (local +Y) gets a deeper apron for the porch and steps
    dx = np.clip(np.abs(rx) - hw, 0, None)
    dy = np.clip(np.abs(ry) - (hd + np.where(ry > 0, 1.6, 0.0)), 0, None)
    sd = np.hypot(dx, dy)
    w = 1 - smooth01(sd / 7.0)
    H[iy0:iy1, ix0:ix1] = H[iy0:iy1, ix0:ix1] * (1 - w) + pad * w
    pad_mask[iy0:iy1, ix0:ix1] = np.maximum(pad_mask[iy0:iy1, ix0:ix1], 1 - smooth01(sd / 3.0))
print('pads', round(time.time() - t0, 1))


# ------------------------------------------------------------------ roads (smoothed profile along the centre line)
def resample(pl, step):
    out = []
    for a, b2 in zip(pl[:-1], pl[1:]):
        Lg = math.hypot(b2[0] - a[0], b2[1] - a[1])
        n = max(1, int(Lg / step))
        for k in range(n):
            t = k / n
            out.append((a[0] + (b2[0] - a[0]) * t, a[1] + (b2[1] - a[1]) * t))
    out.append(pl[-1])
    return out


def smooth_profile(z, win=11):
    k = np.ones(win) / win
    zp = np.pad(z, win // 2, mode='edge')
    return np.convolve(zp, k, mode='valid')


num = np.zeros_like(H)
den = np.zeros_like(H)
wmax = np.zeros_like(H)
core = np.zeros_like(H)
for name, r in L['roads'].items():
    pl = resample(r['pts'], 1.5)
    zc = np.array([bilerp(base_orig, x, y) for x, y in pl], np.float32)
    zc = smooth_profile(smooth_profile(zc, 15), 9)
    hw = r['w'] / 2
    for (x, y), z in zip(pl, zc):
        ix0, ix1, iy0, iy1 = window(x, y, hw + 7)
        gx, gy = GX[iy0:iy1, ix0:ix1], GY[iy0:iy1, ix0:ix1]
        d = np.hypot(gx - x, gy - y)
        w = 1 - smooth01((d - hw) / 6.0)
        num[iy0:iy1, ix0:ix1] += w * z
        den[iy0:iy1, ix0:ix1] += w
        wmax[iy0:iy1, ix0:ix1] = np.maximum(wmax[iy0:iy1, ix0:ix1], w)
        core[iy0:iy1, ix0:ix1] = np.maximum(core[iy0:iy1, ix0:ix1], 1 - smooth01((d - hw) / 1.5))
target = np.where(den > 1e-6, num / np.maximum(den, 1e-6), H)
H = H * (1 - wmax) + target * wmax
road_mask = core
# the square: a flat disc at the mean height
sqr = L['square_r']
sd = np.hypot(GX, GY)
sq_z = float(np.mean([bilerp(base_orig, sqr * math.cos(t), sqr * math.sin(t)) for t in np.linspace(0, 6.28, 16)] + [bilerp(base_orig, 0, 0)]))
w = 1 - smooth01((sd - sqr) / 8.0)
H = H * (1 - w) + sq_z * w
road_mask = np.maximum(road_mask, 1 - smooth01((sd - sqr) / 1.5))
print('roads', round(time.time() - t0, 1))

# ------------------------------------------------------------------ creek channel
L['creek']['pts'] = [p for p in L['creek']['pts'] if p[1] < 152.0 and p[1] > -146.0]   # starts and ends inside the walls
cp = resample(L['creek']['pts'], 1.5)
cz = np.array([bilerp(H, x, y) for x, y in cp], np.float32)
cz = smooth_profile(smooth_profile(cz, 25), 15)
cz = np.minimum.accumulate(cz)               # water only runs downhill
bed = cz - 1.5
half = L['creek']['w'] / 2
for (x, y), z in zip(cp, bed):
    ix0, ix1, iy0, iy1 = window(x, y, half + 9)
    gx, gy = GX[iy0:iy1, ix0:ix1], GY[iy0:iy1, ix0:ix1]
    d = np.hypot(gx - x, gy - y)
    carve = z + np.clip(d - half, 0, None) * 0.55
    sub = H[iy0:iy1, ix0:ix1]
    H[iy0:iy1, ix0:ix1] = np.minimum(sub, carve)
    creek_mask[iy0:iy1, ix0:ix1] = np.maximum(creek_mask[iy0:iy1, ix0:ix1], 1 - smooth01((d - half) / 3.0))
print('creek', round(time.time() - t0, 1))

# ------------------------------------------------------------------ rock walls around the basin (after pads, roads and creek)
H = H + RIM
RAISE = {'Hospital': 0.38, 'Workshop': 0.15}      # floors lifted above the terrain pad (terrain poked through the floor)
for b in L['buildings']:
    if b['tag'] in RAISE:
        b['z'] += RAISE[b['tag']]
        b['z_raised'] = RAISE[b['tag']]

# ------------------------------------------------------------------ export height field for placement scripts
H = H.astype(np.float32)
H.tofile(os.path.join(OUT, 'height.bin'))
json.dump(dict(x0=X0, y0=Y0, cell=CELL, nx=nx, ny=ny, square_z=sq_z), open(os.path.join(OUT, 'height_meta.json'), 'w'))
json.dump(dict(creek_bed=[(float(p[0]), float(p[1]), float(z)) for p, z in zip(cp[::3], bed[::3])]), open(os.path.join(OUT, 'creek_profile.json'), 'w'))
L['square_z'] = sq_z
json.dump(L, open(os.path.join(HERE, 'layout_final.json'), 'w'))

# ------------------------------------------------------------------ terrain mesh
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for me_ in list(bpy.data.meshes):
    bpy.data.meshes.remove(me_)
verts = np.empty((ny * nx, 3), np.float32)
verts[:, 0] = GX.ravel()
verts[:, 1] = -GY.ravel()
verts[:, 2] = H.ravel()
ii = np.arange(ny * nx).reshape(ny, nx)
quad = np.stack([ii[:-1, :-1], ii[:-1, 1:], ii[1:, 1:], ii[1:, :-1]], axis=-1).reshape(-1, 4)
# keep normals pointing up after the Y mirror: reverse the winding
quad = quad[:, ::-1].copy()
F = quad.shape[0]
me = bpy.data.meshes.new('SM_Terrain_Town')
me.vertices.add(ny * nx)
me.vertices.foreach_set('co', verts.ravel())
me.loops.add(F * 4)
me.loops.foreach_set('vertex_index', quad.ravel().astype(np.int32))
me.polygons.add(F)
me.polygons.foreach_set('loop_start', np.arange(0, F * 4, 4, dtype=np.int32))
me.polygons.foreach_set('loop_total', np.full(F, 4, np.int32))
me.polygons.foreach_set('use_smooth', np.ones(F, np.bool_))
me.update()
me.validate()
col = me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT')
rgba = np.stack([np.clip(road_mask, 0, 1), np.clip(creek_mask, 0, 1), np.clip(pad_mask, 0, 1), np.ones_like(H)], axis=-1).reshape(-1, 4).astype(np.float32)
col.data.foreach_set('color', rgba.ravel())
mat = bpy.data.materials.get('Terrain') or bpy.data.materials.new('Terrain')
me.materials.append(mat)
ob = bpy.data.objects.new('SM_Terrain_Town', me)
bpy.context.scene.collection.objects.link(ob)
# check the normal direction on one cell
n = me.polygons[F // 2].normal
print('normal z of a sample face', round(n.z, 3))
print('mesh built', round(time.time() - t0, 1), 'verts', ny * nx, 'faces', F)

# ------------------------------------------------------------------ ice ribbon on the creek
bm = bmesh.new()
rows = []
hwr = half * 0.92
for i, ((x, y), z) in enumerate(zip(cp, bed)):
    if i == 0:
        t = (cp[1][0] - x, cp[1][1] - y)
    else:
        t = (x - cp[i - 1][0], y - cp[i - 1][1])
    Lg = math.hypot(*t) or 1
    nxn, nyn = -t[1] / Lg, t[0] / Lg
    zl = z + 0.55 + 0.04 * math.sin(i * 0.7)
    rows.append([bm.verts.new((x + nxn * hwr * s_, -(y + nyn * hwr * s_), zl)) for s_ in (-1, -0.5, 0, 0.5, 1)])
for a, b2 in zip(rows[:-1], rows[1:]):
    for k in range(4):
        try:
            bm.faces.new((a[k], a[k + 1], b2[k + 1], b2[k]))
        except ValueError:
            pass
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me2 = bpy.data.meshes.new('SM_Creek_Ice')
bm.to_mesh(me2)
bm.free()
ice = bpy.data.objects.new('SM_Creek_Ice', me2)
bpy.context.scene.collection.objects.link(ice)
me2.materials.append(bpy.data.materials.get('Ice') or bpy.data.materials.new('Ice'))
for ob_ in (ob, ice):
    bpy.ops.object.select_all(action='DESELECT')
    ob_.select_set(True)
    bpy.context.view_layer.objects.active = ob_
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, ob_.name + '.fbx'), use_selection=True, apply_scale_options="FBX_SCALE_ALL",
                             object_types={'MESH'}, mesh_smooth_type='FACE', add_leaf_bones=False)
print('terrain exported', round(time.time() - t0, 1))


# ------------------------------------------------------------------ far mountains: coarse mesh that continues the same shape for kilometres
FX0, FX1, FY0, FY1, FC = -4200.0, 4600.0, -4200.0, 4600.0, 30.0
fnx = int(round((FX1 - FX0) / FC)) + 1
fny = int(round((FY1 - FY0) / FC)) + 1
FGX, FGY = np.meshgrid((FX0 + np.arange(fnx) * FC).astype(np.float32), (FY0 + np.arange(fny) * FC).astype(np.float32))
ZF, ZR = base_height(FGX, FGY)
ZF = ZF + ZR
incore = (FGX > X0 + 9) & (FGX < X1 - 9) & (FGY > Y0 + 9) & (FGY < Y1 - 9)
ZF = np.where(incore, ZF - 8.0, ZF)          # sink the far mesh under the detailed core so they never z-fight
fv = np.empty((fny * fnx, 3), np.float32)
fv[:, 0] = FGX.ravel()
fv[:, 1] = -FGY.ravel()
fv[:, 2] = ZF.ravel()
fi = np.arange(fny * fnx).reshape(fny, fnx)
fq = np.stack([fi[:-1, :-1], fi[:-1, 1:], fi[1:, 1:], fi[1:, :-1]], axis=-1).reshape(-1, 4)[:, ::-1].copy()
FF = fq.shape[0]
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
mf = bpy.data.meshes.new('SM_Terrain_Far')
mf.vertices.add(fny * fnx)
mf.vertices.foreach_set('co', fv.ravel())
mf.loops.add(FF * 4)
mf.loops.foreach_set('vertex_index', fq.ravel().astype(np.int32))
mf.polygons.add(FF)
mf.polygons.foreach_set('loop_start', np.arange(0, FF * 4, 4, dtype=np.int32))
mf.polygons.foreach_set('loop_total', np.full(FF, 4, np.int32))
mf.polygons.foreach_set('use_smooth', np.ones(FF, np.bool_))
mf.update()
mf.validate()
colf = mf.color_attributes.new('Col', 'BYTE_COLOR', 'POINT')
colf.data.foreach_set('color', np.tile(np.array([0, 0, 0, 1], np.float32), fny * fnx))
mf.materials.append(bpy.data.materials.get('Terrain') or bpy.data.materials.new('Terrain'))
fo = bpy.data.objects.new('SM_Terrain_Far', mf)
bpy.context.scene.collection.objects.link(fo)
bpy.ops.object.select_all(action='DESELECT')
fo.select_set(True)
bpy.context.view_layer.objects.active = fo
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, 'SM_Terrain_Far.fbx'), use_selection=True, apply_scale_options="FBX_SCALE_ALL",
                         object_types={'MESH'}, mesh_smooth_type='FACE', add_leaf_bones=False)
print('far mountains exported; height range', float(ZF.min()), float(ZF.max()), round(time.time() - t0, 1))
