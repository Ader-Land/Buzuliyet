"""Hand-sized items, the wood stove and the window-sill snow (runs inside Blender; metres; origin at the base centre; front along +X).
Builds in its own scene "BuzItems" so the open file is left alone. Each item exports as SM_Item_<Name>.fbx with UCX boxes.
Material slot names map to MI_I_* instances in import_items.py. Budget: under ~2000 triangles per item (CLAUDE.md)."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, noise

OUT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Items\FBX"
os.makedirs(OUT, exist_ok=True)
# preview colours only; the Unreal look comes from the MI_I_* instances
COL = {'Iron': (0.06, 0.06, 0.065), 'Enamel': (0.8, 0.76, 0.66), 'EnamelBlue': (0.12, 0.25, 0.5), 'Brass': (0.7, 0.5, 0.2),
       'Metal': (0.5, 0.5, 0.52), 'Bark': (0.2, 0.14, 0.09), 'WoodLight': (0.75, 0.6, 0.42), 'Tin': (0.65, 0.65, 0.67),
       'Label': (0.6, 0.16, 0.1), 'Food': (0.35, 0.18, 0.08), 'Coat': (0.1, 0.14, 0.2), 'Pants': (0.16, 0.16, 0.17),
       'Wool': (0.5, 0.12, 0.1), 'Leather': (0.22, 0.13, 0.07), 'Fur': (0.75, 0.7, 0.62), 'Rubber': (0.03, 0.03, 0.03),
       'Snow': (0.9, 0.93, 0.97), 'Water': (0.05, 0.08, 0.1), 'Paint': (0.6, 0.15, 0.1), 'Canister': (0.12, 0.28, 0.6),
       'Light': (1.0, 0.5, 0.15),
       'Curtain': (0.42, 0.36, 0.26), 'Blanket': (0.25, 0.3, 0.26), 'Paper': (0.8, 0.78, 0.7), 'Coir': (0.35, 0.27, 0.16),
       'Glass': (0.6, 0.75, 0.8), 'Frost': (0.9, 0.95, 1.0)}
R = random.Random(7)


def scene():
    sc = bpy.data.scenes.get('BuzItems') or bpy.data.scenes.new('BuzItems')
    bpy.context.window.scene = sc
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    for o in list(sc.collection.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for me in list(bpy.data.meshes):
        if me.users == 0 and (me.name.startswith('SM_Item_') or me.name.startswith('UCX_SM_Item_') or me.name.startswith('_')):
            bpy.data.meshes.remove(me)
    return sc


def material(n):
    m = bpy.data.materials.get('BI_' + n) or bpy.data.materials.new('BI_' + n)
    m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = COL[n] + (1,)
    m.diffuse_color = COL[n] + (1,)
    return m


def xf(loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    return (Matrix.Translation(Vector(loc)) @ Matrix.Rotation(math.radians(rot[2]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 4, 'Y')
            @ Matrix.Rotation(math.radians(rot[0]), 4, 'X') @ Matrix.Diagonal(Vector(scale + (1,)) if len(scale) == 3 else Vector(scale)))


def subsurf(bm, level):
    """Catmull-Clark through a throwaway object (bmesh has no subdivision-surface operator)."""
    me = bpy.data.meshes.new('_tmp')
    bm.to_mesh(me)
    ob = bpy.data.objects.new('_tmp', me)
    bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new('s', 'SUBSURF')
    md.levels = level
    md.render_levels = level
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    out = bmesh.new()
    out.from_mesh(ev.to_mesh())
    ev.to_mesh_clear()
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.meshes.remove(me)
    bm.free()
    return out


class Item:
    def __init__(self, name):
        self.name = 'SM_Item_' + name
        self.bm = bmesh.new()
        self.slots = []
        self.cols = []

    def slot(self, m):
        if m not in self.slots:
            self.slots.append(m)
        return self.slots.index(m)

    def put(self, bm, m, M=None, mats=None):
        """Append a part. mats: optional per-face callable(face) -> material name."""
        if M is not None:
            bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        for f in bm.faces:
            f.material_index = self.slot(mats(f) if mats else m)
        me = bpy.data.meshes.new('_part')
        bm.to_mesh(me)
        bm.free()
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)

    # ---------------------------------------------------------------- primitives (all centred on the origin before M)
    def box(self, size, m, M, bevel=0.0, seg=2, mats=None):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
        if bevel > 0:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)
        self.put(bm, m, M, mats)

    def cyl(self, r, h, m, M, seg=16, r2=None, cap=True, bevel=0.0, mats=None):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=cap, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
        if bevel > 0:
            rim = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6]
            bmesh.ops.bevel(bm, geom=rim, offset=bevel, segments=2, profile=0.5, affect='EDGES', clamp_overlap=True)
        self.put(bm, m, M, mats)

    def lathe(self, prof, m, M, seg=20, mats=None):
        """Profile [(r, z), ...] from the axis outwards and back, spun around Z."""
        bm = bmesh.new()
        rings = []
        for (r, z) in prof:
            ring = [bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for a in (2 * math.pi * i / seg for i in range(seg))] if r > 1e-6 else [bm.verts.new((0, 0, z))]
            rings.append(ring)
        for a, b in zip(rings[:-1], rings[1:]):
            if len(a) == 1 and len(b) == 1:
                continue
            for i in range(seg):
                j = (i + 1) % seg
                if len(a) == 1:
                    bm.faces.new((a[0], b[i], b[j]))
                elif len(b) == 1:
                    bm.faces.new((a[i], b[0], a[j]))
                else:
                    bm.faces.new((a[i], b[i], b[j], a[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self.put(bm, m, M, mats)

    def blob(self, size, m, M, level=2, amp=0.0, freq=6.0, seed=0, flat_bottom=True, cuts=1, mats=None):
        """Soft rounded slab (fabric, snow): a subdivided box smoothed, then nudged with noise."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        if cuts:
            bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=cuts, use_grid_fill=True)
        bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
        bm = subsurf(bm, level)
        # subdivision shrinks a coarse box (a lot when uncut); scale it back to the size asked for
        for k in range(3):
            a, b = min(v.co[k] for v in bm.verts), max(v.co[k] for v in bm.verts)
            f = size[k] / max(b - a, 1e-6)
            for v in bm.verts:
                v.co[k] = (v.co[k] - (a + b) / 2) * f
        bm.normal_update()
        lo = min(v.co.z for v in bm.verts)
        off = Vector((seed * 3.1, seed * 1.7, seed * 2.3))
        for v in bm.verts:
            if amp > 0:
                v.co += v.normal * amp * noise.noise(v.co * freq + off)
            if flat_bottom and v.co.z < lo + size[2] * 0.12:
                v.co.z = lo + (v.co.z - lo) * 0.25
        lo = min(v.co.z for v in bm.verts)
        for v in bm.verts:
            v.co.z -= lo + size[2] / 2      # bottom at -h/2 so M places it like a box
        self.put(bm, m, M, mats)

    def wedge(self, length, r, m_bark, m_core, M, seg=6, ang=90):
        """Split firewood: a circular sector extruded along X; bark on the arc, pale wood on the cuts."""
        bm = bmesh.new()
        prof = [(0.0, 0.0)] + [(r * (0.92 + 0.08 * R.random()) * math.cos(math.radians(-ang / 2 + ang * i / seg)),
                                r * (0.92 + 0.08 * R.random()) * math.sin(math.radians(-ang / 2 + ang * i / seg))) for i in range(seg + 1)]
        a = [bm.verts.new((-length / 2, y, z)) for (z, y) in prof]
        b = [bm.verts.new((length / 2, y, z)) for (z, y) in prof]
        fa, fb = bm.faces.new(a), bm.faces.new(b[::-1])
        side = []
        n = len(prof)
        for i in range(n):
            j = (i + 1) % n
            side.append((bm.faces.new((a[i], a[j], b[j], b[i])), 0 < i < n - 1 and 0 < j))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bark = {f for f, is_arc in side if is_arc}
        self.put(bm, None, M, mats=lambda f: m_bark if f in bark else m_core)

    def collide(self, lo, hi):
        self.cols.append((lo, hi))

    # ---------------------------------------------------------------- export
    def finish(self):
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for f in bm.faces:
            f.smooth = True
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(38):
                e.smooth = False
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        for s in self.slots:
            me.materials.append(material(s))
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.cube_project(cube_size=0.5)
        bpy.ops.object.mode_set(mode='OBJECT')
        objs = [ob]
        for i, (lo, hi) in enumerate(self.cols, 1):
            cb = bmesh.new()
            bmesh.ops.create_cube(cb, size=1.0)
            for v in cb.verts:
                v.co = Vector((lo[k] + (v.co[k] + 0.5) * (hi[k] - lo[k]) for k in range(3)))
            cm = bpy.data.meshes.new('UCX_%s_%02d' % (self.name, i))
            cb.to_mesh(cm)
            cb.free()
            # the object name is what Unreal reads; the mesh data may carry a .001 suffix from an earlier run
            co = bpy.data.objects.new('UCX_%s_%02d' % (self.name, i), cm)
            bpy.context.scene.collection.objects.link(co)
            co.hide_render = True
            co.display_type = 'WIRE'
            objs.append(co)
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, self.name + '.fbx'), use_selection=True, apply_scale_options='FBX_SCALE_ALL',
                                 object_types={'MESH'}, mesh_smooth_type='EDGE', add_leaf_bones=False)
        d = ob.dimensions
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        print('%-24s %.3f x %.3f x %.3f m  %5d tris  slots %s' % (self.name, d.x, d.y, d.z, tris, self.slots))
        return ob


