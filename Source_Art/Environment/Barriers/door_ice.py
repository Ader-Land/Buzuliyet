"""Ice that freezes a door shut (runs inside Blender; metres). Two meshes for ABuzFrozenDoor:
- SM_DoorIce_Edge: a lumpy crust down the latch seam with frozen runs and a few short icicles, ~0.13 x 0.15 x 2.08 m
- SM_DoorIce_Sill: a ridge of ice along the threshold, ~0.9 x 0.15 x 0.12 m
Both are centred on their bounding box: the door scales them about the centre while they melt (shrink and sink).
Built in its own scene "BuzDoorIce" so the open file is left alone. One material slot (the door assigns M_Ice)."""
import bpy, bmesh, math, os, random
from mathutils import Vector, noise

OUT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Barriers\FBX"
os.makedirs(OUT, exist_ok=True)
R = random.Random(23)

sc = bpy.data.scenes.get('BuzDoorIce') or bpy.data.scenes.new('BuzDoorIce')
if bpy.context.window:
    bpy.context.window.scene = sc
else:
    sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'
sc.unit_settings.scale_length = 1.0
for o in list(sc.collection.objects):
    bpy.data.objects.remove(o, do_unlink=True)

mat = bpy.data.materials.get('Ice') or bpy.data.materials.new('Ice')
mat.use_nodes = True
bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
bsdf.inputs['Base Color'].default_value = (0.75, 0.88, 0.95, 1.0)
mat.diffuse_color = (0.75, 0.88, 0.95, 1.0)


def column(bm, cx, cy, z0, z1, rx, ry, rings, seg, amp, freq, seed, taper=0.0):
    """Lumpy vertical column: elliptical rings along Z, radii nudged by noise; capped."""
    off = Vector((seed * 3.1, seed * 1.3, seed * 2.7))
    ring_verts = []
    for i in range(rings + 1):
        t = i / rings
        z = z0 + (z1 - z0) * t
        k = 1.0 - taper * t
        ring = []
        # thickness swells and thins along the run (low frequency), the surface is knobbly (two octaves)
        swell = 1.0 + 0.35 * noise.noise(Vector((0.3, 0.7, z * freq * 0.25)) + off)
        for j in range(seg):
            a = 2 * math.pi * j / seg
            p = Vector((math.cos(a) * 0.7, math.sin(a) * 0.7, z * freq)) + off
            n = noise.noise(p) + 0.5 * noise.noise(p * 2.7)
            s = max(0.25, swell * (1.0 + amp * n)) * k
            ring.append(bm.verts.new((cx + rx * s * math.cos(a), cy + ry * s * math.sin(a), z)))
        ring_verts.append(ring)
    for a, b in zip(ring_verts[:-1], ring_verts[1:]):
        for j in range(seg):
            k = (j + 1) % seg
            bm.faces.new((a[j], a[k], b[k], b[j]))
    bm.faces.new(ring_verts[0][::-1])
    bm.faces.new(ring_verts[-1])


def icicle(bm, cx, cy, ztop, length, r, seg=6):
    """Downward cone with a slight bend."""
    top = [bm.verts.new((cx + r * math.cos(2 * math.pi * j / seg), cy + r * math.sin(2 * math.pi * j / seg), ztop)) for j in range(seg)]
    mid = [bm.verts.new((cx + 0.55 * r * math.cos(2 * math.pi * j / seg) + 0.002, cy + 0.55 * r * math.sin(2 * math.pi * j / seg), ztop - length * 0.55))
           for j in range(seg)]
    tip = bm.verts.new((cx + 0.004, cy, ztop - length))
    for j in range(seg):
        k = (j + 1) % seg
        bm.faces.new((top[j], top[k], mid[k], mid[j]))
        bm.faces.new((mid[j], mid[k], tip))
    bm.faces.new(top[::-1])


def lump(bm, c, size, seed, seg=8, rings=5):
    """Small frozen drop: a squashed sphere nudged by noise."""
    res = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    off = Vector((seed * 2.3, seed * 0.7, seed * 1.9))
    for v in res['verts']:
        n = 1.0 + 0.25 * noise.noise(v.co * 2.0 + off)
        v.co = Vector((c[0] + v.co.x * size[0] * n, c[1] + v.co.y * size[1] * n, c[2] + v.co.z * size[2] * n))


