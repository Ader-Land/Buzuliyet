"""First-person arms for Araz (runs inside Blender). Builds the armature and four skinned meshes that share it:
  SK_FPArms_Sweater (thin knit sleeves, no coat)    SK_FPArms_Coat (navy coat sleeves)
  SK_FPHands_Bare   (bare hands)                    SK_FPHands_Glove (red wool mittens, as the Gloves item)
Space: the camera is the origin; everything is authored in Unreal coordinates (cm, +X forward, +Y right, +Z up) and
flipped to Blender (+Y -> -Y) on the way in. The scene uses centimetres (unit scale 0.01); export with FBX_SCALE_UNITS and
bake_space_transform, import in Unreal at scale 1 (verified 2026-11-26: bone scale 1, mesh at its true size).
Bones (Unreal-style names): root, upperarm/lowerarm/hand_{l,r}, thumb/index/middle/ring/pinky_01..03_{l,r}.
Every bone's Z axis points up (or along the palm normal for fingers), so a curl is a rotation about the bone's local X.
Weights are computed here from distance to bone segments (deterministic; Blender's heat weighting fails on open tubes).
Run fp_arms_anims.py afterwards (it reuses this scene's armature)."""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix, noise

OUT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Characters\Arms\FBX"
os.makedirs(OUT, exist_ok=True)


