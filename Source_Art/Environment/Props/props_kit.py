"""Street props for the town (runs inside Blender, metres, origin at the base centre, front/forward along +X)."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

OUT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Props\FBX"
os.makedirs(OUT, exist_ok=True)
SL = ['Paint', 'Glass', 'Metal', 'Rubber', 'Wood', 'Stone', 'Concrete', 'Light', 'Plaster']
COL = {'Paint': (0.6, 0.15, 0.1), 'Glass': (0.04, 0.06, 0.08), 'Metal': (0.5, 0.5, 0.52), 'Rubber': (0.03, 0.03, 0.03), 'Wood': (0.38, 0.26, 0.16),
       'Stone': (0.45, 0.43, 0.4), 'Concrete': (0.55, 0.55, 0.53), 'Light': (0.9, 0.85, 0.6), 'Plaster': (0.8, 0.77, 0.7)}


def mat(n):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n)
    m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = COL[n] + (1,)
    m.diffuse_color = COL[n] + (1,)
    return m


class P:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.cols = []

    def box(self, x0, x1, y0, y1, z0, z1, m, col=False):
        if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4:
            return
        v = bmesh.ops.create_cube(self.bm, size=1.0)['verts']
        idx = SL.index(m)
        for f in {f for p in v for f in p.link_faces}:
            f.material_index = idx
        for p in v:
            p.co = (x0 + (p.co.x + .5) * (x1 - x0), y0 + (p.co.y + .5) * (y1 - y0), z0 + (p.co.z + .5) * (z1 - z0))
        if col:
            self.cols.append((x0, x1, y0, y1, z0, z1))

    def prism_y(self, y0, y1, pts_xz, m, col=False):
        """Convex polygon in the XZ plane extruded along Y (side profile of a vehicle)."""
        idx = SL.index(m)
        a = [self.bm.verts.new((x, y0, z)) for x, z in pts_xz]
        b = [self.bm.verts.new((x, y1, z)) for x, z in pts_xz]
        fs = [self.bm.faces.new(a), self.bm.faces.new(b[::-1])]
        n = len(pts_xz)
        for i in range(n):
            j = (i + 1) % n
            fs.append(self.bm.faces.new((a[i], b[i], b[j], a[j])))
        for f in fs:
            f.material_index = idx
        if col:
            xs = [p[0] for p in pts_xz]
            zs = [p[1] for p in pts_xz]
            self.cols.append((min(xs), max(xs), y0, y1, min(zs), max(zs)))

    def frustum_y(self, y0, y1, bottom, top, z0, z1, x0b, x1b, x0t, x1t, m):
        """Cabin: trapezoid in plan (narrower at the top), side profile slanted."""
        idx = SL.index(m)
        vb = [(x0b, -bottom), (x1b, -bottom), (x1b, bottom), (x0b, bottom)]
        vt = [(x0t, -top), (x1t, -top), (x1t, top), (x0t, top)]
        lo = [self.bm.verts.new((x, y, z0)) for x, y in vb]
        hi = [self.bm.verts.new((x, y, z1)) for x, y in vt]
        fs = [self.bm.faces.new(lo[::-1]), self.bm.faces.new(hi)]
        for i in range(4):
            j = (i + 1) % 4
            fs.append(self.bm.faces.new((lo[i], lo[j], hi[j], hi[i])))
        for f in fs:
            f.material_index = idx

    def cyl_y(self, cx, cz, y0, y1, r, m, seg=14, cy=0.0):
        """Wheel: cylinder with its axis along Y."""
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=y1 - y0)
        idx = SL.index(m)
        for p in res['verts']:
            x, y, z = p.co.x, p.co.y, p.co.z
            # cone axis is Z: rotate so the axis becomes Y
            p.co = (cx + x, (y0 + y1) / 2 + z, cz + y)
        for f in {f for p in res['verts'] for f in p.link_faces}:
            f.material_index = idx

    def cyl_z(self, cx, cy, z0, z1, r, m, seg=10, col=False):
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=z1 - z0)
        idx = SL.index(m)
        for p in res['verts']:
            p.co = (cx + p.co.x, cy + p.co.y, (z0 + z1) / 2 + p.co.z)
        for f in {f for p in res['verts'] for f in p.link_faces}:
            f.material_index = idx
        if col:
            self.cols.append((cx - r, cx + r, cy - r, cy + r, z0, z1))

    def finish(self, collide=True):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for s in SL:
            me.materials.append(mat(s))
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.cube_project(cube_size=1.0)
        bpy.ops.object.mode_set(mode='OBJECT')
        objs = [ob]
        for i, c in enumerate(self.cols, 1):
            bm = bmesh.new()
            v = bmesh.ops.create_cube(bm, size=1.0)['verts']
            for p in v:
                p.co = (c[0] + (p.co.x + .5) * (c[1] - c[0]), c[2] + (p.co.y + .5) * (c[3] - c[2]), c[4] + (p.co.z + .5) * (c[5] - c[4]))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            m2 = bpy.data.meshes.new('UCX_%s_%02d' % (self.name, i))
            bm.to_mesh(m2)
            bm.free()
            m2.materials.append(mat('Stone'))
            o2 = bpy.data.objects.new('UCX_%s_%02d' % (self.name, i), m2)
            bpy.context.scene.collection.objects.link(o2)
            objs.append(o2)
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, self.name + '.fbx'), use_selection=True, apply_scale_options="FBX_SCALE_ALL",
                                 object_types={'MESH'}, mesh_smooth_type='FACE', add_leaf_bones=False)


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me)


def wheels(p, xs, wy, r, wz=None):
    wz = r if wz is None else wz
    for x in xs:
        for s in (-1, 1):
            p.cyl_y(x, wz, s * wy - 0.11 if s > 0 else s * wy - 0.11, s * wy + 0.11, r, 'Rubber', 14)
            p.cyl_y(x, wz, s * (wy + 0.12), s * (wy + 0.12) + (0.02 if s > 0 else -0.02), r * 0.55, 'Metal', 10)


def sedan(name, L=4.2, W=1.66, H=1.42):
    p = P(name)
    hl, hw = L / 2, W / 2
    # lower body, slightly tapered at the nose
    p.prism_y(-hw, hw, [(-hl, 0.32), (hl, 0.32), (hl, 0.62), (hl - 0.18, 0.86), (-hl + 0.1, 0.9), (-hl, 0.7)], 'Paint', True)
    # glass house
    p.frustum_y(0, 0, hw - 0.03, hw - 0.22, 0.86, H, -1.0, 1.15, -0.62, 0.72, 'Glass')
    p.frustum_y(0, 0, hw - 0.04, hw - 0.24, H - 0.03, H + 0.04, -0.64, 0.74, -0.62, 0.72, 'Paint')
    p.box(-hl - 0.03, -hl + 0.1, -hw + 0.12, hw - 0.12, 0.3, 0.46, 'Metal')
    p.box(hl - 0.1, hl + 0.03, -hw + 0.12, hw - 0.12, 0.3, 0.46, 'Metal')
    for s in (-1, 1):
        p.box(hl - 0.04, hl + 0.01, s * (hw - 0.35) - 0.12, s * (hw - 0.35) + 0.12, 0.62, 0.78, 'Light')
        p.box(-hl - 0.01, -hl + 0.04, s * (hw - 0.3) - 0.1, s * (hw - 0.3) + 0.1, 0.62, 0.74, 'Rubber')
    wheels(p, (-hl + 0.78, hl - 0.8), hw - 0.12, 0.31)
    p.finish()


def minibus(name, L=5.4, W=1.9, H=2.35):
    p = P(name)
    hl, hw = L / 2, W / 2
    p.prism_y(-hw, hw, [(-hl, 0.38), (hl, 0.38), (hl, 1.0), (hl - 0.45, 1.55), (hl - 0.9, H), (-hl, H), (-hl, 0.5)], 'Paint', True)
    # window band
    p.box(-hl + 0.25, hl - 0.95, -hw - 0.01, hw + 0.01, 1.2, 1.9, 'Glass')
    p.prism_y(-hw + 0.08, hw - 0.08, [(hl - 0.95, 1.55), (hl - 0.45, 1.58), (hl - 0.9, 2.05), (hl - 1.0, 2.05)], 'Glass')
    p.box(-hl - 0.03, hl + 0.03, -hw + 0.1, hw - 0.1, 0.3, 0.45, 'Metal')
    for s in (-1, 1):
        p.box(hl - 0.04, hl + 0.01, s * 0.7 - 0.12, s * 0.7 + 0.12, 0.7, 0.9, 'Light')
    wheels(p, (-hl + 1.0, hl - 1.15), hw - 0.12, 0.36)
    p.finish()


def pickup(name, L=4.9, W=1.75, H=1.55):
    p = P(name)
    hl, hw = L / 2, W / 2
    p.prism_y(-hw, hw, [(-hl, 0.4), (hl, 0.4), (hl, 0.78), (hl - 0.25, 0.95), (-hl, 0.95)], 'Paint', True)
    # cab and open bed
    p.frustum_y(0, 0, hw - 0.04, hw - 0.18, 0.95, H, 0.1, 1.5, 0.3, 1.2, 'Glass')
    p.frustum_y(0, 0, hw - 0.05, hw - 0.2, H - 0.03, H + 0.03, 0.3, 1.2, 0.3, 1.2, 'Paint')
    p.box(-hl, 0.0, -hw, hw, 0.95, 1.2, 'Paint')
    p.box(-hl, -hl + 0.1, -hw, hw, 1.2, 1.2 + 0.02, 'Metal')
    p.box(-hl + 0.1, 0.0, -hw + 0.05, hw - 0.05, 0.88, 0.95, 'Rubber')
    wheels(p, (-hl + 0.95, hl - 0.9), hw - 0.1, 0.34)
    p.finish()


def tractor(name, L=3.6, W=1.9):
    p = P(name)
    p.box(-0.5, 1.5, -0.3, 0.3, 0.55, 1.15, 'Paint', True)       # engine hood
    p.box(-1.45, -0.05, -0.55, 0.55, 0.55, 1.1, 'Paint', True)  # transmission
    p.box(-1.35, -0.2, -0.5, 0.5, 1.1, 2.4, 'Glass')
    p.box(-1.4, -0.15, -0.55, 0.55, 2.4, 2.45, 'Paint')
    for s in (-1, 1):
        p.cyl_y(-1.0, 0.85, s * 0.85 - 0.22, s * 0.85 + 0.22, 0.85, 'Rubber', 16)
        p.cyl_y(1.15, 0.45, s * 0.7 - 0.12, s * 0.7 + 0.12, 0.45, 'Rubber', 14)
        p.box(1.15 - 0.03, 1.15 + 0.03, s * 0.55, s * 0.62, 0.35, 0.55, 'Metal')
    p.cyl_z(1.2, 0.0, 1.15, 1.7, 0.05, 'Metal', 8)
    p.finish()


def fence(name, L=3.0, H=1.1, kind='picket'):
    p = P(name)
    if kind == 'picket':
        for i in range(2):
            x = -L / 2 + i * L
            p.box(x - 0.05, x + 0.05, -0.05, 0.05, 0.0, H + 0.1, 'Wood', True)
        p.box(-L / 2, L / 2, -0.03, 0.03, 0.25, 0.32, 'Wood')
        p.box(-L / 2, L / 2, -0.03, 0.03, H - 0.3, H - 0.23, 'Wood')
        n = 14
        for i in range(n):
            x = -L / 2 + 0.1 + i * (L - 0.2) / (n - 1)
            p.box(x - 0.035, x + 0.035, 0.03, 0.05, 0.1, H + (0.04 if i % 2 else 0.0), 'Wood')
    elif kind == 'wire':
        for i in range(3):
            x = -L / 2 + i * L / 2
            p.box(x - 0.05, x + 0.05, -0.05, 0.05, 0.0, H, 'Wood', i == 1)
        for z in (0.3, 0.6, 0.9):
            p.box(-L / 2, L / 2, -0.01, 0.01, z, z + 0.015, 'Metal')
    else:  # dry-stone wall
        rng = random.Random(4)
        z = 0.0
        rowh = 0.22
        for r in range(4):
            x = -L / 2 + (0.15 if r % 2 else 0.0)
            while x < L / 2 - 0.1:
                w = rng.uniform(0.28, 0.55)
                w = min(w, L / 2 - x)
                p.box(x + 0.01, x + w - 0.01, -0.22 + rng.uniform(0, 0.03), 0.22 - rng.uniform(0, 0.03), z, z + rowh * rng.uniform(0.9, 1.05), 'Stone')
                x += w
            z += rowh
        p.cols.append((-L / 2, L / 2, -0.23, 0.23, 0.0, 0.88))
    p.finish()


def utility_pole(name, H=9.0):
    p = P(name)
    p.cyl_z(0, 0, 0.0, H, 0.16, 'Wood', 10, True)
    for z in (H - 0.5, H - 1.3):
        p.box(-1.0, 1.0, -0.06, 0.06, z, z + 0.12, 'Wood')
        for x in (-0.85, -0.3, 0.3, 0.85):
            p.box(x - 0.04, x + 0.04, -0.04, 0.04, z + 0.12, z + 0.3, 'Concrete')
    p.box(-0.06, 0.06, 0.16, 0.2, 3.0, 3.25, 'Metal')
    p.finish()


def street_lamp(name, H=5.2):
    p = P(name)
    p.cyl_z(0, 0, 0.0, 0.5, 0.17, 'Concrete', 8, True)
    p.cyl_z(0, 0, 0.5, H, 0.06, 'Metal', 8)
    p.box(-0.04, 1.0, -0.04, 0.04, H - 0.1, H, 'Metal')
    p.box(0.8, 1.3, -0.15, 0.15, H - 0.2, H - 0.05, 'Metal')
    p.box(0.85, 1.25, -0.11, 0.11, H - 0.24, H - 0.2, 'Light')
    p.finish()


def woodpile(name):
    p = P(name)
    rng = random.Random(8)
    for row in range(5):
        for k in range(9 - row):
            x = -0.9 + row * 0.1 + k * 0.2
            p.cyl_y(x, 0.12 + row * 0.19, -0.5, 0.5, 0.095, 'Wood', 8)
    p.cols.append((-1.0, 1.0, -0.5, 0.5, 0.0, 1.0))
    p.box(-1.1, -1.0, -0.5, -0.4, 0.0, 1.0, 'Wood')
    p.box(1.0, 1.1, -0.5, -0.4, 0.0, 1.0, 'Wood')
    p.box(-1.1, -1.0, 0.4, 0.5, 0.0, 1.0, 'Wood')
    p.box(1.0, 1.1, 0.4, 0.5, 0.0, 1.0, 'Wood')
    p.finish()


def barrel(name):
    p = P(name)
    p.cyl_z(0, 0, 0.0, 0.9, 0.29, 'Metal', 14, True)
    for z in (0.15, 0.45, 0.75):
        p.cyl_z(0, 0, z, z + 0.04, 0.3, 'Rubber', 14)
    p.finish()


def crate(name):
    p = P(name)
    p.box(-0.4, 0.4, -0.4, 0.4, 0.0, 0.8, 'Wood', True)
    for z in (0.1, 0.4, 0.7):
        p.box(-0.42, 0.42, -0.42, 0.42, z, z + 0.05, 'Wood')
    p.finish()


def bench(name):
    p = P(name)
    p.box(-0.9, 0.9, -0.22, 0.22, 0.43, 0.48, 'Wood', True)
    p.box(-0.9, 0.9, -0.24, -0.2, 0.55, 0.95, 'Wood')
    for x in (-0.8, 0.8):
        p.box(x - 0.05, x + 0.05, -0.2, 0.2, 0.0, 0.45, 'Metal')
        p.box(x - 0.05, x + 0.05, -0.26, -0.2, 0.45, 0.95, 'Metal')
    p.finish()


def trash_bin(name):
    p = P(name)
    p.cyl_z(0, 0, 0.0, 0.95, 0.3, 'Metal', 12, True)
    p.cyl_z(0, 0, 0.95, 1.0, 0.33, 'Rubber', 12)
    p.finish()


def bus_shelter(name):
    p = P(name)
    p.box(-1.8, 1.8, -0.9, 0.9, 2.55, 2.65, 'Concrete', True)
    for (x, y) in ((-1.7, -0.8), (-1.7, 0.8), (1.7, -0.8), (1.7, 0.8)):
        p.box(x - 0.05, x + 0.05, y - 0.05, y + 0.05, 0.0, 2.55, 'Metal', True)
    p.box(-1.75, 1.75, 0.82, 0.88, 0.5, 2.5, 'Glass')
    p.box(-1.75, -1.7, -0.85, 0.85, 0.5, 2.5, 'Glass')
    p.box(-1.2, 1.2, 0.4, 0.78, 0.42, 0.5, 'Wood')
    p.finish()


def fountain(name):
    """Stone drinking fountain (cesme): a back wall with a spout and a trough."""
    p = P(name)
    p.box(-1.0, 1.0, -0.3, 0.3, 0.0, 2.4, 'Stone', True)
    p.box(-1.1, 1.1, -0.35, 0.35, 2.4, 2.6, 'Stone')
    p.box(-0.5, 0.5, 0.3, 0.55, 0.9, 1.3, 'Stone', False)          # niche spout block
    p.box(-0.1, 0.1, 0.45, 0.62, 1.15, 1.2, 'Metal')
    p.box(-1.0, 1.0, 0.3, 1.1, 0.0, 0.55, 'Stone', True)           # trough
    p.box(-0.88, 0.88, 0.42, 0.98, 0.18, 0.56, 'Concrete')
    p.finish()


def monument(name):
    p = P(name)
    p.box(-1.6, 1.6, -1.6, 1.6, 0.0, 0.35, 'Stone', True)
    p.box(-1.2, 1.2, -1.2, 1.2, 0.35, 0.7, 'Stone', True)
    p.box(-0.5, 0.5, -0.5, 0.5, 0.7, 3.4, 'Stone', True)
    p.box(-0.6, 0.6, -0.6, 0.6, 3.4, 3.55, 'Stone')
    p.finish()


def water_tower(name):
    p = P(name)
    for (x, y) in ((-1.0, -1.0), (-1.0, 1.0), (1.0, -1.0), (1.0, 1.0)):
        p.box(x - 0.1, x + 0.1, y - 0.1, y + 0.1, 0.0, 7.0, 'Concrete', True)
    p.box(-1.2, 1.2, -1.2, 1.2, 7.0, 7.3, 'Concrete')
    p.cyl_z(0, 0, 7.3, 10.5, 2.0, 'Metal', 18)
    p.finish()


clear()
sedan('SM_P_Car_Sedan')
minibus('SM_P_Minibus')
pickup('SM_P_Pickup')
tractor('SM_P_Tractor')
fence('SM_P_Fence_Picket', 3.0, 1.1, 'picket')
fence('SM_P_Fence_Wire', 3.0, 1.0, 'wire')
fence('SM_P_Wall_Stone', 3.0, 0.9, 'stone')
utility_pole('SM_P_UtilityPole')
street_lamp('SM_P_StreetLamp')
woodpile('SM_P_Woodpile')
barrel('SM_P_Barrel')
crate('SM_P_Crate')
bench('SM_P_Bench')
trash_bin('SM_P_TrashBin')
bus_shelter('SM_P_BusShelter')
fountain('SM_P_Fountain')
monument('SM_P_Monument')
water_tower('SM_P_WaterTower')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(OUT), 'Props.blend'))
print('props done')
