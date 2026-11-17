"""Road ice barrier (runs inside Blender): a heap of broken ice blocks with a snow mound, sized to fill a 16 m rock gap.
Writes FBX/SM_IceBarrier_Road.fbx (slots Ice, Snow; UCX hulls for collision). Local frame: width along X (21 m), depth along Y (9 m),
base at z = 0 (sunk 0.5 m into the road), top about 5 m. Run with exec(open(path).read()) in the Blender MCP.
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix

OUT = os.path.join(r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Barriers", "FBX")
os.makedirs(OUT, exist_ok=True)
R = random.Random(11)

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for m_ in list(bpy.data.meshes):
    bpy.data.meshes.remove(m_)


def mat(name, base, rough):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    n = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
    if n:
        n.inputs['Base Color'].default_value = base
        n.inputs['Roughness'].default_value = rough
    return m


M_ICE = mat('Ice', (0.55, 0.78, 0.92, 1), 0.12)
M_SNOW = mat('Snow', (0.93, 0.95, 0.98, 1), 0.85)

W_HALF, D_HALF = 10.5, 4.5


def env(x):
    """Collision-hull height at x (matches the UCX boxes below); visuals stay above it."""
    ax = abs(x)
    return 3.5 if ax < 4.5 else (2.8 if ax < 9.1 else 2.4)


bm = bmesh.new()
# faceted mound: the solid body of the heap
bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
for v in bm.verts:
    v.co.x *= W_HALF + 0.9
    v.co.y *= D_HALF + 0.5
    v.co.z = max(v.co.z, -0.12) * 1.0
    v.co.z = v.co.z * (env(v.co.x) + 0.6) if v.co.z > 0 else -0.5
    j = 0.45 if v.co.z > 0 else 0
    v.co += Vector((R.uniform(-j, j), R.uniform(-j, j) * 0.6, R.uniform(-j, j) * 0.7))
# shards: tapered, tilted prisms
def shard(cx, cy, r, h, tilt_x, tilt_y, yaw):
    sides = R.choice((5, 6, 7))
    ring0, ring1 = [], []
    for k in range(sides):
        a = 2 * math.pi * k / sides + R.uniform(-0.2, 0.2)
        rr = r * R.uniform(0.8, 1.15)
        ring0.append(bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, -0.5)))
        ring1.append(bm.verts.new((math.cos(a) * rr * R.uniform(0.45, 0.75), math.sin(a) * rr * R.uniform(0.45, 0.75), h + R.uniform(-0.35, 0.35))))
    for k in range(sides):
        k2 = (k + 1) % sides
        bm.faces.new((ring0[k], ring0[k2], ring1[k2], ring1[k]))
    bm.faces.new(ring1[::-1])
    bm.faces.new(ring0)
    vs = ring0 + ring1
    M_ = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(tilt_x), 4, 'X') @ Matrix.Rotation(math.radians(tilt_y), 4, 'Y')
    bmesh.ops.transform(bm, matrix=M_, verts=vs)


n_sh = 0
xs = [(-W_HALF + 1.4) + i * 2.1 for i in range(10)]
for x in xs:
    for k in range(2):
        cx = max(-W_HALF + 1.3, min(W_HALF - 1.3, x + R.uniform(-0.6, 0.6)))
        cy = R.uniform(-D_HALF + 1.4, D_HALF - 1.4) * (0.55 if k else 1.0)
        h = env(cx) + R.uniform(0.6, 1.7)
        shard(cx, cy, R.uniform(1.3, 2.1), h, R.uniform(-9, 9), R.uniform(-9, 9), R.uniform(0, 360))
        n_sh += 1
for i in range(5):
    shard(R.uniform(-3.5, 3.5), R.uniform(-1.5, 1.5), R.uniform(1.8, 2.5), 5.0 + R.uniform(-0.3, 0.5), R.uniform(-6, 6), R.uniform(-6, 6), R.uniform(0, 360))
bm.normal_update()
me_ice = bpy.data.meshes.new('SM_IceBarrier_Road')
me_ice.materials.append(M_ICE)
me_ice.materials.append(M_SNOW)
bm.to_mesh(me_ice)
bm.free()
# snow lies on the upward-facing faces of the mound and shards
for p in me_ice.polygons:
    p.material_index = 1 if p.normal.z > 0.62 else 0
ob_ice = bpy.data.objects.new('SM_IceBarrier_Road', me_ice)
bpy.context.scene.collection.objects.link(ob_ice)
bpy.ops.object.select_all(action='DESELECT')
ob_ice.select_set(True)
bpy.context.view_layer.objects.active = ob_ice
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')
for p in ob_ice.data.polygons:
    p.use_smooth = False


# ---- collision hulls: three boxes that cover the full width
def ucx(i, cx, w, h, d=2 * D_HALF - 0.6):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = v.co.x * w + cx
        v.co.y *= d
        v.co.z = (v.co.z + 0.5) * h - 0.5
    me = bpy.data.meshes.new('UCX_SM_IceBarrier_Road_%02d' % i)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


hulls = [ucx(0, 0.0, 9.0, 3.5), ucx(1, -6.8, 4.6, 2.8), ucx(2, 6.8, 4.6, 2.8), ucx(3, -9.9, 2.0, 2.4), ucx(4, 9.9, 2.0, 2.4)]
# the hulls above must stay inside the visible heap everywhere; check against the render bounds afterwards
bpy.ops.object.select_all(action='DESELECT')
for o in [ob_ice] + hulls:
    o.select_set(True)
bpy.context.view_layer.objects.active = ob_ice
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, 'SM_IceBarrier_Road.fbx'), use_selection=True, apply_scale_options="FBX_SCALE_ALL",
                         object_types={'MESH'}, mesh_smooth_type='FACE', add_leaf_bones=False)
bb = [ob_ice.matrix_world @ Vector(c) for c in ob_ice.bound_box]
print('bounds x', min(v.x for v in bb), max(v.x for v in bb), 'y', min(v.y for v in bb), max(v.y for v in bb), 'z', min(v.z for v in bb), max(v.z for v in bb))
