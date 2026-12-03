"""Summer canopies for the bare plane trees (Phase 8.B: the sunny town of the opening and the epilogue). Runs headless:
blender.exe -b --factory-startup --python plane_leaves.py
Rebuilds each plane tree's limbs exactly as nature_kit.py does (same seeds, same random sequence) only to find where its twigs end, then puts
leaf clumps (noisy, faceted icospheres) over those tips. Output SM_N_PlaneLeaves_A/B/C share the tree's origin, so in Unreal they are placed with
the trees' own transforms and shown only in the sunny look (tag SummerOnly). Metres; one material slot 'Leaves'; no collision."""
import bpy, bmesh, math, os, random
from mathutils import Vector, noise

OUT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Nature\FBX"
BARE = [('A', 12.0, 11, 1.0), ('B', 9.0, 12, 1.15), ('C', 14.0, 13, 0.9)]
CLUMP_GRID = 2.3      # tips closer than this share one clump (keeps each canopy near 4-5k triangles)
LEAF_COL = (0.13, 0.27, 0.08)


def twig_tips(height, seed, spread):
    """Same walk as nature_kit.bare_tree; returns the end points of the limbs that do not branch further, with their length."""
    rng = random.Random(seed)
    tips = []

    def limb(p0, d, length, r0, depth):
        d = d.normalized()
        p1 = p0 + d * length
        r1 = r0 * 0.62
        up = Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((1, 0, 0))
        side = d.cross(up).normalized()
        fwd = d.cross(side).normalized()
        if depth <= 0 or length < 0.5:
            tips.append((p1, length))
            return
        if depth <= 1:
            tips.append((p1, length))
        n = 2 if depth > 1 else 3
        for k in range(n):
            ang = rng.uniform(0, 2 * math.pi)
            tilt = rng.uniform(0.35, 0.8) * spread
            nd = d * math.cos(tilt) + (side * math.cos(ang) + fwd * math.sin(ang)) * math.sin(tilt)
            nd.z += rng.uniform(0.05, 0.25)
            limb(p1, nd, length * rng.uniform(0.62, 0.78), r1, depth - 1)
        limb(p1, d + Vector((rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.2)), length * 0.72, r1, depth - 1) if depth > 2 else None

    limb(Vector((0, 0, 0)), Vector((rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), 1)), height * 0.34, 0.34, 4)
    return tips


def clusters(tips):
    cells = {}
    for p, _ in tips:
        key = (round(p.x / CLUMP_GRID), round(p.y / CLUMP_GRID), round(p.z / CLUMP_GRID))
        cells.setdefault(key, []).append(p)
    return [sum(ps, Vector()) / len(ps) for ps in cells.values()], [len(ps) for ps in cells.values()]


def canopy(letter, height, seed, spread):
    tips = twig_tips(height, seed, spread)
    centres, counts = clusters(tips)
    rng = random.Random(seed * 7 + 3)
    bm = bmesh.new()
    for c, n in zip(centres, counts):
        r = min(2.6, 1.1 + 0.35 * n) * rng.uniform(0.85, 1.15)
        res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        off = Vector((rng.uniform(-90, 90), rng.uniform(-90, 90), rng.uniform(-90, 90)))
        for v in res['verts']:
            q = v.co.copy()
            k = 1.0 + 0.28 * noise.noise(q * 1.7 + off) + 0.12 * noise.noise(q * 4.1 + off)
            q = q * k
            q.z *= 0.72          # clumps are a little flatter than round
            v.co = c + q * r + Vector((0, 0, 0.25 * r))
    for f in bm.faces:
        f.smooth = False
        f.material_index = 0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    name = 'SM_N_PlaneLeaves_' + letter
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.get('Leaves') or bpy.data.materials.new('Leaves')
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = LEAF_COL + (1,)
    m.diffuse_color = LEAF_COL + (1,)
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.cube_project(cube_size=2.0)
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + '.fbx'), use_selection=True, apply_scale_options="FBX_SCALE_ALL",
                             object_types={'MESH'}, mesh_smooth_type='FACE', add_leaf_bones=False)
    lo = [min(v.co[i] for v in me.vertices) for i in range(3)]
    hi = [max(v.co[i] for v in me.vertices) for i in range(3)]
    print(name, 'tips', len(tips), 'clumps', len(centres), 'tris', len(me.polygons), 'bounds', [round(x, 1) for x in lo], [round(x, 1) for x in hi])


bpy.ops.wm.read_factory_settings(use_empty=True)
for letter, h, seed, sp in BARE:
    canopy(letter, h, seed, sp)
print('plane leaves done')