# ==================================================================== items
def stove():
    """Round cast-iron 'silindir soba' on four legs, enamel bands, fire door and ash drawer; flue up to the ceiling (2.6 m)."""
    it = Item('Stove')
    for a in (45, 135, 225, 315):                                        # curved legs
        x, y = 0.2 * math.cos(math.radians(a)), 0.2 * math.sin(math.radians(a))
        it.box((0.05, 0.035, 0.14), 'Iron', xf((x, y, 0.07), (0, 0, a)), bevel=0.008)
    it.cyl(0.27, 0.05, 'Iron', xf((0, 0, 0.165)), seg=18, bevel=0.01)     # base plate
    it.cyl(0.235, 0.62, 'Iron', xf((0, 0, 0.5)), seg=18)                  # body
    for z in (0.26, 0.74):                                               # enamel bands
        it.cyl(0.245, 0.05, 'Enamel', xf((0, 0, z)), seg=18, bevel=0.006)
    it.cyl(0.255, 0.04, 'Iron', xf((0, 0, 0.83)), seg=18, bevel=0.01)     # top rim
    it.cyl(0.2, 0.06, 'Iron', xf((0, 0, 0.88)), seg=18, r2=0.12)          # dome
    it.cyl(0.11, 0.015, 'Iron', xf((0, 0, 0.917)), seg=20, bevel=0.004)   # lid ring
    # fire door (front +X) with a brass knob, a small glow slit and hinges
    it.box((0.03, 0.2, 0.17), 'Iron', xf((0.245, 0, 0.5)), bevel=0.008)
    it.box((0.006, 0.13, 0.05), 'Light', xf((0.262, 0, 0.46)), bevel=0.004)           # mica window: glows (GlowIntensity) while the stove burns
    it.box((0.008, 0.15, 0.006), 'Iron', xf((0.26, 0, 0.495)))                       # frame above and below the window
    it.box((0.008, 0.15, 0.006), 'Iron', xf((0.26, 0, 0.425)))
    it.cyl(0.014, 0.03, 'Brass', xf((0.27, 0.075, 0.52), (0, 90, 0)), seg=10)
    it.box((0.025, 0.015, 0.04), 'Iron', xf((0.245, -0.105, 0.56)))
    it.box((0.025, 0.015, 0.04), 'Iron', xf((0.245, -0.105, 0.44)))
    # ash drawer
    it.box((0.04, 0.22, 0.06), 'Iron', xf((0.24, 0, 0.23)), bevel=0.006)
    it.box((0.02, 0.07, 0.012), 'Brass', xf((0.265, 0, 0.23)), bevel=0.003)
    # flue: short collar, damper key, pipe to the ceiling with a joint every metre
    it.cyl(0.075, 0.06, 'Iron', xf((-0.06, 0, 0.95)), seg=16)
    it.cyl(0.065, 1.65, 'Iron', xf((-0.06, 0, 1.775)), seg=16, cap=False)   # rooms are 2.6 m high (measured)
    for z in (1.15, 1.9):
        it.cyl(0.07, 0.03, 'Iron', xf((-0.06, 0, z)), seg=16)
    it.cyl(0.006, 0.2, 'Metal', xf((-0.06, 0, 1.25), (90, 0, 0)), seg=6)
    it.cyl(0.02, 0.04, 'Brass', xf((-0.06, 0.1, 1.25), (90, 0, 0)), seg=8)
    it.cyl(0.11, 0.03, 'Metal', xf((-0.06, 0, 2.585)), seg=16)            # ceiling plate
    it.collide((-0.27, -0.27, 0.0), (0.27, 0.27, 0.93))
    it.collide((-0.13, -0.07, 0.93), (0.01, 0.07, 2.6))
    return it.finish()