# ------------------------------------------------------------------ scene
def setup_scene():
    sc = bpy.data.scenes.get('BuzFPArms') or bpy.data.scenes.new('BuzFPArms')
    if bpy.context.window:
        bpy.context.window.scene = sc
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 0.01
    sc.render.fps = 30
    for o in list(sc.collection.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    return sc


def B(p):
    """Unreal (x, y, z) -> Blender."""
    return Vector((p[0], -p[1], p[2]))


COL = {'Skin': (0.72, 0.52, 0.42), 'Sweater': (0.24, 0.27, 0.22), 'Coat': (0.1, 0.14, 0.2), 'Wool': (0.5, 0.12, 0.1),
       'Nail': (0.8, 0.62, 0.55)}


def material(n):
    m = bpy.data.materials.get('FP_' + n) or bpy.data.materials.new('FP_' + n)
    m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = COL[n] + (1,)
    m.diffuse_color = COL[n] + (1,)
    return m


# ------------------------------------------------------------------ rest pose (Unreal space, right side; left = mirror in Y)
SHOULDER = Vector((-6.0, 19.0, -24.0))
ELBOW = Vector((16.0, 24.0, -43.0))
WRIST = Vector((38.0, 15.0, -31.0))
HAND_FWD = Vector((1.0, -0.22, 0.06)).normalized()
PALM_UP = Vector((0.0, 0.38, 1.0)).normalized()        # back of the hand points up and a little outward
HAND_LEN = 9.6
# finger: (name, knuckle offset across the palm (+ = little-finger side), segment lengths, radius)
FINGERS = [('index', -3.2, (4.5, 2.6, 2.1), 0.98), ('middle', -1.05, (4.9, 2.9, 2.2), 1.02),
           ('ring', 1.05, (4.6, 2.7, 2.1), 0.96), ('pinky', 3.1, (3.7, 2.2, 1.9), 0.86)]
THUMB = ((1.8, -3.4, -0.8), (4.0, 3.1, 2.6), 1.05)     # base in hand space, lengths, radius
REST_CURL = (10.0, 14.0, 10.0)                          # degrees per finger joint in the bind pose


def hand_basis(side):
    """Rows: forward, across (towards the little finger), up (back of the hand) in Unreal space for side 'r' / 'l'."""
    s = 1 if side == 'r' else -1
    fwd = Vector((HAND_FWD.x, HAND_FWD.y * s, HAND_FWD.z))
    up = Vector((PALM_UP.x, PALM_UP.y * s, PALM_UP.z))
    up = (up - fwd * up.dot(fwd)).normalized()
    # right hand palm down: little finger on the +Y side, thumb towards the body's centre (fwd x up put the thumb outside)
    across = up.cross(fwd) * (1 if side == 'r' else -1)
    return fwd, across.normalized(), up


def side_point(p, side):
    return Vector((p[0], p[1] if side == 'r' else -p[1], p[2]))


def finger_chain(side, knuckle_across, lengths, curls=REST_CURL, base=None, base_dir=None):
    """Joint positions (Unreal space) of a finger: knuckle and the end of each segment."""
    fwd, across, up = hand_basis(side)
    wrist = side_point(WRIST, side)
    if base is None:
        p = wrist + fwd * HAND_LEN + across * knuckle_across
        d = fwd.copy()
    else:
        p = wrist + fwd * base[0] + across * base[1] + up * base[2]
        d = base_dir.normalized()
    pts = [p.copy()]
    axis = d.cross(up).normalized()
    for ln, c in zip(lengths, curls):
        d = (Matrix.Rotation(math.radians(-c), 3, axis) @ d).normalized()   # curl towards the palm
        p = p + d * ln
        pts.append(p.copy())
    return pts


def thumb_chain(side):
    fwd, across, up = hand_basis(side)
    d = (fwd * 0.75 - across * 0.55 - up * 0.35).normalized()
    return finger_chain(side, 0, THUMB[1], curls=(6.0, 10.0, 8.0), base=THUMB[0], base_dir=d)


# ------------------------------------------------------------------ armature
def build_armature(sc):
    data = bpy.data.armatures.new('FPArmsRig')
    # Unreal drops the armature node only when it is called exactly "Armature"; "Armature.001" would become an extra root bone
    other = bpy.data.objects.get('Armature')
    if other:
        other.name = 'Armature_Other'
    arm = bpy.data.objects.new('Armature', data)
    sc.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = data.edit_bones
    root = eb.new('root')
    root.head = B((0, 0, 0))
    root.tail = B((0, 0, 10))
    segs = {}
    for side in ('r', 'l'):
        fwd, across, up = hand_basis(side)
        sh, el, wr = side_point(SHOULDER, side), side_point(ELBOW, side), side_point(WRIST, side)
        chain = [('upperarm', sh, el, root), ('lowerarm', el, wr, None), ('hand', wr, wr + fwd * HAND_LEN, None)]
        prev = root
        for name, h, t, parent in chain:
            b = eb.new('%s_%s' % (name, side))
            b.head, b.tail = B(h), B(t)
            b.parent = parent or prev
            b.use_connect = parent is None
            b.align_roll(B(up))
            segs[b.name] = (h, t)
            prev = b
        hand = prev
        for fname, k, lengths, _r in FINGERS:
            pts = finger_chain(side, k, lengths)
            parent = hand
            for i in range(3):
                b = eb.new('%s_%02d_%s' % (fname, i + 1, side))
                b.head, b.tail = B(pts[i]), B(pts[i + 1])
                b.parent = parent
                b.use_connect = i > 0
                b.align_roll(B(up))
                segs[b.name] = (pts[i], pts[i + 1])
                parent = b
        pts = thumb_chain(side)
        parent = hand
        for i in range(3):
            b = eb.new('thumb_%02d_%s' % (i + 1, side))
            b.head, b.tail = B(pts[i]), B(pts[i + 1])
            b.parent = parent
            b.use_connect = i > 0
            b.align_roll(B(up))
            segs[b.name] = (pts[i], pts[i + 1])
            parent = b
        # held items attach here: in the closed fist under the palm, pointing out of the thumb side (an item's "up")
        grip = side_point(WRIST, side) + fwd * 6.5 - up * 2.8
        b = eb.new('prop_%s' % side)
        b.head, b.tail = B(grip), B(grip - across * 4.0)
        b.parent = hand
        b.align_roll(B(fwd))
    bpy.ops.object.mode_set(mode='OBJECT')
    return arm, segs


# ------------------------------------------------------------------ geometry helpers (Unreal space)
def tube(bm, pts, radii, seg=10, cap_start=False, cap_end=True, wobble=0.0, seed=0, flat=1.0, up=None):
    """Tube along a polyline. radii per point; flat < 1 squashes the cross-section along 'up'."""
    rings = []
    n = len(pts)
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        u = (up or Vector((0, 0, 1)))
        u = (u - d * u.dot(d)).normalized()
        v = d.cross(u).normalized()
        ring = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            r = radii[i] * (1.0 + wobble * noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, i * 0.7 + seed))))
            q = p + v * math.cos(a) * r + u * math.sin(a) * r * flat
            ring.append(bm.verts.new(B(q)))
        rings.append(ring)
    for a, b in zip(rings[:-1], rings[1:]):
        for j in range(seg):
            k = (j + 1) % seg
            bm.faces.new((a[j], a[k], b[k], b[j]))
    for cap, ring, p, sign in ((cap_start, rings[0], pts[0], -1), (cap_end, rings[-1], pts[-1], 1)):
        if cap:
            d = (pts[-1] - pts[-2]) if sign > 0 else (pts[0] - pts[1])
            tip = bm.verts.new(B(p + d.normalized() * radii[0 if sign < 0 else -1] * 0.7))
            for j in range(seg):
                k = (j + 1) % seg
                bm.faces.new((ring[j], ring[k], tip) if sign > 0 else (ring[k], ring[j], tip))
    return rings