def finish(name, bm, expect):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lo = Vector((min(v.co[k] for v in bm.verts) for k in range(3)))
    hi = Vector((max(v.co[k] for v in bm.verts) for k in range(3)))
    centre = (lo + hi) / 2
    for v in bm.verts:
        v.co -= centre
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    if bpy.context.view_layer:
        bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.cube_project(cube_size=0.5)
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + '.fbx'), use_selection=True, apply_scale_options='FBX_SCALE_ALL',
                             object_types={'MESH'}, mesh_smooth_type='FACE', add_leaf_bones=False)
    d = ob.dimensions
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    print('%-18s %.3f x %.3f x %.3f m (box %s)  %d tris' % (name, d.x, d.y, d.z, expect, tris))
    return ob


# ---------------------------------------------------------------- edge: crust down the latch seam (X across, Y through the door, Z up)
bm = bmesh.new()
H = 2.06
column(bm, 0.0, 0.0, 0.01, H, 0.036, 0.056, 44, 10, 0.32, 4.5, 1)                  # main crust over the seam
for (z0, z1, x, y, rx) in ((0.2, 0.95, 0.02, 0.05, 0.02), (1.05, 1.6, -0.022, 0.052, 0.017), (1.55, 2.02, 0.015, -0.052, 0.018),
                           (0.5, 0.85, -0.018, -0.05, 0.014)):
    column(bm, x, y, z0, z1, rx, rx * 0.8, 12, 6, 0.4, 7.0, R.randint(2, 99), taper=0.75)   # frozen runs down the face
for _ in range(12):
    z = R.uniform(0.08, 2.0)
    lump(bm, (R.uniform(-0.035, 0.035), R.choice((-1, 1)) * R.uniform(0.04, 0.058), z),
         (R.uniform(0.016, 0.026), R.uniform(0.012, 0.02), R.uniform(0.03, 0.065)), R.randint(2, 99))
for (x, y, z, ln) in ((0.01, 0.055, 1.30, 0.08), (-0.015, 0.06, 0.70, 0.06), (0.02, -0.055, 1.85, 0.07), (-0.01, 0.05, 1.98, 0.05)):
    icicle(bm, x, y, z, ln, 0.01)
edge = finish('SM_DoorIce_Edge', bm, '0.12 x 0.15 x 2.08')

# ---------------------------------------------------------------- sill: ridge along the threshold (X along the door width)
bm = bmesh.new()
nx, prof = 26, 9
rings = []
for i in range(nx + 1):
    t = i / nx
    x = -0.45 + 0.9 * t
    end = math.sin(math.pi * min(1.0, t * 1.15 + 0.02)) ** 0.5
    h = (0.06 + 0.045 * noise.noise(Vector((x * 6.0, 0.3, 0.8))) + 0.015 * noise.noise(Vector((x * 23.0, 1.1, 0.2)))) * (0.3 + 0.7 * end)
    w = 0.072 * (0.55 + 0.45 * end) * (1.0 + 0.15 * noise.noise(Vector((x * 5.0, 2.0, 0.4))))
    ring = []
    for j in range(prof):
        a = math.pi * j / (prof - 1)                          # half ellipse from +Y over the top to -Y
        n = 1.0 + 0.25 * noise.noise(Vector((x * 11.0, math.cos(a) * 2.0, math.sin(a) * 2.0)))
        ring.append(bm.verts.new((x, w * math.cos(a) * n, max(0.0, h * math.sin(a) * n))))
    rings.append(ring)
for a, b in zip(rings[:-1], rings[1:]):
    for j in range(prof - 1):
        bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    bm.faces.new((a[prof - 1], a[0], b[0], b[prof - 1]))      # flat underside
bm.faces.new(rings[0][::-1])
bm.faces.new(rings[-1])
for _ in range(8):   # flat, half-sunk swellings (round ones looked like balls stuck on top)
    lump(bm, (R.uniform(-0.38, 0.38), R.uniform(-0.03, 0.03), R.uniform(0.03, 0.045)),
         (R.uniform(0.04, 0.07), R.uniform(0.025, 0.04), R.uniform(0.012, 0.02)), R.randint(2, 99))
sill = finish('SM_DoorIce_Sill', bm, '0.90 x 0.15 x 0.12')

edge.location = (0.5, 0, 1.04)
sill.location = (0.5, 0.4, 0.06)
print('door ice exported to', OUT)