def wood():
    """Five split logs, three below and two on top."""
    it = Item('Wood')
    L = 0.4
    spots = [(-0.11, 0.0, 0), (0.0, 0.0, 0), (0.11, 0.0, 0), (-0.055, 0.085, 1), (0.055, 0.085, 1)]
    for (y, z, layer) in spots:
        it.wedge(L + R.uniform(-0.03, 0.03), 0.075, 'Bark', 'WoodLight',
                 xf((R.uniform(-0.02, 0.02), y, z + 0.0), (R.uniform(-90, 90) // 30 * 30 + 45 + R.uniform(-8, 8), 0, R.uniform(-6, 6))), seg=5)
    bm = it.bm                                                            # drop the stack so its lowest point sits on z = 0
    lo = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        v.co.z -= lo
    it.collide((-0.22, -0.2, 0.0), (0.22, 0.2, 0.2))
    return it.finish()


def lighter():
    """Old flip-top petrol lighter, standing (slightly over real size so it reads on a shelf)."""
    it = Item('Lighter')
    w, d, h = 0.045, 0.017, 0.07
    it.box((d, w, h * 0.66), 'Metal', xf((0, 0, h * 0.33)), bevel=0.004, seg=3)
    it.box((d, w, h * 0.33), 'Metal', xf((0, 0, h * 0.66 + h * 0.165 + 0.0008)), bevel=0.004, seg=3)
    it.box((d * 1.02, w * 0.9, 0.0015), 'Brass', xf((0, 0, h * 0.66)))  # lid seam
    it.cyl(0.003, 0.012, 'Brass', xf((0, w / 2 - 0.004, h * 0.66), (90, 0, 0)), seg=8)   # hinge
    it.collide((-d / 2, -w / 2, 0), (d / 2, w / 2, h))
    return it.finish()


def can(it, M, opened=False):
    h, r = 0.11, 0.041
    it.lathe([(0.0, 0.0), (r - 0.003, 0.0), (r, 0.003), (r, h - 0.003), (r - 0.003, h), (r - 0.006, h - 0.004)] +
             ([(r - 0.006, 0.012), (0.0, 0.012)] if opened else [(0.0, h - 0.004)]), 'Tin', M, seg=18)
    it.cyl(r + 0.0008, h - 0.03, 'Label', M @ xf((0, 0, h / 2)), seg=18, cap=False)
    for z in (0.02, 0.09):                                                # rolled ribs
        it.cyl(r + 0.0012, 0.003, 'Tin', M @ xf((0, 0, z)), seg=18, cap=False)
    if opened:
        it.cyl(r - 0.007, 0.004, 'Food', M @ xf((0, 0, h - 0.025)), seg=14)
        it.cyl(r - 0.004, 0.001, 'Tin', M @ xf((0.0, -r - 0.01, h + 0.02), (70, 0, 0)), seg=14)   # lid bent up


def canned_food():
    it = Item('CannedFood')
    can(it, xf((0, -0.043, 0)))
    can(it, xf((0, 0.043, 0), (0, 0, 40)))
    can(it, xf((0, 0, 0.1105), (0, 0, 15)))
    it.collide((-0.042, -0.085, 0), (0.042, 0.085, 0.221))
    return it.finish()


def can_open():
    it = Item('CanOpen')
    can(it, Matrix(), opened=True)
    it.collide((-0.042, -0.042, 0), (0.042, 0.042, 0.11))
    return it.finish()


def cup(name, fill=None):
    """White enamel cup with a blue rim and handle; fill: None, 'Snow' or 'Water'."""
    it = Item(name)
    r, h = 0.05, 0.085
    prof = [(0.0, 0.002), (r - 0.006, 0.0), (r, 0.006), (r + 0.001, h), (r + 0.003, h + 0.002), (r - 0.002, h + 0.004), (r - 0.004, h),
            (r - 0.005, 0.009), (0.0, 0.008)]
    rim_z = h - 0.004
    it.lathe(prof, None, Matrix(), seg=22,
             mats=lambda f: 'EnamelBlue' if f.calc_center_median().z > rim_z or f.calc_center_median().z < 0.003 else 'Enamel')
    # handle: a bent strip on +Y
    pts = [(0.0, r - 0.002, 0.07), (0.0, r + 0.022, 0.068), (0.0, r + 0.03, 0.045), (0.0, r + 0.02, 0.022), (0.0, r - 0.002, 0.02)]
    for a, b in zip(pts[:-1], pts[1:]):
        va, vb = Vector(a), Vector(b)
        mid, d = (va + vb) / 2, vb - va
        ang = math.degrees(math.atan2(d.z, d.y))
        it.box((0.012, d.length + 0.004, 0.005), 'EnamelBlue', xf(mid, (ang, 0, 0)), bevel=0.0015, seg=1)
    if fill == 'Snow':
        it.blob((r * 1.75, r * 1.75, 0.04), 'Snow', xf((0, 0, h - 0.004)), level=2, amp=0.003, freq=40, seed=3, cuts=0)
    elif fill == 'Water':
        it.cyl(r - 0.005, 0.002, 'Water', xf((0, 0, h - 0.018)), seg=22)
    it.collide((-r, -r, 0), (r, r + 0.03, h + 0.005))
    return it.finish()


def coat():
    """Folded wool coat: two stacked folds, a sleeve across the top, collar and buttons."""
    it = Item('Coat')
    it.blob((0.36, 0.48, 0.05), 'Coat', xf((0, 0, 0.025)), level=2, amp=0.006, freq=9, seed=1, cuts=1)
    it.blob((0.34, 0.46, 0.045), 'Coat', xf((0.005, 0.005, 0.065), (0, 0, 1.5)), level=2, amp=0.006, freq=9, seed=2, cuts=1)
    it.blob((0.11, 0.44, 0.05), 'Coat', xf((-0.06, 0.0, 0.1), (0, 0, -6)), level=1, amp=0.004, freq=12, seed=4, cuts=1)   # sleeve
    it.blob((0.36, 0.08, 0.035), 'Coat', xf((0.0, -0.215, 0.1)), level=2, amp=0.003, freq=14, seed=5, cuts=0)            # collar
    for y in (-0.12, -0.02, 0.08, 0.18):
        it.cyl(0.011, 0.005, 'Leather', xf((0.13, y, 0.09)), seg=10)
    it.collide((-0.18, -0.25, 0), (0.18, 0.25, 0.13))
    return it.finish()


def pants():
    """Folded trousers: two legs with a crease, waistband with belt loops."""
    it = Item('Pants')
    for y in (-0.075, 0.075):
        it.blob((0.36, 0.145, 0.045), 'Pants', xf((0, y, 0.0225)), level=2, amp=0.004, freq=10, seed=int(y * 100) + 9, cuts=1)
    it.blob((0.06, 0.3, 0.05), 'Pants', xf((-0.16, 0, 0.03)), level=2, amp=0.003, freq=12, seed=12, cuts=0)               # waistband
    for y in (-0.12, -0.04, 0.04, 0.12):
        it.box((0.05, 0.012, 0.004), 'Pants', xf((-0.16, y, 0.056)))
    it.box((0.012, 0.03, 0.008), 'Metal', xf((-0.135, 0.0, 0.055)), bevel=0.002, seg=1)                                   # button
    it.collide((-0.19, -0.15, 0), (0.18, 0.15, 0.06))
    return it.finish()


def glove(it, M, seed):
    """Wool mitten lying flat: hand, thumb and a ribbed cuff."""
    # parts overlap: a smoothed box is an ellipse in plan, so touching ends would leave gaps
    it.blob((0.18, 0.105, 0.032), 'Wool', M @ xf((0.03, 0, 0.016)), level=2, amp=0.002, freq=30, seed=seed, cuts=1)      # hand
    it.blob((0.08, 0.034, 0.026), 'Wool', M @ xf((-0.005, -0.045, 0.013), (0, 0, -32)), level=2, cuts=0)                # thumb
    it.blob((0.07, 0.11, 0.036), 'Wool', M @ xf((-0.07, 0, 0.018)), level=2, amp=0.0015, freq=60, seed=seed + 1, cuts=0)  # cuff
    for k in range(4):
        it.box((0.05, 0.004, 0.002), 'Wool', M @ xf((-0.072, -0.033 + k * 0.022, 0.035)))


def gloves():
    it = Item('Gloves')
    glove(it, xf((0, -0.055, 0), (0, 0, -8)), 2)
    glove(it, xf((0.02, 0.06, 0.012), (0, 0, 166)) @ xf(scale=(1, -1, 1)), 6)
    it.collide((-0.14, -0.13, 0), (0.15, 0.13, 0.05))
    return it.finish()


def boot(it, M):
    it.blob((0.3, 0.11, 0.035), 'Rubber', M @ xf((0.03, 0, 0.0175)), level=1, cuts=1)                                     # sole
    it.blob((0.27, 0.1, 0.1), 'Leather', M @ xf((0.035, 0, 0.075)), level=2, amp=0.003, freq=15, seed=1, cuts=0)          # foot
    it.cyl(0.056, 0.2, 'Leather', M @ xf((-0.06, 0, 0.16)), seg=16, r2=0.06)                                              # shaft
    it.cyl(0.066, 0.045, 'Fur', M @ xf((-0.06, 0, 0.27)), seg=16, bevel=0.012)                                            # fur collar
    for z in (0.12, 0.16, 0.2):                                                                                          # laces
        it.box((0.01, 0.07, 0.006), 'Rubber', M @ xf((0.0, 0, z), (0, 0, 0)))


def hat_boots():
    """A pair of winter boots and a wool beanie lying against them."""
    it = Item('HatBoots')
    boot(it, xf((0, -0.07, 0)))
    boot(it, xf((0.02, 0.07, 0), (0, 0, 6)))
    beanie = Matrix.Translation((0.27, 0.0, 0.0)) @ Matrix.Rotation(math.radians(-70), 4, 'Y')
    it.lathe([(0.0, 0.0), (0.095, 0.0), (0.098, 0.05), (0.09, 0.1), (0.07, 0.15), (0.04, 0.18), (0.0, 0.19)], 'Wool', beanie @ xf((0, 0, -0.03)), seg=16)
    it.cyl(0.1, 0.045, 'Wool', beanie @ xf((0, 0, -0.0)), seg=16, bevel=0.01)
    it.cyl(0.035, 0.035, 'Fur', beanie @ xf((0, 0, 0.165)), seg=10, bevel=0.012)                                          # pompom
    bm = it.bm
    lo = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        v.co.z -= lo
    it.collide((-0.15, -0.14, 0), (0.38, 0.14, 0.3))
    return it.finish()


def gas_stove():
    """Briefcase cartridge stove: painted case, burner with pan supports, knob on the front."""
    it = Item('GasStove')
    it.box((0.28, 0.34, 0.08), 'Paint', xf((0, 0, 0.04)), bevel=0.008, seg=2)
    it.box((0.27, 0.33, 0.006), 'Metal', xf((0, 0, 0.083)), bevel=0.002, seg=1)
    it.box((0.24, 0.12, 0.004), 'Metal', xf((0, -0.1, 0.087)))                                                            # cartridge lid
    it.cyl(0.055, 0.02, 'Metal', xf((0, 0.06, 0.095)), seg=18)
    it.cyl(0.035, 0.012, 'Iron', xf((0, 0.06, 0.11)), seg=14)
    for a in (0, 90, 180, 270):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        it.box((0.07, 0.008, 0.02), 'Iron', xf((0.06 * c, 0.06 + 0.06 * s, 0.1), (0, 0, a)))
    it.cyl(0.018, 0.02, 'Rubber', xf((0.145, 0.06, 0.045), (0, 90, 0)), seg=12)
    it.collide((-0.14, -0.17, 0), (0.15, 0.17, 0.12))
    return it.finish()


def canister():
    """Butane cartridge, standing: domed ends and a nozzle cap."""
    it = Item('GasCanister')
    r, h = 0.034, 0.18
    it.lathe([(0.0, 0.0), (r - 0.006, 0.0), (r, 0.005), (r, h), (r - 0.012, h + 0.012), (0.011, h + 0.016), (0.0, h + 0.016)], 'Canister', Matrix(), seg=18)
    it.cyl(0.012, 0.012, 'Metal', xf((0, 0, h + 0.022)), seg=12)
    it.cyl(r + 0.0005, 0.06, 'Enamel', xf((0, 0, 0.09)), seg=18, cap=False)                                              # printed band
    it.collide((-r, -r, 0), (r, r, h + 0.028))
    return it.finish()


def snow_sill():
    """Drifted snow on a window sill: 0.5 m deep (X) x 0.8 m long (Y), lumpy, thicker against the glass (-X)."""
    it = Item('SnowSill')
    bm = bmesh.new()
    nx, ny = 10, 16
    grid = [[bm.verts.new((-0.25 + 0.5 * i / nx, -0.4 + 0.8 * j / ny, 0.0)) for j in range(ny + 1)] for i in range(nx + 1)]
    top = [[None] * (ny + 1) for _ in range(nx + 1)]
    for i in range(nx + 1):
        for j in range(ny + 1):
            x, y = -0.25 + 0.5 * i / nx, -0.4 + 0.8 * j / ny
            ex = min(i, nx - i) / nx * 2
            ey = min(j, ny - j) / ny * 2
            sm = lambda t: t * t * (3 - 2 * t)
            edge = sm(min(1.0, ex * 2.2)) * sm(min(1.0, ey * 3.0))
            hgt = (0.06 + 0.07 * (0.25 - x) / 0.5) * edge + 0.004 + 0.02 * edge * noise.noise(Vector((x * 6, y * 6, 1.3)))
            top[i][j] = bm.verts.new((x, y, max(0.004, hgt)))
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]))
            bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
    for i in range(nx):                                                   # skirt
        for row in (0, ny):
            a, b = (i, row), (i + 1, row)
            bm.faces.new((grid[a[0]][a[1]], grid[b[0]][b[1]], top[b[0]][b[1]], top[a[0]][a[1]]))
    for j in range(ny):
        for col in (0, nx):
            bm.faces.new((grid[col][j], grid[col][j + 1], top[col][j + 1], top[col][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    it.put(bm, 'Snow')
    it.collide((-0.25, -0.4, 0), (0.25, 0.4, 0.1))
    return it.finish()


# ==================================================================== home decor (Araz's house, Phase 4)
# Wall pieces have their origin on the wall face (back centre) and look into the room along +X.
def sheet(it, w, h, m, M, ny=12, nz=4, folds=4, amp=0.03, thick=0.012, flare=0.4):
    """Hanging cloth in the YZ plane (width along Y, hem at z=0): sine folds along X, deeper at the hem; two skins so it has thickness."""
    bm = bmesh.new()
    grids = []
    for off in (0.0, thick):
        g = []
        for i in range(ny + 1):
            row = []
            for j in range(nz + 1):
                y, z = -w / 2 + w * i / ny, h * j / nz
                fold = amp * math.sin(2 * math.pi * folds * i / ny) * (1 + flare * (1 - z / h))
                row.append(bm.verts.new((fold + off, y, z)))
            g.append(row)
        grids.append(g)
    a, b = grids
    for i in range(ny):
        for j in range(nz):
            bm.faces.new((a[i][j], a[i][j + 1], a[i + 1][j + 1], a[i + 1][j]))            # back skin
            bm.faces.new((b[i][j], b[i + 1][j], b[i + 1][j + 1], b[i][j + 1]))            # front skin
    for i in range(ny):                                                                   # hem and top edges
        bm.faces.new((a[i][0], a[i + 1][0], b[i + 1][0], b[i][0]))
        bm.faces.new((a[i][nz], b[i][nz], b[i + 1][nz], a[i + 1][nz]))
    for j in range(nz):
        bm.faces.new((a[0][j], b[0][j], b[0][j + 1], a[0][j + 1]))
        bm.faces.new((a[ny][j], a[ny][j + 1], b[ny][j + 1], b[ny][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    it.put(bm, m, M)


def curtains():
    """Rod, two brackets and two drawn-back panels for a 1.0 m window; hem at z=0, rod at z=1.5 (window sill is 0.95 high, top 2.2)."""
    it = Item('Curtains')
    L = 1.45
    it.cyl(0.011, 1.7, 'Iron', xf((0.075, 0, L + 0.06), (90, 0, 0)), seg=8)
    for s in (-1, 1):
        it.cyl(0.02, 0.035, 'Iron', xf((0.075, s * 0.86, L + 0.06), (90, 0, 0)), seg=8)       # finials
        it.box((0.075, 0.02, 0.02), 'Iron', xf((0.0375, s * 0.78, L + 0.06)))                 # wall brackets
        sheet(it, 0.5, L, 'Curtain', xf((0.075, s * 0.6, 0.0)), ny=12, nz=4, folds=5 if s > 0 else 4, amp=0.028)
    it.collide((0, -0.88, 0.0), (0.12, 0.88, 0.02))
    return it.finish()


def wall_clock():
    """Round enamel wall clock, brass rim, stopped at ten past four (nobody wound it this winter). Origin: the middle of its back."""
    it = Item('WallClock')
    R_ = 0.15
    it.cyl(R_ + 0.014, 0.045, 'Brass', xf((0.0225, 0, 0), (0, 90, 0)), seg=24, bevel=0.005)
    it.cyl(R_, 0.012, 'Enamel', xf((0.048, 0, 0), (0, 90, 0)), seg=24)
    for k in range(12):
        a = math.radians(k * 30)
        big = k % 3 == 0
        it.box((0.004, 0.008 if big else 0.005, 0.03 if big else 0.018), 'Iron', xf((0.055, math.sin(a) * (R_ - 0.025), math.cos(a) * (R_ - 0.025)), (-k * 30, 0, 0)))
    for ang, ln, wd in ((125, 0.075, 0.012), (60, 0.115, 0.008)):                             # 4:10
        a = math.radians(ang)
        it.box((0.004, wd, ln), 'Iron', xf((0.06, math.sin(a) * ln / 2, math.cos(a) * ln / 2), (-ang, 0, 0)))
    it.cyl(0.012, 0.012, 'Brass', xf((0.064, 0, 0), (0, 90, 0)), seg=10)
    it.collide((0, -0.165, -0.165), (0.05, 0.165, 0.165))
    return it.finish()


def hook_rail():
    """Wooden coat rail with four iron pegs and a scarf; origin on the wall at the rail's centre."""
    it = Item('HookRail')
    it.box((0.025, 0.8, 0.11), 'WoodLight', xf((0.0125, 0, 0)), bevel=0.004)
    for y in (-0.27, -0.09, 0.09, 0.27):
        it.cyl(0.011, 0.075, 'Iron', xf((0.06, y, 0.0), (0, 90, 0)), seg=8)
        it.cyl(0.018, 0.02, 'Iron', xf((0.1, y, 0.0), (0, 90, 0)), seg=8)
    sheet(it, 0.13, 0.62, 'Wool', xf((0.115, 0.09, -0.6)), ny=4, nz=5, folds=1, amp=0.012, thick=0.01, flare=0.3)
    sheet(it, 0.13, 0.4, 'Wool', xf((0.13, 0.12, -0.38)), ny=4, nz=4, folds=1, amp=0.01, thick=0.01, flare=0.3)
    it.collide((0, -0.4, -0.65), (0.13, 0.4, 0.06))
    return it.finish()


def kettle():
    """Blue enamel kettle for the stove top. Spout towards +X."""
    it = Item('Kettle')
    it.lathe([(0.0, 0.0), (0.08, 0.0), (0.09, 0.012), (0.096, 0.08), (0.086, 0.13), (0.05, 0.155), (0.04, 0.162), (0.0, 0.162)], 'EnamelBlue', xf(), seg=20)
    it.lathe([(0.0, 0.16), (0.045, 0.16), (0.04, 0.172), (0.0, 0.178)], 'EnamelBlue', xf(), seg=16)
    it.cyl(0.013, 0.02, 'Iron', xf((0, 0, 0.19)), seg=8)
    it.cyl(0.02, 0.13, 'EnamelBlue', xf((0.115, 0, 0.115), (0, -52, 0)), seg=10, r2=0.011)           # spout
    for s in (-1, 1):                                                                              # bail handle
        it.cyl(0.006, 0.17, 'Iron', xf((0, s * 0.092, 0.17), (0, 0, 0)), seg=6)
    it.box((0.012, 0.19, 0.012), 'Iron', xf((0, 0, 0.255)), bevel=0.004)
    it.collide((-0.1, -0.1, 0), (0.2, 0.1, 0.26))
    return it.finish()


def table_set():
    """Things left on the kitchen table, laid out around the origin (the middle of the table top): tea glass on a saucer, two books, a notebook and a pencil."""
    it = Item('TableSet')
    it.cyl(0.055, 0.008, 'Enamel', xf((0.12, -0.16, 0.004)), seg=16, bevel=0.002)
    it.lathe([(0.0, 0.0), (0.02, 0.0), (0.024, 0.012), (0.028, 0.05), (0.032, 0.085), (0.0305, 0.088), (0.0, 0.088)], 'Glass', xf((0.12, -0.16, 0.008)), seg=14)
    it.cyl(0.027, 0.004, 'Food', xf((0.12, -0.16, 0.08)), seg=14)                                   # a little cold tea
    it.box((0.21, 0.145, 0.03), 'Leather', xf((-0.18, -0.12, 0.015), (0, 0, 12)), bevel=0.003)
    it.box((0.2, 0.135, 0.022), 'Paper', xf((-0.172, -0.12, 0.015), (0, 0, 12)))
    it.box((0.17, 0.12, 0.025), 'Wool', xf((-0.18, -0.12, 0.0425), (0, 0, -9)), bevel=0.003)
    it.box((0.27, 0.19, 0.008), 'Paper', xf((-0.02, 0.17, 0.004), (0, 0, -6)))
    it.box((0.006, 0.19, 0.01), 'Leather', xf((-0.02, 0.17, 0.005), (0, 0, -6)))
    it.cyl(0.004, 0.17, 'WoodLight', xf((0.1, 0.12, 0.012), (0, 90, 25)), seg=6)
    it.collide((-0.3, -0.25, 0), (0.2, 0.3, 0.07))
    return it.finish()


def blanket():
    """Wool blanket thrown over the foot of the bed (long side along Y)."""
    it = Item('Blanket')
    it.blob((0.7, 0.92, 0.1), 'Blanket', xf((0, 0, 0.05)), level=2, amp=0.012, freq=7.0, seed=3, flat_bottom=True)
    it.box((0.7, 0.9, 0.02), 'Blanket', xf((0, 0, 0.01)))
    it.box((0.04, 0.9, 0.012), 'Wool', xf((0.2, 0, 0.101)))                                         # a worn stripe
    it.collide((-0.35, -0.46, 0), (0.35, 0.46, 0.1))
    return it.finish()


def door_mat():
    it = Item('DoorMat')
    it.box((0.7, 0.45, 0.02), 'Coir', xf((0, 0, 0.01)), bevel=0.005)
    for s in (-1, 1):
        it.box((0.62, 0.02, 0.006), 'Leather', xf((0, s * 0.19, 0.022)))
    it.collide((-0.35, -0.225, 0), (0.35, 0.225, 0.025))
    return it.finish()


def frost_pane():
    """Rime on the inside of a 1.0 x 1.25 m window: a frost band along the edges with a ragged inner border, thicker in the corners and at the sill.
    Flat plates in the YZ plane facing +X, origin at the middle of the glass. Opaque (white rime material), so no translucency cost."""
    it = Item('FrostPane')
    W_, H_ = 0.98, 1.23
    n = 0.035
    nx, nz = int(W_ / n), int(H_ / n)
    rng = random.Random(11)
    bm = bmesh.new()
    cache = {}

    def vert(i, j):
        if (i, j) not in cache:
            y = -W_ / 2 + W_ * i / nx
            z = -H_ / 2 + H_ * j / nz
            cache[(i, j)] = bm.verts.new((0.004 + 0.003 * (noise.noise(Vector((y * 20, z * 20, 2.0))) + 1), y + (rng.random() - 0.5) * n * 0.5, z + (rng.random() - 0.5) * n * 0.5))
        return cache[(i, j)]

    for i in range(nx):
        for j in range(nz):
            cy, cz = -W_ / 2 + W_ * (i + 0.5) / nx, -H_ / 2 + H_ * (j + 0.5) / nz
            d_edge = min(W_ / 2 - abs(cy), H_ / 2 - abs(cz))                 # distance to the nearest frame side
            d_corner = math.hypot(W_ / 2 - abs(cy), H_ / 2 - abs(cz))        # distance to the nearest corner
            rag = (noise.noise(Vector((cy * 7, cz * 7, 0.5))) + 1) * 0.5
            reach = 0.05 + 0.07 * rag + max(0.0, 0.28 - d_corner) * 0.5 + (0.1 * rag if cz < -H_ / 2 + 0.25 else 0.0)
            if d_edge < reach and rng.random() > d_edge / (reach + 1e-6) * 0.25:
                bm.faces.new((vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1)))
    it.put(bm, 'Frost')
    it.collide((0, -W_ / 2, -H_ / 2), (0.01, W_ / 2, H_ / 2))
    return it.finish()


# ==================================================================== exterior snow (Araz's house and the first stretch of street)
def drift(name, L, W, H, seed, tail=0.0):
    """Wind-packed snow mound against a wall or the road edge. Long axis X, base centred on the origin, flat underneath.
    Plain 'Snow' slot (MI_I_Snow), placed without collision so it never snags the player."""
    it = Item(name)
    # two overlapping mounds: the taller one hugs the wall side (-Y), a lower skirt spreads out on the open side
    it.blob((L, W * 0.8, H * 0.85), 'Snow', xf((0, W * 0.1, H * 0.425)), level=2, amp=H * 0.2, freq=4.5, seed=seed, flat_bottom=True, cuts=1)
    it.blob((L * 0.6, W * 0.7, H), 'Snow', xf((-L * 0.12, -W * 0.18, H * 0.5)), level=2, amp=H * 0.18, freq=5.0, seed=seed + 3, flat_bottom=True, cuts=1)
    if tail:      # a lower tongue where the wind lets the snow trail off
        it.blob((L * 0.5, W * 0.7, H * 0.45), 'Snow', xf((L * 0.5 + tail, W * 0.1, H * 0.225)), level=2, amp=H * 0.06, freq=4.0, seed=seed + 5, flat_bottom=True, cuts=1)
    it.collide((-L / 2, -W / 2, 0), (L / 2, W / 2, H * 0.8))
    return it.finish()


def snow_drift_long():
    return drift('SnowDriftLong', 2.4, 0.95, 0.5, 2, tail=0.0)


def snow_drift_short():
    return drift('SnowDriftShort', 1.3, 0.8, 0.38, 7)


def snow_bank():
    return drift('SnowBank', 3.4, 1.4, 0.75, 11)


def icicles():
    """A 2 m run of icicles hanging from an eave: origin at the top of the run (z = 0, hanging down), along Y."""
    it = Item('Icicles')
    rng = random.Random(23)
    y = -0.95
    while y < 0.95:
        ln = 0.08 + 0.34 * rng.random() ** 1.6
        r = 0.012 + 0.018 * rng.random()
        it.cyl(r, ln, 'Frost', xf((0.02 * rng.random(), y, -ln / 2), (180, 0, 0)), seg=6, r2=0.002)
        y += 0.07 + 0.09 * rng.random()
    it.box((0.05, 1.96, 0.02), 'Frost', xf((0, 0, -0.01)))                     # the frozen lip along the eave
    it.collide((-0.03, -0.98, -0.4), (0.05, 0.98, 0.0))
    return it.finish()


# ==================================================================== market shutter problem (Phase 5.B)
def crowbar():
    """A 78 cm steel crowbar lying on its side: curved claw at +X, flat chisel end at -X. Origin at the base centre."""
    it = Item('Crowbar')
    r = 0.011
    it.cyl(r, 0.64, 'Metal', xf((-0.02, 0, r), (0, 90, 0)), seg=8)                     # shaft
    R_ = 0.085
    cx, cz = 0.30, r + R_                                                                # centre of the bend (arc turns upwards)
    n = 6
    for k in range(n):
        a = math.radians(5 + k * 13)
        px, pz = cx + R_ * math.sin(a), cz - R_ * math.cos(a)
        it.cyl(r, 0.04, 'Metal', xf((px, 0, pz), (0, 90 - math.degrees(a), 0)), seg=8)
    a = math.radians(5 + (n - 1) * 13 + 8)
    ex, ez = cx + R_ * math.sin(a), cz - R_ * math.cos(a)
    # the claw: a flat blade with a slot, two prongs
    for s in (-1, 1):
        it.box((0.075, 0.011, 0.007), 'Iron', xf((ex + 0.03 * math.cos(a), s * 0.0105, ez + 0.03 * math.sin(a)), (0, -math.degrees(a), 0)), bevel=0.001, seg=1)
    it.box((0.03, 0.03, 0.01), 'Iron', xf((-0.355, 0, 0.012), (0, -8, 0)), bevel=0.002, seg=1)    # flat chisel end
    it.box((0.12, 0.0145, 0.0145), 'Iron', xf((-0.28, 0, r), (0, 0, 0)), bevel=0.002, seg=1)     # worn paint band near the end
    it.collide((-0.38, -0.045, 0.0), (0.42, 0.045, 0.13))      # generous: the bar is thin and has to be aimed at
    return it.finish()


def jack():
    """A squat 20 cm hydraulic bottle jack with its pump lever lying alongside. Origin at the base centre."""
    it = Item('Jack')
    it.box((0.15, 0.11, 0.02), 'Iron', xf((0, 0, 0.01)), bevel=0.004, seg=1)             # base plate
    it.cyl(0.046, 0.125, 'Paint', xf((0, 0, 0.0825)), seg=16, bevel=0.004)               # reservoir
    it.cyl(0.03, 0.06, 'Metal', xf((0, 0, 0.175)), seg=12)                                # ram
    it.cyl(0.037, 0.012, 'Metal', xf((0, 0, 0.211)), seg=12, bevel=0.002)                # saddle
    it.cyl(0.011, 0.03, 'Metal', xf((0, 0.055, 0.05), (90, 0, 0)), seg=8)                 # release screw
    it.cyl(0.018, 0.03, 'Iron', xf((0.038, 0, 0.045), (0, 90, 0)), seg=8)                 # pump socket
    it.cyl(0.0095, 0.34, 'Metal', xf((0.21, 0, 0.055), (0, 90 - 8, 0)), seg=8)            # pump lever
    it.cyl(0.013, 0.07, 'Rubber', xf((0.375, 0, 0.0675), (0, 90 - 8, 0)), seg=8)          # grip
    it.collide((-0.075, -0.055, 0.0), (0.41, 0.055, 0.225))
    return it.finish()


def roller_shutter():
    """Corrugated steel roller shutter, 2.2 m wide, hanging 2.45 m from its pivot (the top centre). The market rolls it up by squashing it
    towards the pivot (the housing is a separate mesh). Front along +X. No collision (ABuzShutter blocks the doorway)."""
    it = Item('RollerShutter')
    W_, H_ = 2.2, 2.45
    n = 41
    h = H_ / n
    for k in range(n):
        it.box((0.02 + 0.006 * (k % 2), W_ - 0.1, h * 0.92), 'Metal', xf((0, 0, -(k + 0.5) * h)))   # alternate slats stand proud: ribbed look
    for s in (-1, 1):
        it.box((0.08, 0.06, H_ + 0.05), 'Iron', xf((0, s * (W_ / 2 + 0.01), -H_ / 2)), bevel=0.004, seg=1)   # guide rails
    it.box((0.055, W_ - 0.04, 0.075), 'Iron', xf((0.012, 0, -H_ + 0.0375)), bevel=0.004, seg=1)             # bottom bar
    it.box((0.03, 0.09, 0.035), 'Iron', xf((0.05, 0.55, -H_ + 0.04)), bevel=0.003, seg=1)                    # lock handle
    return it.finish()


def shutter_ice():
    """The ice crust that welds the shutter to the ground: a thick lump along the bottom bar plus hanging icicles. Same pivot as the shutter."""
    it = Item('ShutterIce')
    W_, H_ = 2.2, 2.45
    rng = random.Random(31)
    x = -W_ / 2 + 0.12
    k = 0
    while x < W_ / 2 - 0.05:
        wid = 0.22 + 0.14 * rng.random()
        ht = 0.14 + 0.17 * rng.random()
        it.blob((0.12 + 0.05 * rng.random(), wid * 1.15, ht), 'Frost', xf((0.04, x + wid / 2, -H_ + ht / 2 - 0.02)), level=1, amp=0.012, freq=6.0, seed=k + 3, flat_bottom=False, cuts=0)
        x += wid * 0.6
        k += 1
    for j in range(14):
        ln = 0.06 + 0.2 * rng.random() ** 1.4
        y = -W_ / 2 + 0.1 + rng.random() * (W_ - 0.2)
        it.cyl(0.014, ln, 'Frost', xf((0.05, y, -H_ + 0.16 - ln / 2), (180, 0, 0)), seg=6, r2=0.003)
    return it.finish()


def shutter_box():
    """The rolled-up shutter's housing above the doorway, 2.35 m wide. Pivot at the shutter's top centre; the box sits above it."""
    it = Item('ShutterBox')
    W_ = 2.2
    it.box((0.3, W_ + 0.18, 0.32), 'Iron', xf((0.09, 0, 0.16)), bevel=0.012, seg=2)
    it.box((0.31, W_ + 0.2, 0.02), 'Metal', xf((0.09, 0, 0.01)), bevel=0.004, seg=1)
    return it.finish()


def fuel_can():
    """A 10-litre steel jerrycan, standing: pressed X ribs on both faces, spout with cap, folded handle. Front along +X."""
    it = Item('FuelCan')
    w, d, h = 0.34, 0.15, 0.40
    it.box((d, w, h), 'Paint', xf((0, 0, h / 2)), bevel=0.014, seg=2)
    it.box((d + 0.004, w - 0.06, 0.02), 'Paint', xf((0, 0, h * 0.5)), bevel=0.004, seg=1)            # waist rib
    for s in (-1, 1):
        for a in (35, -35):
            it.box((0.008, 0.012, 0.36), 'Paint', xf((s * (d / 2 + 0.002), 0, h * 0.5), (a * s, 0, 0)), bevel=0.002, seg=1)   # X rib
    it.cyl(0.026, 0.04, 'Metal', xf((0, -w / 2 + 0.06, h + 0.02)), seg=12)                          # spout
    it.cyl(0.032, 0.025, 'Iron', xf((0, -w / 2 + 0.06, h + 0.048)), seg=12, bevel=0.003)             # cap
    it.box((0.03, 0.14, 0.025), 'Iron', xf((0, 0.04, h + 0.0125)), bevel=0.006, seg=1)               # handle bar
    for yy in (-0.03, 0.11):
        it.box((0.03, 0.02, 0.02), 'Iron', xf((0, yy, h + 0.005)), bevel=0.004, seg=1)
    it.collide((-d / 2, -w / 2, 0), (d / 2, w / 2, h + 0.06))
    return it.finish()


def fuel_tank():
    """The market storeroom's fuel tank: a 1.9 m steel drum lying on two cradles, filler cap on top, a tap with a short pipe on the front end
    (+X) at the height of a jerrycan's mouth. Origin at the floor under the drum's centre."""
    it = Item('FuelTank')
    R_, L_ = 0.45, 1.9
    z0 = 0.2 + R_
    it.cyl(R_, L_, 'Iron', xf((0, 0, z0), (0, 90, 0)), seg=24, bevel=0.01)
    for s in (-1, 1):
        it.cyl(R_ + 0.02, 0.05, 'Metal', xf((s * 0.55, 0, z0), (0, 90, 0)), seg=24)                   # bands
        it.box((0.12, 0.8, 0.2), 'Metal', xf((s * 0.55, 0, 0.1)), bevel=0.01, seg=1)                  # cradles
        it.box((0.12, 0.06, 0.2), 'Metal', xf((s * 0.55, 0.34, 0.1)), bevel=0.005, seg=1)
    it.cyl(0.07, 0.06, 'Metal', xf((-0.3, 0, z0 + R_ + 0.02)), seg=12)                               # filler neck
    it.cyl(0.085, 0.03, 'Iron', xf((-0.3, 0, z0 + R_ + 0.065)), seg=12, bevel=0.004)                  # cap
    it.cyl(0.03, 0.2, 'Metal', xf((L_ / 2 + 0.08, 0, 0.62), (0, 90, 0)), seg=10)                        # outlet pipe
    it.cyl(0.04, 0.06, 'Paint', xf((L_ / 2 + 0.1, 0, 0.62), (0, 90, 0)), seg=10)                       # tap body
    it.box((0.02, 0.14, 0.03), 'Paint', xf((L_ / 2 + 0.1, 0, 0.67)), bevel=0.005, seg=1)              # tap handle
    it.cyl(0.0035, 0.12, 'Metal', xf((0, 0.28, z0 + R_ - 0.02), (0, 0, 0)), seg=6)                     # sight gauge stub
    it.collide((-L_ / 2 - 0.05, -0.5, 0.0), (L_ / 2 + 0.05, 0.5, 0.2 + 2 * R_ + 0.05))
    return it.finish()


def ledger():
    """A credit ledger lying open on the counter, a pencil across it. Origin at the base centre."""
    it = Item('Ledger')
    it.box((0.2, 0.3, 0.012), 'Leather', xf((0, 0, 0.006)), bevel=0.003, seg=1)
    for s in (-1, 1):
        it.box((0.185, 0.14, 0.014), 'Paper', xf((0, s * 0.075, 0.019), (0, s * -3, 0)), bevel=0.002, seg=1)
    it.cyl(0.004, 0.16, 'Bark', xf((0.03, 0.02, 0.034), (0, 90, 20)), seg=6)
    it.collide((-0.1, -0.15, 0), (0.1, 0.15, 0.04))
    return it.finish()


def recorder():
    """The father's portable reel tape recorder (about 28 x 19 x 10 cm): leather-covered case, metal top deck with two reels, a microphone on a lead,
    a carry handle. Front along +X. Origin at the base centre."""
    it = Item('Recorder')
    w, d, h = 0.28, 0.19, 0.09
    it.box((d, w, h), 'Leather', xf((0, 0, h / 2)), bevel=0.01, seg=2)
    it.box((d - 0.02, w - 0.02, 0.008), 'Metal', xf((0, 0, h + 0.002)), bevel=0.002, seg=1)          # top deck
    for s_ in (-1, 1):
        it.cyl(0.05, 0.008, 'Iron', xf((0.0, s_ * 0.075, h + 0.01)), seg=20)                         # reel
        it.cyl(0.014, 0.012, 'Metal', xf((0.0, s_ * 0.075, h + 0.016)), seg=10)                     # hub
        for a in (0, 120, 240):
            it.box((0.07, 0.006, 0.004), 'Metal', xf((0.0, s_ * 0.075, h + 0.012), (0, 0, a)), bevel=0.001, seg=1)
    for k in range(4):
        it.box((0.018, 0.028, 0.012), 'Iron', xf((-0.07, -0.09 + k * 0.06, h + 0.012)), bevel=0.003, seg=1)   # keys
    it.cyl(0.006, 0.17, 'Iron', xf((0, 0, h + 0.06), (90, 0, 0)), seg=6)                              # handle bar
    for s_ in (-1, 1):
        it.cyl(0.004, 0.05, 'Iron', xf((0, s_ * 0.085, h + 0.03)), seg=6)
    it.cyl(0.018, 0.05, 'Metal', xf((0.15, 0.2, 0.025), (0, 0, 0)), seg=12, r2=0.014)                # the microphone, lying beside it
    it.collide((-0.1, -0.15, 0), (0.2, 0.23, h + 0.07))
    return it.finish()


def pickaxe():
    """The father's pickaxe lying on its side: a 90 cm wooden shaft along X, the double-pointed steel head across its +X end (the points curve
    towards -Z-less, i.e. gently down in the lying pose). Origin at the base centre."""
    it = Item('Pickaxe')
    r = 0.017
    it.cyl(r, 0.9, 'WoodLight', xf((-0.02, 0, r + 0.01), (0, 90, 0)), seg=10)                                  # shaft
    it.cyl(r * 1.25, 0.12, 'Leather', xf((-0.40, 0, r + 0.01), (0, 90, 0)), seg=10)                           # worn grip wrap
    hx, hz = 0.43, r + 0.01
    it.box((0.05, 0.07, 0.055), 'Iron', xf((hx, 0, hz)), bevel=0.006, seg=1)                                    # eye of the head
    # two tapering prongs along a shallow arc (radius 0.7 m) that bends down at both ends
    R_, n = 0.7, 8
    span = math.radians(26)
    for s_ in (-1, 1):
        prev = (0.0, 0.0)
        for k in range(1, n + 1):
            th = span * k / n
            cur = (R_ * math.sin(th), R_ * (1 - math.cos(th)))          # (outwards, down)
            t0, t1 = (k - 1) / n, k / n
            r0, r1 = 0.026 * (1 - t0) + 0.004, 0.026 * (1 - t1) + 0.004
            dy, dz = cur[0] - prev[0], -(cur[1] - prev[1])
            L_ = math.hypot(dy, dz)
            ang = math.degrees(math.atan2(-s_ * dy, dz))                # the cylinder's Z axis turned about X to run along the segment
            mid = ((cur[0] + prev[0]) / 2, -(cur[1] + prev[1]) / 2)
            it.cyl(r0, L_ * 1.04, 'Iron', xf((hx, s_ * (0.03 + mid[0]), hz + mid[1]), (ang, 0, 0)), seg=8, r2=r1)
            prev = cur
    it.collide((-0.47, -0.34, 0.0), (0.5, 0.34, 0.09))
    return it.finish()


def fuse(blown=False):
    """A cartridge fuse for the generator's fuse box (2.2 cm x 8 cm, lying along X); blown: the glass body is black with soot. Origin at the base centre."""
    it = Item('FuseBlown' if blown else 'Fuse')
    r = 0.012
    body = 'Bark' if blown else 'Enamel'
    cap = 'Iron' if blown else 'Brass'
    it.cyl(r, 0.05, body, xf((0, 0, r + 0.001), (0, 90, 0)), seg=12)
    for sx in (-1, 1):
        it.cyl(r + 0.0015, 0.016, cap, xf((sx * 0.033, 0, r + 0.001), (0, 90, 0)), seg=12)
    it.collide((-0.045, -0.015, 0.0), (0.045, 0.015, 0.03))
    return it.finish()


def generator_switch():
    """The lever of the generator's main switch (the plate is part of the shed model). Pivot at the origin (the lever's foot), the arm points up (+Z);
    the actor ABuzGenerator rolls it about X. Front along +X."""
    it = Item('GeneratorSwitch')
    it.cyl(0.024, 0.03, 'Metal', xf((0.015, 0, 0), (0, 90, 0)), seg=12)
    it.box((0.025, 0.03, 0.22), 'Paint', xf((0.03, 0, 0.11)), bevel=0.008, seg=1)
    it.cyl(0.024, 0.05, 'Rubber', xf((0.03, 0, 0.245)), seg=10)
    it.collide((0.0, -0.03, -0.02), (0.06, 0.03, 0.28))
    return it.finish()


def battery():
    """A 12 V lead-acid vehicle battery (24 x 17 x 19 cm), terminals up, carry strap on top. Front along +X. Origin at the base centre."""
    it = Item('Battery')
    w, d, h = 0.24, 0.17, 0.17
    it.box((w, d, h), 'Rubber', xf((0, 0, h / 2)), bevel=0.008, seg=1)
    it.box((w - 0.02, d - 0.02, 0.03), 'Iron', xf((0, 0, h + 0.012)), bevel=0.004, seg=1)             # the lid
    for sy in (-1, 1):
        it.cyl(0.016, 0.03, 'Metal', xf((w / 2 - 0.04, sy * 0.055, h + 0.04)), seg=10)               # terminals
    for k in range(3):
        it.cyl(0.011, 0.014, 'Label', xf((-0.07 + k * 0.05, 0, h + 0.035)), seg=8)                   # filler caps
    it.box((0.012, 0.08, 0.05), 'Iron', xf((0, 0, h + 0.07)), bevel=0.003, seg=1)                     # strap handle
    for sx in (-1, 1):
        it.box((0.012, 0.012, 0.05), 'Iron', xf((sx * 0.045, -0.04, h + 0.05)), bevel=0.002, seg=1)
        it.box((0.012, 0.012, 0.05), 'Iron', xf((sx * 0.045, 0.04, h + 0.05)), bevel=0.002, seg=1)
    it.collide((-w / 2, -d / 2, 0), (w / 2, d / 2, h + 0.1))
    return it.finish()


def charger():
    """A bench battery charger (34 x 22 x 15 cm): blue enamel housing, a dial, an indicator window and two cables with clamps. The battery stands
    on its pad on top (ABuzCharger shows it). Front along +X. Origin at the base centre."""
    it = Item('Charger')
    it.box((0.34, 0.22, 0.14), 'EnamelBlue', xf((0, 0, 0.07)), bevel=0.01, seg=2)
    it.box((0.36, 0.24, 0.02), 'Iron', xf((0, 0, 0.01)), bevel=0.004, seg=1)                          # base plate
    it.box((0.27, 0.19, 0.012), 'Iron', xf((0, 0, 0.146)), bevel=0.003, seg=1)                          # battery pad
    it.cyl(0.03, 0.02, 'Iron', xf((0.171, -0.05, 0.085), (0, 90, 0)), seg=14)                          # dial
    it.box((0.012, 0.07, 0.025), 'Light', xf((0.173, 0.05, 0.1)), bevel=0.002, seg=1)                  # indicator window
    for sy in (-1, 1):
        it.cyl(0.009, 0.15, 'Rubber', xf((0.0, sy * 0.13, 0.045), (90, 0, 0)), seg=6)                  # the cables
        it.box((0.045, 0.025, 0.02), 'Metal', xf((0.0, sy * 0.21, 0.04)), bevel=0.003, seg=1)           # the clamps
    it.collide((-0.18, -0.12, 0.0), (0.18, 0.12, 0.16))
    return it.finish()


def first_aid():
    """A white first-aid case with a red cross and a handle (25 x 17 x 9 cm). Front along +X. Origin at the base centre."""
    it = Item('FirstAid')
    it.box((0.17, 0.25, 0.09), 'Enamel', xf((0, 0, 0.045)), bevel=0.01, seg=2)
    it.box((0.003, 0.03, 0.07), 'Label', xf((0.0875, 0.0, 0.05)), bevel=0.001, seg=1)                  # the cross, front face
    it.box((0.003, 0.07, 0.03), 'Label', xf((0.0875, 0.0, 0.05)), bevel=0.001, seg=1)
    it.box((0.17, 0.03, 0.004), 'Label', xf((0, 0.0, 0.0915)), bevel=0.001, seg=1)                     # the cross on the lid
    it.box((0.03, 0.17, 0.004), 'Label', xf((0, 0.0, 0.0915)), bevel=0.001, seg=1)
    it.box((0.012, 0.08, 0.02), 'Iron', xf((0, 0, 0.1)), bevel=0.003, seg=1)                           # handle
    it.collide((-0.09, -0.13, 0.0), (0.09, 0.13, 0.11))
    return it.finish()


def clipboard():
    """A clipboard with a sheet of names (23 x 32 cm, lying flat): board, steel clip, paper with ruled lines. Front along +X. Origin at the base centre."""
    it = Item('Clipboard')
    it.box((0.32, 0.23, 0.012), 'WoodLight', xf((0, 0, 0.006)), bevel=0.002, seg=1)
    it.box((0.29, 0.2, 0.004), 'Paper', xf((-0.005, 0, 0.014)), bevel=0.0005, seg=1)
    for k in range(7):
        it.box((0.012, 0.16, 0.0015), 'Iron', xf((-0.09 + k * 0.03, 0, 0.0165)), bevel=0.0003, seg=1)  # the written lines
    it.box((0.04, 0.09, 0.012), 'Metal', xf((0.15, 0, 0.018)), bevel=0.002, seg=1)                     # clip
    it.collide((-0.16, -0.115, 0.0), (0.16, 0.115, 0.03))
    return it.finish()


def _blade_plate(it):
    """The ice-breaker plate common to the body and the finished blade: a thick steel plate 90 x 30 cm bent into a shallow curve, a bevelled cutting edge
    along -X and two mounting lugs with pin holes at the back (+X). Lying flat, origin at the base centre."""
    n = 7
    for k in range(n):
        t = (k + 0.5) / n - 0.5                                     # -0.5 .. 0.5 along the width
        y = t * 0.9
        x_off = 0.07 * (2 * t) ** 2                                  # the curve: the ends sweep back
        it.box((0.30, 0.9 / n * 1.06, 0.045), 'Iron', xf((x_off, y, 0.03), (0, 0, -math.degrees(math.atan(0.07 * 4 * t / 0.9)))), bevel=0.004, seg=1)
        it.box((0.05, 0.9 / n * 1.06, 0.02), 'Metal', xf((x_off - 0.16, y, 0.016), (0, 0, -math.degrees(math.atan(0.07 * 4 * t / 0.9)))), bevel=0.002, seg=1)   # the edge
    for sy in (-1, 1):
        it.box((0.1, 0.03, 0.1), 'Iron', xf((0.2 + 0.07 * 0.25, sy * 0.12, 0.085)), bevel=0.004, seg=1)                                              # lug
        it.cyl(0.026, 0.035, 'Metal', xf((0.2 + 0.07 * 0.25, sy * 0.12, 0.11), (90, 0, 0)), seg=10)                                                 # the pin boss


def blade_body():
    """The blade without its pin: plate and lugs only."""
    it = Item('BladeBody')
    _blade_plate(it)
    it.collide((-0.2, -0.46, 0.0), (0.32, 0.46, 0.14))
    return it.finish()


def blade_pin():
    """The thick connecting pin: a shaft with a head and a cotter hole, lying along Y (the blade's lugs take it across)."""
    it = Item('BladePin')
    it.cyl(0.018, 0.26, 'Metal', xf((0, 0, 0.02), (90, 0, 0)), seg=12)
    it.cyl(0.03, 0.03, 'Metal', xf((0, 0.145, 0.02), (90, 0, 0)), seg=12)
    it.cyl(0.006, 0.05, 'Iron', xf((0, -0.1, 0.02), (0, 0, 0)), seg=6)
    it.collide((-0.035, -0.16, 0.0), (0.035, 0.17, 0.05))
    return it.finish()


def ice_blade():
    """The finished blade: plate, lugs, the pin through them and a mounting beam that runs back to the tractor (+X). Lying flat, origin at the base centre."""
    it = Item('IceBlade')
    _blade_plate(it)
    it.cyl(0.018, 0.30, 'Metal', xf((0.2 + 0.07 * 0.25, 0, 0.11), (90, 0, 0)), seg=12)
    it.box((0.55, 0.14, 0.07), 'Iron', xf((0.45, 0, 0.1)), bevel=0.006, seg=1)
    it.collide((-0.2, -0.46, 0.0), (0.75, 0.46, 0.16))
    return it.finish()


scene()
for fn in (stove, wood, lighter, canned_food, can_open, coat, pants, gloves, hat_boots, gas_stove, canister, snow_sill,
           curtains, wall_clock, hook_rail, kettle, table_set, blanket, door_mat, frost_pane,
           snow_drift_long, snow_drift_short, snow_bank, icicles,
           crowbar, jack, roller_shutter, shutter_ice, shutter_box, fuel_can, fuel_tank, ledger, recorder, pickaxe, fuse, generator_switch, lambda: fuse(True), battery, charger, first_aid, clipboard, blade_body, blade_pin, ice_blade):
    fn()
cup('Cup')
cup('CupSnow', 'Snow')
cup('CupWater', 'Water')
# lay them out in a row for a look
x = 0.0
for o in sorted((o for o in bpy.context.scene.objects if o.name.startswith('SM_Item_')), key=lambda o: o.name):
    o.location.x = x
    x += max(o.dimensions.x, 0.2) + 0.25
for o in bpy.context.scene.objects:
    if o.name.startswith('UCX_'):
        o.hide_set(True)
print('items exported to', OUT)
