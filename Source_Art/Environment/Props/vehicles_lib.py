"""Vehicle modelling toolkit (runs inside Blender, metres, origin at the base centre, front along +X, wheels touch z=0).
Bodies are lofted from cross-sections along X (rounded lower corners, tumblehome, crowned roof), wheel arches are boolean-cut,
glass and door panels are inset into the shell, details are separate bmesh parts. Material slots map to MI_S_* in import_props.py."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

OUT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Props\FBX"
os.makedirs(OUT, exist_ok=True)
SL = ['Paint', 'Glass', 'Metal', 'Rubber', 'Wood', 'Stone', 'Concrete', 'Light', 'Plaster', 'Chrome', 'TailRed', 'Interior', 'Amber']
COL = {'Paint': (0.45, 0.2, 0.15), 'Glass': (0.04, 0.06, 0.08), 'Metal': (0.5, 0.5, 0.52), 'Rubber': (0.03, 0.03, 0.03), 'Wood': (0.38, 0.26, 0.16),
       'Stone': (0.45, 0.43, 0.4), 'Concrete': (0.55, 0.55, 0.53), 'Light': (0.9, 0.85, 0.6), 'Plaster': (0.8, 0.77, 0.7), 'Chrome': (0.8, 0.8, 0.82),
       'TailRed': (0.55, 0.05, 0.04), 'Interior': (0.07, 0.07, 0.08), 'Amber': (0.8, 0.45, 0.08)}
SI = {n: i for i, n in enumerate(SL)}


def mat(n):
    m = bpy.data.materials.get('V_' + n) or bpy.data.materials.new('V_' + n)
    m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = COL[n] + (1,)
    m.diffuse_color = COL[n] + (1,)
    return m


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me)


def xf(loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    return (Matrix.Translation(Vector(loc)) @ Matrix.Rotation(math.radians(rot[2]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 4, 'Y')
            @ Matrix.Rotation(math.radians(rot[0]), 4, 'X') @ Matrix.Diagonal(Vector(tuple(scale) + (1,))))


class Car:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.cols = []

    # ------------------------------------------------------------------ parts merged into the car
    def part(self, bm, m, M=None, per_face=None):
        if M is not None:
            bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        for f in bm.faces:
            f.material_index = SI[per_face(f) if per_face else m]
        me = bpy.data.meshes.new('_p')
        bm.to_mesh(me)
        bm.free()
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)

    def box(self, x0, x1, y0, y1, z0, z1, m, bevel=0.0, seg=2):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = Vector((x0 + (v.co.x + .5) * (x1 - x0), y0 + (v.co.y + .5) * (y1 - y0), z0 + (v.co.z + .5) * (z1 - z0)))
        if bevel > 0:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, (x1 - x0) / 2.2, (y1 - y0) / 2.2, (z1 - z0) / 2.2), segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)
        self.part(bm, m)

    def cyl(self, axis, c, r, h, m, seg=12, r2=None, bevel=0.0, cap=True):
        """Cylinder/cone centred on c along axis 'x', 'y' or 'z' (r2 = radius at the +axis end)."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=cap, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
        if bevel > 0:
            rim = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6]
            bmesh.ops.bevel(bm, geom=rim, offset=bevel, segments=2, profile=0.5, affect='EDGES', clamp_overlap=True)
        rot = {'z': (0, 0, 0), 'y': (-90, 0, 0), 'x': (0, 90, 0)}[axis]
        self.part(bm, m, xf(c, rot))

    def lathe(self, prof, c, axis, m, seg=20, closed=False, per_face=None, arc=None):
        """Spin a (radius, offset-along-axis) profile; closed=True joins last to first (a tyre's tube); arc=(a0, a1) degrees spins only part of a turn."""
        bm = bmesh.new()
        rings = []
        full = arc is None
        angs = [2 * math.pi * i / seg for i in range(seg)] if full else [math.radians(arc[0] + (arc[1] - arc[0]) * i / seg) for i in range(seg + 1)]
        for (r, z) in prof:
            rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for a in angs] if r > 1e-6 else [bm.verts.new((0, 0, z))])
        pairs = list(zip(rings[:-1], rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
        n = len(angs)
        for a, b in pairs:
            for i in range(n if full else n - 1):
                j = (i + 1) % n
                if len(a) == 1 and len(b) == 1:
                    continue
                if len(a) == 1:
                    bm.faces.new((a[0], b[i], b[j]))
                elif len(b) == 1:
                    bm.faces.new((a[i], b[0], a[j]))
                else:
                    bm.faces.new((a[i], b[i], b[j], a[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        rot = {'z': (0, 0, 0), 'y': (-90, 0, 0), 'x': (0, 90, 0)}[axis]
        self.part(bm, m, xf(c, rot), per_face)

    # ------------------------------------------------------------------ lofted body
    def loft(self, stations, fn, m='Paint'):
        """stations: x values; fn(x) -> ring of (y, z) points (same count at each x)."""
        bm = bmesh.new()
        rings = []
        for x in stations:
            rings.append([bm.verts.new((x, y, z)) for (y, z) in fn(x)])
        n = len(rings[0])
        for a, b in zip(rings[:-1], rings[1:]):
            for i in range(n):
                j = (i + 1) % n
                try:
                    bm.faces.new((a[i], a[j], b[j], b[i]))
                except ValueError:
                    pass
        for ring in (rings[0], rings[-1][::-1]):
            try:
                bm.faces.new(ring)
            except ValueError:
                pass
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return bm

    def adopt(self, bm, m='Paint'):
        for f in bm.faces:
            f.material_index = SI[m]
        me = bpy.data.meshes.new('_p')
        bm.to_mesh(me)
        bm.free()
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)

    # ------------------------------------------------------------------ editing the shell
    def cut(self, cutter_bm):
        """Boolean difference of the whole car so far with cutter_bm (its faces keep their material index: arch interiors)."""
        me = bpy.data.meshes.new('_a')
        self.bm.to_mesh(me)
        for s in SL:
            me.materials.append(mat(s))
        a = bpy.data.objects.new('_a', me)
        mc = bpy.data.meshes.new('_c')
        cutter_bm.to_mesh(mc)
        cutter_bm.free()
        for s in SL:
            mc.materials.append(mat(s))
        c = bpy.data.objects.new('_c', mc)
        bpy.context.scene.collection.objects.link(a)
        bpy.context.scene.collection.objects.link(c)
        md = a.modifiers.new('b', 'BOOLEAN')
        md.operation = 'DIFFERENCE'
        md.object = c
        md.solver = 'EXACT'
        dg = bpy.context.evaluated_depsgraph_get()
        m2 = bpy.data.meshes.new_from_object(a.evaluated_get(dg))
        self.bm.free()
        self.bm = bmesh.new()
        self.bm.from_mesh(m2)
        bpy.data.objects.remove(a, do_unlink=True)
        bpy.data.objects.remove(c, do_unlink=True)
        bpy.data.meshes.remove(me)
        bpy.data.meshes.remove(mc)
        bpy.data.meshes.remove(m2)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)

    def inset_glass(self, select, thickness=0.03, depth=-0.012, m='Glass'):
        """Insets the faces chosen by select(face, centre) as one region and turns the inner faces into glass (or another slot)."""
        faces = [f for f in self.bm.faces if f.material_index == SI['Paint'] and select(f, f.calc_center_median())]
        if not faces:
            return 0
        bmesh.ops.inset_region(self.bm, faces=faces, use_boundary=True, use_even_offset=True, thickness=thickness, depth=depth)
        for f in faces:          # the original faces become the inner (inset) region; the new rim faces stay paint
            f.material_index = SI[m]
        return len(faces)

    def finish(self, collide):
        bm = self.bm
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for f in bm.faces:
            f.smooth = True
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(40):
                e.smooth = False
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        for s in SL:
            me.materials.append(mat(s))
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.cube_project(cube_size=1.5)
        bpy.ops.object.mode_set(mode='OBJECT')
        objs = [ob]
        for i, c in enumerate(collide, 1):
            cb = bmesh.new()
            v = bmesh.ops.create_cube(cb, size=1.0)['verts']
            for p in v:
                p.co = (c[0] + (p.co.x + .5) * (c[1] - c[0]), c[2] + (p.co.y + .5) * (c[3] - c[2]), c[4] + (p.co.z + .5) * (c[5] - c[4]))
            bmesh.ops.recalc_face_normals(cb, faces=cb.faces)
            m2 = bpy.data.meshes.new('UCX_%s_%02d' % (self.name, i))
            cb.to_mesh(m2)
            cb.free()
            m2.materials.append(mat('Stone'))
            o2 = bpy.data.objects.new('UCX_%s_%02d' % (self.name, i), m2)
            bpy.context.scene.collection.objects.link(o2)
            objs.append(o2)
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, self.name + '.fbx'), use_selection=True, apply_scale_options='FBX_SCALE_ALL',
                                 object_types={'MESH'}, mesh_smooth_type='EDGE', add_leaf_bones=False)
        d = ob.dimensions
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        print('%-20s %.2f x %.2f x %.2f m  %5d tris' % (self.name, d.x, d.y, d.z, tris))
        return ob


# ====================================================================== shared shapes
def interp(keys, x):
    """Linear interpolation over [(x, v0, v1, ...)] sorted by x."""
    if x <= keys[0][0]:
        return keys[0][1:]
    for a, b in zip(keys[:-1], keys[1:]):
        if x <= b[0]:
            t = (x - a[0]) / max(b[0] - a[0], 1e-9)
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return keys[-1][1:]


def section(z0, belt, top, wb, wt, crown, rl=0.07, rt=0.09):
    """Closed cross-section ring (y, z): flat underside, rounded lower corner, slightly bulged flank up to the belt, tumblehome to the
    roof edge, rounded roof corner and a crowned top. 24 points, same layout at every station so lofting stays clean."""
    belt = min(belt, top - 0.07)
    rl = min(rl, wb * 0.8, max(belt - z0, 0.05) * 0.6)
    rt = min(rt, max(top - belt, 0.06) * 0.7, wt * 0.8)
    h = [(0.0, z0), (wb - rl, z0)]
    for ang in (-60, -30, 0):
        a = math.radians(ang)
        h.append((wb - rl + rl * math.cos(a), z0 + rl + rl * math.sin(a)))
    h.append((wb * 1.006, (z0 + rl + belt) / 2))
    h.append((wb, belt))
    h.append(((wb + wt) / 2, (belt + top - rt) / 2))
    h.append((wt, top - rt))
    a = math.radians(45)
    h.append((wt - rt + rt * math.cos(a), top - rt + rt * math.sin(a)))
    h.append((wt - rt, top))
    h.append(((wt - rt) * 0.5, top + crown * 0.8))
    h.append((0.0, top + crown))
    return h + [(-y, z) for (y, z) in h[-2:0:-1]]


def wheel(car, x, y, r, w, side, tread=False, lugs=4, rim_r=None, seg=16):
    """Tyre (rounded section), steel wheel with dished disc, hub cap and lug nuts. side=+1 outer face towards +Y."""
    rim_r = rim_r or r * 0.62
    hw = w / 2
    prof = [(rim_r * 0.98, -hw * 0.92), (rim_r + (r - rim_r) * 0.4, -hw), (r - (r - rim_r) * 0.18, -hw * 0.8), (r, -hw * 0.3),
            (r, hw * 0.3), (r - (r - rim_r) * 0.18, hw * 0.8), (rim_r + (r - rim_r) * 0.4, hw), (rim_r * 0.98, hw * 0.92)]
    car.lathe(prof, (x, y, r), 'y', 'Rubber', seg=seg, closed=True)
    if tread:    # chevron lugs for tractor tyres
        n = 18
        for k in range(n):
            a = 2 * math.pi * k / n
            for s in (-1, 1):
                bm = bmesh.new()
                bmesh.ops.create_cube(bm, size=1.0)
                bmesh.ops.scale(bm, vec=Vector((0.07 * r, w * 0.46, 0.09 * r)), verts=bm.verts)
                M = xf((x, y + s * w * 0.24, r)) @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Translation(Vector((0, 0, r * 1.0))) @ Matrix.Rotation(s * math.radians(24), 4, 'Z')
                car.part(bm, 'Rubber', M)
    face = y + side * (hw * 0.55)
    # steel disc with a dish, hub cap and lug nuts
    car.lathe([(0.0, side * hw * 0.35), (rim_r * 0.3, side * hw * 0.42), (rim_r * 0.34, side * hw * 0.3), (rim_r * 0.8, side * hw * 0.5), (rim_r * 0.99, side * hw * 0.58), (rim_r * 0.99, -side * hw * 0.5)],
              (x, y, r), 'y', 'Metal', seg=seg)
    car.cyl('y', (x, y + side * hw * 0.52, r), rim_r * 0.24, hw * 0.28, 'Chrome', seg=12)
    for k in range(lugs):
        a = 2 * math.pi * k / lugs
        car.cyl('y', (x + math.cos(a) * rim_r * 0.48, y + side * hw * 0.5, r + math.sin(a) * rim_r * 0.48), rim_r * 0.07, hw * 0.2, 'Chrome', seg=5)


def arch_cutters(xs, ys, r, depth, lip=0.06, bm=None):
    """Cylinders along Y (one per wheel) that carve the wheel arches; their faces become the dark arch interior."""
    bm = bm or bmesh.new()
    for x in xs:
        for y in ys:
            b2 = bmesh.new()
            bmesh.ops.create_cone(b2, cap_ends=True, segments=20, radius1=r + lip, radius2=r + lip, depth=depth)
            M = xf((x, y, r + 0.005), (-90, 0, 0))
            bmesh.ops.transform(b2, matrix=M, verts=b2.verts)
            for f in b2.faces:
                f.material_index = SI['Rubber']
            me = bpy.data.meshes.new('_x')
            b2.to_mesh(me)
            b2.free()
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
    return bm


def box_cutter(x0, x1, y0, y1, z0, z1, m='Rubber', bm=None):
    """A box to subtract from the shell (its faces keep slot m: the inside of a pickup bed, say)."""
    bm = bm or bmesh.new()
    b2 = bmesh.new()
    bmesh.ops.create_cube(b2, size=1.0)
    for v in b2.verts:
        v.co = Vector((x0 + (v.co.x + .5) * (x1 - x0), y0 + (v.co.y + .5) * (y1 - y0), z0 + (v.co.z + .5) * (z1 - z0)))
    for f in b2.faces:
        f.material_index = SI[m]
    me = bpy.data.meshes.new('_x')
    b2.to_mesh(me)
    b2.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    return bm