def lerp_pts(a, b, n):
    return [a.lerp(b, i / (n - 1)) for i in range(n)]


def palm(bm, side, inflate=0.0, length=HAND_LEN + 0.6, back=-3.0):
    """Palm as a rounded slab: rings along the hand from the wrist to the knuckles, flattened along the palm normal."""
    fwd, across, up = hand_basis(side)
    wr = side_point(WRIST, side)
    seg = 12
    rings = []
    stations = [(back, 2.8, 2.3), (0.0, 3.2, 2.1), (2.5, 4.2, 2.0), (5.5, 4.7, 1.9), (length - 1.0, 4.9, 1.7), (length, 4.6, 1.4)]
    for x, half_w, half_t in stations:
        c = wr + fwd * x
        ring = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            ca, sa = math.cos(a), math.sin(a)
            # superellipse: wide across, thin through the palm
            ex = math.copysign(abs(ca) ** 0.6, ca)
            ey = math.copysign(abs(sa) ** 0.8, sa)
            q = c + across * ex * (half_w + inflate) + up * ey * (half_t + inflate)
            ring.append(bm.verts.new(B(q)))
        rings.append(ring)
    for a, b in zip(rings[:-1], rings[1:]):
        for j in range(seg):
            k = (j + 1) % seg
            bm.faces.new((a[j], a[k], b[k], b[j]))
    bm.faces.new(rings[-1])
    bm.faces.new(rings[0][::-1])


def bare_hand(bm, side):
    palm(bm, side)
    fwd, across, up = hand_basis(side)
    for fname, k, lengths, r in FINGERS:
        pts = finger_chain(side, k, lengths)
        pts[0] = pts[0] - fwd * 1.2                          # start inside the palm so the knuckle is covered
        dense = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            dense += lerp_pts(a, b, 3)[1:]
        radii = [r * (1.0 - 0.18 * i / (len(dense) - 1)) for i in range(len(dense))]
        tube(bm, dense, radii, seg=8, up=up, flat=0.85)
    pts = thumb_chain(side)
    dense = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        dense += lerp_pts(a, b, 3)[1:]
    radii = [THUMB[2] * (1.25 - 0.4 * i / (len(dense) - 1)) for i in range(len(dense))]
    tube(bm, dense, radii, seg=8, up=up, flat=0.85)


def mitten(bm, side):
    """Wool mitten: one fat paddle over the four fingers, a thumb and a ribbed cuff over the wrist."""
    fwd, across, up = hand_basis(side)
    palm(bm, side, inflate=0.5)
    mid = finger_chain(side, 0.0, (4.8, 2.8, 2.0), curls=(6.0, 10.0, 8.0))
    pts = [mid[0] - fwd * 1.5] + mid[1:]
    tube(bm, pts, [5.0, 5.0, 4.8, 4.0], seg=12, up=up, flat=0.5)
    t = thumb_chain(side)
    tube(bm, [t[0], t[1], t[2], t[3]], [1.65, 1.55, 1.45, 1.25], seg=8, up=up, flat=0.85)
    # the cuff follows the forearm, not the hand (a cuff along the bent hand poked through the coat sleeve)
    wr, el = side_point(WRIST, side), side_point(ELBOW, side)
    fa = (wr - el).normalized()
    tube(bm, lerp_pts(wr - fa * 7.0, wr + fa * 0.8, 5), [3.7, 3.6, 3.5, 3.5, 3.4], seg=12, cap_end=False, wobble=0.03, seed=3)


