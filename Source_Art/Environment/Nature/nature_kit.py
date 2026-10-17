"""Procedural nature kit (runs inside Blender): spruce, bare plane trees, boulders and cliff chunks. Metres; origin at the base."""
import bpy, bmesh, math, os, random
from mathutils import Vector, noise, Matrix

OUT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Nature\FBX"
os.makedirs(OUT, exist_ok=True)
SLOTS = ['Needles', 'Bark', 'Rock']
COL = {'Needles': (0.06, 0.18, 0.09), 'Bark': (0.20, 0.13, 0.09), 'Rock': (0.35, 0.34, 0.33)}


def mat(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = COL[name] + (1,)
    m.diffuse_color = COL[name] + (1,)
    return m


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me)


def to_object(bm, name, slot_index_default=0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for s in SLOTS:
        me.materials.append(mat(s))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def uv_box(ob, size=1.0):
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.cube_project(cube_size=size)
    bpy.ops.object.mode_set(mode='OBJECT')


def trunk(bm, r0, r1, z0, z1, seg=8, mi=1, bend=(0, 0), top=None):
    ring0, ring1 = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        ring0.append(bm.verts.new((math.cos(a) * r0, math.sin(a) * r0, z0)))
        ring1.append(bm.verts.new((math.cos(a) * r1 + bend[0], math.sin(a) * r1 + bend[1], z1)))
    for i in range(seg):
        j = (i + 1) % seg
        f = bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
        f.material_index = mi
    return ring1


def spruce(name, height, tiers, width, seed, droop=0.35, spikes=14):
    rng = random.Random(seed)
    bm = bmesh.new()
    trunk(bm, 0.28 * width / 3, 0.07, 0.0, height * 0.97, 8, 1)
    z_top = height
    base_z = height * 0.16
    for t in range(tiers):
        k = t / max(tiers - 1, 1)
        zb = z_top - (z_top - base_z) * (k ** 0.92) - 0.5
        R = (0.35 + (width * 0.5) * (0.12 + 0.88 * k ** 0.85)) * rng.uniform(0.92, 1.08)
        hh = (z_top - base_z) / tiers * 1.8 + 0.4
        apex = bm.verts.new((0, 0, zb + hh))
        under = bm.verts.new((0, 0, zb + 0.25))
        ring = []
        rot = rng.uniform(0, 6.28)
        for i in range(spikes * 2):
            a = rot + 2 * math.pi * i / (spikes * 2)
            rr = R * (1.0 if i % 2 == 0 else 0.62) * rng.uniform(0.85, 1.12)
            zz = zb - (droop * R * (0.9 if i % 2 == 0 else 0.55)) * rng.uniform(0.8, 1.2)
            ring.append(bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, zz)))
        n = len(ring)
        for i in range(n):
            j = (i + 1) % n
            f = bm.faces.new((apex, ring[j], ring[i]))
            f.material_index = 0
            f2 = bm.faces.new((under, ring[i], ring[j]))
            f2.material_index = 0
    return bm


def bare_tree(name, height, seed, spread=1.0):
    """Branching trunk: each limb is a tapered prism; leafless, so winter snow can sit on the limbs."""
    rng = random.Random(seed)
    bm = bmesh.new()

    def limb(p0, d, length, r0, depth):
        d = d.normalized()
        p1 = p0 + d * length
        r1 = r0 * 0.62
        # build a prism between p0 and p1
        up = Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((1, 0, 0))
        side = d.cross(up).normalized()
        fwd = d.cross(side).normalized()
        seg = 6
        a0, a1 = [], []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            off = side * math.cos(a) + fwd * math.sin(a)
            a0.append(bm.verts.new(p0 + off * r0))
            a1.append(bm.verts.new(p1 + off * r1))
        for i in range(seg):
            j = (i + 1) % seg
            f = bm.faces.new((a0[i], a0[j], a1[j], a1[i]))
            f.material_index = 1
        if depth <= 0 or length < 0.5:
            return
        n = 2 if depth > 1 else 3
        for k in range(n):
            ang = rng.uniform(0, 2 * math.pi)
            tilt = rng.uniform(0.35, 0.8) * spread
            nd = d * math.cos(tilt) + (side * math.cos(ang) + fwd * math.sin(ang)) * math.sin(tilt)
            nd.z += rng.uniform(0.05, 0.25)
            limb(p1, nd, length * rng.uniform(0.62, 0.78), r1, depth - 1)
        limb(p1, d + Vector((rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.2)), length * 0.72, r1, depth - 1) if depth > 2 else None

    limb(Vector((0, 0, 0)), Vector((rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), 1)), height * 0.34, 0.34, 4)
    return bm


def rock(name, size, seed, squash=0.6, sharp=0.5, subdiv=4):
    rng = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    off = Vector((rng.uniform(-50, 50), rng.uniform(-50, 50), rng.uniform(-50, 50)))
    for v in bm.verts:
        p = v.co.copy()
        n1 = noise.noise(p * 1.3 + off)
        n2 = noise.noise(p * 3.1 + off * 1.7)
        ridged = 1.0 - abs(noise.noise(p * 2.2 + off * 0.5))
        r = 1.0 + 0.32 * n1 + 0.12 * n2 + sharp * 0.22 * ridged
        p = p * r
        p.z *= squash
        # flatten the underside so it sits on the ground
        if p.z < -0.35 * squash:
            p.z = -0.35 * squash + (p.z + 0.35 * squash) * 0.1
        v.co = p * size
    for f in bm.faces:
        f.material_index = 2
        f.smooth = False
    min_z = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        v.co.z -= min_z - 0.0
        v.co.z -= 0.15 * size
    return bm


def export(ob_main, collisions, name):
    objs = [ob_main] + collisions
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = ob_main
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + '.fbx'), use_selection=True, apply_scale_options="FBX_SCALE_ALL",
                             object_types={'MESH'}, mesh_smooth_type='FACE', add_leaf_bones=False)


def ucx_box(name, base, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    res = bmesh.ops.create_cube(bm, size=1.0)
    for p in res['verts']:
        p.co = (x0 + (p.co.x + .5) * (x1 - x0), y0 + (p.co.y + .5) * (y1 - y0), z0 + (p.co.z + .5) * (z1 - z0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('UCX_%s_01' % base)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat('Rock'))
    o = bpy.data.objects.new('UCX_%s_01' % base, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def ucx_hull(base, ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    res = bmesh.ops.convex_hull(bm, input=bm.verts)
    unused = res['geom_unused'] + res['geom_interior']
    bmesh.ops.delete(bm, geom=[g for g in unused if isinstance(g, bmesh.types.BMVert)], context='VERTS')
    me = bpy.data.meshes.new('UCX_%s_01' % base)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat('Rock'))
    o = bpy.data.objects.new('UCX_%s_01' % base, me)
    bpy.context.scene.collection.objects.link(o)
    return o


clear()
SPR = [('SM_N_Spruce_A', 13.0, 10, 5.0, 1), ('SM_N_Spruce_B', 9.5, 8, 5.8, 2), ('SM_N_Spruce_C', 17.0, 12, 5.4, 3), ('SM_N_Spruce_D', 6.0, 6, 3.4, 4),
       ('SM_N_Spruce_E', 11.0, 9, 4.2, 5)]
for name, h, tiers, w, seed in SPR:
    bm = spruce(name, h, tiers, w, seed)
    ob = to_object(bm, name)
    uv_box(ob)
    col = ucx_box(name, name, -0.25, 0.25, -0.25, 0.25, 0.0, h * 0.5)
    export(ob, [col], name)
BARE = [('SM_N_Plane_A', 12.0, 11, 1.0), ('SM_N_Plane_B', 9.0, 12, 1.15), ('SM_N_Plane_C', 14.0, 13, 0.9)]
for name, h, seed, sp in BARE:
    bm = bare_tree(name, h, seed, sp)
    ob = to_object(bm, name)
    uv_box(ob)
    col = ucx_box(name, name, -0.3, 0.3, -0.3, 0.3, 0.0, 3.5)
    export(ob, [col], name)
ROCKS = [('SM_N_Boulder_A', 1.3, 21, 0.62, 0.45), ('SM_N_Boulder_B', 1.8, 22, 0.55, 0.6), ('SM_N_Boulder_C', 2.4, 23, 0.7, 0.35),
         ('SM_N_Boulder_D', 0.8, 24, 0.7, 0.5), ('SM_N_Cliff_A', 7.0, 31, 0.9, 0.8), ('SM_N_Cliff_B', 10.0, 32, 1.1, 0.9)]
for name, size, seed, sq, sh in ROCKS:
    bm = rock(name, size, seed, sq, sh, 4 if size < 5 else 5)
    ob = to_object(bm, name)
    uv_box(ob)
    col = ucx_hull(name, ob)
    export(ob, [col], name)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(OUT), 'Nature.blend'))
print('nature kit done')