def sleeve(bm, side, kind):
    """Sleeve from behind the shoulder past the elbow to the wrist; coat sleeves are fatter and end a little later."""
    sh, el, wr = side_point(SHOULDER, side), side_point(ELBOW, side), side_point(WRIST, side)
    fa = (wr - el).normalized()          # the sleeve end and its cuff follow the forearm
    coat = kind == 'Coat'
    end = wr + fa * (0.8 if coat else -1.0)
    # rounded elbow: a sharp corner between two straight tubes folded into itself and showed a notch
    path = chaikin(lerp_pts(sh - (el - sh).normalized() * 6, el, 5)[:-1] + lerp_pts(el, end, 6), 2)
    total = sum((b - a).length for a, b in zip(path[:-1], path[1:]))
    r0, r1 = (7.6, 6.0) if coat else (5.6, 4.0)
    radii, acc = [], 0.0
    for i, p in enumerate(path):
        if i:
            acc += (p - path[i - 1]).length
        radii.append(r0 + (r1 - r0) * acc / total)
    tube(bm, path, radii, seg=14 if coat else 12, cap_end=False, wobble=0.05 if coat else 0.03, seed=7 if coat else 2)
    if coat:
        tube(bm, lerp_pts(end - fa * 3.0, end + fa * 0.4, 3), [6.3, 6.4, 6.3], seg=14, cap_end=False)   # cuff hem
    else:
        tube(bm, lerp_pts(end - fa * 3.5, end + fa * 0.3, 4), [3.9, 3.8, 3.8, 3.7], seg=12, cap_end=False, wobble=0.02, seed=9)


def chaikin(pts, iterations):
    """Corner cutting that keeps both end points."""
    for _ in range(iterations):
        out = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            out += [a.lerp(b, 0.25), a.lerp(b, 0.75)]
        out.append(pts[-1])
        pts = out
    return pts


# ------------------------------------------------------------------ skinning
def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (p - (a + ab * t)).length, t


def skin(ob, arm, segs, allowed):
    """Each vertex goes to its two nearest bone segments (inverse 4th power of distance), limited to 'allowed' bones."""
    ob.parent = arm
    mod = ob.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm
    groups = {name: ob.vertex_groups.new(name=name) for name in allowed}
    for v in ob.data.vertices:
        p = Vector((v.co.x, -v.co.y, v.co.z))                 # back to Unreal space
        cand = []
        for name in allowed:
            a, b = segs[name]
            d, _t = seg_dist(p, a, b)
            cand.append((d, name))
        cand.sort()
        best = cand[:2]
        ws = [1.0 / (max(d, 0.05) ** 4) for d, _n in best]
        tot = sum(ws)
        for (d, name), w in zip(best, ws):
            groups[name].add([v.index], w / tot, 'REPLACE')


def mesh_object(sc, name, build, mat_name):
    bm = bmesh.new()
    build(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material(mat_name))
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    return ob


def bones_for(side_list, names):
    return ['%s_%s' % (n, s) for s in side_list for n in names]


FINGER_BONES = ['%s_%02d' % (f, i) for f in ('thumb', 'index', 'middle', 'ring', 'pinky') for i in (1, 2, 3)]


def build():
    sc = setup_scene()
    arm, segs = build_armature(sc)
    meshes = {}
    meshes['SK_FPArms_Sweater'] = mesh_object(sc, 'SK_FPArms_Sweater', lambda bm: [sleeve(bm, s, 'Sweater') for s in 'rl'], 'Sweater')
    meshes['SK_FPArms_Coat'] = mesh_object(sc, 'SK_FPArms_Coat', lambda bm: [sleeve(bm, s, 'Coat') for s in 'rl'], 'Coat')
    meshes['SK_FPHands_Bare'] = mesh_object(sc, 'SK_FPHands_Bare', lambda bm: [bare_hand(bm, s) for s in 'rl'], 'Skin')
    meshes['SK_FPHands_Glove'] = mesh_object(sc, 'SK_FPHands_Glove', lambda bm: [mitten(bm, s) for s in 'rl'], 'Wool')
    arm_bones = bones_for('rl', ['upperarm', 'lowerarm', 'hand'])
    hand_bones = bones_for('rl', ['lowerarm', 'hand'] + FINGER_BONES)
    skin(meshes['SK_FPArms_Sweater'], arm, segs, arm_bones)
    skin(meshes['SK_FPArms_Coat'], arm, segs, arm_bones)
    skin(meshes['SK_FPHands_Bare'], arm, segs, hand_bones)
    skin(meshes['SK_FPHands_Glove'], arm, segs, hand_bones)
    for name, ob in meshes.items():
        tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        print('%-20s %5d tris  %d groups' % (name, tris, len(ob.vertex_groups)))
    return sc, arm, meshes


def export(arm, meshes):
    for name, ob in meshes.items():
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        arm.select_set(True)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + '.fbx'), use_selection=True, apply_scale_options='FBX_SCALE_UNITS',
                                 object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X',
                                 armature_nodetype='NULL', mesh_smooth_type='FACE', bake_space_transform=True, bake_anim=False)
    print('exported', sorted(meshes))


if __name__ == '__main__':
    sc, arm, meshes = build()
    export(arm, meshes)
