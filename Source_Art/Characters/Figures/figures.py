"""Cinematic figures (Phase 8.C; runs headless: blender.exe -b --factory-startup --python figures.py -- [Araz Ayse ...]).
Decision 2026-12-03: no MetaHuman, no face ever on screen (camera/silhouette staging), so the figures are low-detail bodies whose clothes carry
who they are. One shared skeleton (SK_Figure_Skeleton, Unreal-style bone names) for every figure; a figure is a set of body parts with its own
colour slots (<Figure>_Skin/_Hair/_Top/_Bottom/_Shoes/_Accent). Heights differ by actor scale, not by bones.
Space as fp_arms.py: authored in Unreal coordinates (cm, +X forward, +Y right, +Z up), flipped to Blender (+Y -> -Y); the scene is in
centimetres (unit scale 0.01), exported with FBX_SCALE_UNITS + bake_space_transform, imported in Unreal at scale 1. The armature object is
named exactly 'Armature'. Weights: each vertex to its two nearest allowed bone segments (deterministic).
Animations are built by figures_anims.py from the same rig."""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, noise

OUT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Characters\Figures\FBX"
os.makedirs(OUT, exist_ok=True)


def B(p):
    """Unreal (x, y, z) -> Blender."""
    return Vector((p[0], -p[1], p[2]))


def U(p):
    return Vector((p[0], -p[1], p[2]))


def setup_scene():
    sc = bpy.data.scenes.get('BuzFigures') or bpy.data.scenes.new('BuzFigures')
    if bpy.context.window:
        bpy.context.window.scene = sc
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 0.01
    sc.render.fps = 30
    for o in list(sc.collection.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    return sc


# ------------------------------------------------------------------ skeleton (rest pose, Unreal space, right side; left = mirror in Y)
def M(p):
    return Vector((p[0], -p[1], p[2]))


JOINTS = {
    'pelvis': ((0, 0, 98), (0, 0, 108)),
    'spine_01': ((0, 0, 108), (0, 0, 121)),
    'spine_02': ((0, 0, 121), (0, 0, 134)),
    'spine_03': ((0, 0, 134), (0, 0, 147)),
    'neck_01': ((1, 0, 147), (1.5, 0, 157)),
    'head': ((1.5, 0, 157), (1.5, 0, 178)),
    'clavicle_r': ((1, 3, 144), (0, 17, 145)),
    'upperarm_r': ((0, 17, 145), (-2, 20, 118)),
    'lowerarm_r': ((-2, 20, 118), (1, 21, 93)),
    'hand_r': ((1, 21, 93), (3, 21, 75)),
    'thigh_r': ((0, 9.5, 95), (1, 9.5, 51)),
    'calf_r': ((1, 9.5, 51), (-1, 9.5, 9)),
    'foot_r': ((-1, 9.5, 9), (12, 9.5, 2)),
    'ball_r': ((12, 9.5, 2), (19, 9.5, 2)),
}
for _n in list(JOINTS):
    if _n.endswith('_r'):
        h, t = JOINTS[_n]
        JOINTS[_n[:-2] + '_l'] = ((h[0], -h[1], h[2]), (t[0], -t[1], t[2]))
PARENT = {'pelvis': 'root', 'spine_01': 'pelvis', 'spine_02': 'spine_01', 'spine_03': 'spine_02', 'neck_01': 'spine_03', 'head': 'neck_01'}
for s in 'rl':
    PARENT.update({'clavicle_' + s: 'spine_03', 'upperarm_' + s: 'clavicle_' + s, 'lowerarm_' + s: 'upperarm_' + s, 'hand_' + s: 'lowerarm_' + s,
                   'thigh_' + s: 'pelvis', 'calf_' + s: 'thigh_' + s, 'foot_' + s: 'calf_' + s, 'ball_' + s: 'foot_' + s})
ORDER = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head'] + \
        ['%s_%s' % (n, s) for s in 'rl' for n in ('clavicle', 'upperarm', 'lowerarm', 'hand')] + \
        ['%s_%s' % (n, s) for s in 'rl' for n in ('thigh', 'calf', 'foot', 'ball')]
CONNECTED = {'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head'} | {'%s_%s' % (n, s) for s in 'rl' for n in ('upperarm', 'lowerarm', 'hand', 'calf', 'foot', 'ball')}


def roll_hint(name):
    """Every bone's Z axis faces forward (+X), except the ones that lie forward or sideways (feet, clavicles), whose Z faces up."""
    return (0, 0, 1) if name.split('_')[0] in ('foot', 'ball', 'clavicle') else (1, 0, 0)


def build_armature(sc):
    data = bpy.data.armatures.new('FigureRig')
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
    root.head, root.tail = B((0, 0, 0)), B((0, 0, 15))
    root.align_roll(B((1, 0, 0)))
    for name in ORDER:
        h, t = JOINTS[name]
        b = eb.new(name)
        b.head, b.tail = B(h), B(t)
        b.align_roll(B(roll_hint(name)))
    for name in ORDER:
        b = eb[name]
        b.parent = eb[PARENT[name]]
        b.use_connect = name in CONNECTED
    bpy.ops.object.mode_set(mode='OBJECT')
    return arm


SEGS = {n: (Vector(JOINTS[n][0]), Vector(JOINTS[n][1])) for n in JOINTS}


# ------------------------------------------------------------------ geometry helpers (Unreal space)
def ring_tube(bm, centres, half_y, half_x, mat, seg=12, exp=0.75, caps=(False, False)):
    """Stack of superellipse rings around vertical-ish centres (torso, skirts): half widths across (Y) and through (X)."""
    rings = []
    for c, hy, hx in zip(centres, half_y, half_x):
        ring = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            ca, sa = math.cos(a), math.sin(a)
            ex = math.copysign(abs(ca) ** exp, ca)
            ey = math.copysign(abs(sa) ** exp, sa)
            ring.append(bm.verts.new(B(c + Vector((ex * hx, ey * hy, 0)))))
        rings.append(ring)
    for a, b in zip(rings[:-1], rings[1:]):
        for j in range(seg):
            k = (j + 1) % seg
            f = bm.faces.new((a[j], a[k], b[k], b[j]))
            f.material_index = mat
            if not (caps[0] or caps[1]):
                AXIAL.append((f, B(centres[0]), Vector((0, 0, 1))))
    if caps[0]:
        f = bm.faces.new(rings[0][::-1]); f.material_index = mat
    if caps[1]:
        f = bm.faces.new(rings[-1]); f.material_index = mat
    return rings


def tube(bm, pts, radii, mat, seg=10, cap_start=False, cap_end=False, flat=1.0, up=(1, 0, 0)):
    """Tube along a polyline; flat < 1 squashes the cross-section along 'up' (default forward)."""
    rings = []
    n = len(pts)
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        u = Vector(up)
        u = (u - d * u.dot(d))
        if u.length < 1e-4:
            u = Vector((0, 0, 1)) - d * d.z
        u.normalize()
        v = d.cross(u).normalized()
        ring = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            ring.append(bm.verts.new(B(p + v * math.cos(a) * radii[i] + u * math.sin(a) * radii[i] * flat)))
        rings.append(ring)
    for a, b in zip(rings[:-1], rings[1:]):
        for j in range(seg):
            k = (j + 1) % seg
            f = bm.faces.new((a[j], a[k], b[k], b[j]))
            f.material_index = mat
    for cap, ring, p, d, r in ((cap_start, rings[0], pts[0], pts[0] - pts[1], radii[0]), (cap_end, rings[-1], pts[-1], pts[-1] - pts[-2], radii[-1])):
        if cap:
            tip = bm.verts.new(B(p + d.normalized() * r * 0.6))
            for j in range(seg):
                k = (j + 1) % seg
                f = bm.faces.new((ring[j], ring[k], tip))
                f.material_index = mat
    return rings


def lerp_pts(a, b, n):
    return [a.lerp(b, i / (n - 1)) for i in range(n)]


def poly(*pts, per=3):
    out = [Vector(pts[0])]
    for a, b in zip(pts[:-1], pts[1:]):
        out += lerp_pts(Vector(a), Vector(b), per + 1)[1:]
    return out


RADIAL = []   # (face, inside point in Blender space): faces turned to point away from that point after the global normal pass
AXIAL = []    # (face, axis base, axis direction) for open ring stacks: faces point away from the axis


def orient_open_shells():
    for f, c in RADIAL:
        if f.is_valid and f.normal.dot(f.calc_center_median() - c) < 0:
            f.normal_flip()
    for f, base, axis in AXIAL:
        if not f.is_valid:
            continue
        p = f.calc_center_median()
        radial = (p - base) - axis * (p - base).dot(axis)
        if f.normal.dot(radial) < 0:
            f.normal_flip()
    RADIAL.clear()
    AXIAL.clear()


def blob(bm, centre, radii, mat, subdiv=2, keep=None, wobble=0.0, seed=0):
    """Deformed icosphere (head, hair cap, hands). keep(p_unreal_local) -> bool drops faces outside a region (hair cap)."""
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=subdiv, radius=1.0)
    vmap = {}
    for v in tmp.verts:
        p = v.co.copy()
        k = 1.0 + wobble * noise.noise(p * 2.0 + Vector((seed, seed * 0.5, 0)))
        q = Vector((p.x * radii[0], p.y * radii[1], p.z * radii[2])) * k
        vmap[v] = (p, Vector(centre) + q)
    made = {}
    for f in tmp.faces:
        if keep and not all(keep(vmap[v][0]) for v in f.verts):
            continue
        vs = []
        for v in f.verts:
            if v not in made:
                made[v] = bm.verts.new(B(vmap[v][1]))
            vs.append(made[v])
        nf = bm.faces.new(vs)
        nf.material_index = mat
        # an open shell (a hair cap, a headscarf) cannot be oriented by recalc_face_normals: remember its centre to face it outward later
        RADIAL.append((nf, B(Vector(centre))))
    tmp.free()


# ------------------------------------------------------------------ body parts (slot indices into the figure's materials)
SKIN, HAIR, TOP, BOTTOM, SHOES, ACCENT = range(6)


def legs(bm, o):
    for s in (1, -1):
        y = 9.5 * s
        pts = poly((0, y * 0.8, 106), (1, y * 0.95, 80), (1.5, y, 51), (0, y, 30), (-1, y, 11), per=3)
        r_hip, r_knee, r_ankle = o.get('leg_r', (10.0, 6.8, 5.0))
        radii = []
        for p in pts:
            z = p.z
            radii.append(r_ankle + (r_knee - r_ankle) * min(1, (z - 11) / 40) if z < 51 else r_knee + (r_hip - r_knee) * min(1, (z - 51) / 42))
        tube(bm, pts, radii, BOTTOM if not o.get('bare_shins') else SKIN, seg=12)
        # shoe: a rounded wedge from the heel to the toe
        tube(bm, poly((-6, y, 5), (4, y, 5), (14, y, 4), (19, y, 3.5), per=1), [4.6, 5.0, 4.6, 3.4], SHOES, seg=10, cap_start=True,
             cap_end=True, flat=0.55, up=(0, 0, 1))


def torso(bm, o):
    # the lowest rings stay inside the thighs, so no separate "brief" shape shows between the legs
    zs = [97, 104, 112, 122, 132, 140, 144.5, 148, 150]
    hy = [14.0, 16.0, 15.0, 15.5, 17.0, 18.5, 17.0, 12.0, 7.0]
    hx = [9.5, 11.0, 10.0, 10.5, 11.5, 11.0, 9.5, 7.5, 6.0]
    w = o.get('girth', 1.0)
    cents = [Vector((0.5 if z > 125 else 0, 0, z)) for z in zs]
    split = o.get('waist_split', 1)   # rings below this index are trousers (the thighs close the crotch below)
    ring_tube(bm, cents[:split + 1], [h * w for h in hy[:split + 1]], [h * w for h in hx[:split + 1]], BOTTOM, seg=16, caps=(True, False))
    ring_tube(bm, cents[split:], [h * w for h in hy[split:]], [h * w for h in hx[split:]], TOP, seg=16, caps=(False, True))
    # neck
    tube(bm, poly((1, 0, 145), (1.5, 0, 160), per=2), [5.6, 5.4, 5.2], SKIN if not o.get('collar') else TOP, seg=10)
    if o.get('coat_len'):
        # a long coat or apron hangs from the waist over the thighs: open tube around both legs
        z1 = o['coat_len']
        zz = [104, 96, 86, z1 + 6, z1]
        ring_tube(bm, [Vector((0, 0, z)) for z in zz], [17.5 * w, 18.5 * w, 19.5 * w, 21 * w, 21.5 * w],
                  [12 * w, 12.5 * w, 13 * w, 13.5 * w, 13.5 * w], o.get('coat_slot', TOP), seg=16)
    if o.get('skirt_len'):
        # a long skirt under the cardigan: a wide bell from the hips nearly to the ankles
        z1 = o['skirt_len']
        zz = [100, 88, 70, 45, z1]
        ring_tube(bm, [Vector((0, 0, z)) for z in zz], [17 * w, 19 * w, 21 * w, 22.5 * w, 23 * w], [12 * w, 13 * w, 14 * w, 15 * w, 15.5 * w],
                  BOTTOM, seg=16)
    if o.get('vest'):
        ring_tube(bm, [Vector((0.5, 0, z)) for z in (97, 110, 122, 133, 142)], [h * w + 0.9 for h in (16.8, 15.8, 16.3, 17.8, 18.8)],
                  [h * w + 0.9 for h in (11.8, 10.8, 11.3, 12.3, 11.8)], ACCENT, seg=16)
    if o.get('apron'):
        # a bib apron over the belly, standing just proud of the shirt
        ring_tube(bm, [Vector((4.5 * w, 0, z)) for z in (128, 112, 96, 72)], [11, 14 * w, 16 * w, 16.5 * w], [8 * w, 8 * w, 8.5 * w, 8.5 * w],
                  ACCENT, seg=12, exp=0.4)


def arms(bm, o):
    sleeve_end = o.get('sleeve', 0.35)      # 0 = no sleeve, 1 = full to the wrist
    for s in (1, -1):
        sh, el, wr, tip = Vector((0, 17 * s, 145)), Vector((-2, 20 * s, 118)), Vector((1, 21 * s, 93)), Vector((3, 21 * s, 75))
        # the shoulder starts inside the torso and rounds over it (a straight tube from the neck stood up like a pad)
        path = poly((0, 12.5 * s, 139), (0, 16.5 * s, 141.5), el, wr, per=3)
        radii = [5.6, 6.0, 5.8, 5.3, 4.9, 4.6, 4.3, 4.0, 3.8, 3.6]
        cut = max(2, int(round(1 + sleeve_end * (len(path) - 2))))
        if cut > 1:
            tube(bm, path[:cut + 1], [r + o.get('sleeve_puff', 0.6) for r in radii[:cut + 1]], TOP, seg=10)
        if cut < len(path) - 1:
            tube(bm, path[cut - 1:], radii[cut - 1:], SKIN, seg=10)
        # the hand: a flattened mitten with a thumb, fingers together, hanging
        hand_dir = (tip - wr).normalized()
        tube(bm, poly(wr - hand_dir * 1.0, wr + hand_dir * 6, tip - hand_dir * 2, tip + hand_dir * 1.5, per=1), [3.4, 4.3, 4.0, 3.0], SKIN, seg=10,
             cap_end=True, flat=0.45, up=(0, s, 0))
        tube(bm, poly(wr + hand_dir * 3 + Vector((3, 0, 0)), wr + hand_dir * 9 + Vector((4.5, -1 * s, 0)), per=1), [1.6, 1.2], SKIN, seg=8,
             cap_end=True)


def head(bm, o):
    c = Vector((2.0, 0, 166.5))
    blob(bm, c, (10.5, 8.6, 11.8), SKIN, subdiv=3)
    style = o.get('hair', 'short')
    if style == 'scarf':
        # a headscarf replaces the hair: over the crown, the sides and the back, open only around the face, falling onto the neck
        blob(bm, c + Vector((-0.8, 0, 0.4)), (12.0, 10.0, 13.0), ACCENT, subdiv=3, keep=lambda p: p.x < 0.45 and p.z > -0.95, wobble=0.03, seed=5)
        ring_tube(bm, [c + Vector((-2.5, 0, z)) for z in (-9, -14, -18)], [9.8, 10.2, 11.5], [8.5, 9.0, 9.5], ACCENT, seg=12)
    elif style != 'bald':
        def cap(p):
            # the scalp: above the brow at the front, down to the nape at the back
            return p.z > (0.05 if p.x > 0.2 else (-0.45 if p.x < -0.2 else -0.2))
        blob(bm, c + Vector((-0.4, 0, 0.6)), (11.2, 9.3, 12.4), HAIR, subdiv=3, keep=cap, wobble=0.04, seed=3)
        if style == 'long':
            ring_tube(bm, [c + Vector((-6, 0, z)) for z in (2, -8, -16)], [9.0, 9.5, 9.0], [5.0, 5.5, 4.0], HAIR, seg=12, caps=(False, True))
    if o.get('cap'):
        blob(bm, c + Vector((0, 0, 4)), (11.6, 9.8, 9.0), ACCENT, subdiv=2, keep=lambda p: p.z > 0.15)
        tube(bm, [c + Vector((8, 0, 6.5)), c + Vector((16, 0, 5.5))], [7.5, 6.5], ACCENT, seg=10, flat=0.15, up=(0, 0, 1))


# per figure: colours (sRGB-ish preview colours, the Unreal tint comes from the same values) and body options
FIGURES = {
    # Araz: summer t-shirt and jeans (opening act 1), and the navy coat of the game (finale, act 3 at night)
    'Araz': {'colors': {'Skin': (0.72, 0.53, 0.42), 'Hair': (0.08, 0.06, 0.05), 'Top': (0.38, 0.52, 0.66), 'Bottom': (0.14, 0.18, 0.28),
                        'Shoes': (0.85, 0.85, 0.82), 'Accent': (0.3, 0.3, 0.3)},
             'opts': {'sleeve': 0.35, 'hair': 'short'}},
    'ArazWinter': {'colors': {'Skin': (0.72, 0.53, 0.42), 'Hair': (0.08, 0.06, 0.05), 'Top': (0.1, 0.14, 0.2), 'Bottom': (0.14, 0.18, 0.28),
                              'Shoes': (0.2, 0.15, 0.1), 'Accent': (0.5, 0.12, 0.1)},
                   'opts': {'sleeve': 1.0, 'sleeve_puff': 1.4, 'girth': 1.08, 'coat_len': 66, 'hair': 'short', 'collar': True}},
    # the parents: Ayse in a long cardigan, skirt and a headscarf; Mehmet in a shirt and waistcoat with a flat cap, greying
    'Ayse': {'colors': {'Skin': (0.74, 0.55, 0.45), 'Hair': (0.12, 0.09, 0.07), 'Top': (0.45, 0.3, 0.28), 'Bottom': (0.25, 0.22, 0.24),
                        'Shoes': (0.15, 0.12, 0.1), 'Accent': (0.36, 0.11, 0.14)},
             'opts': {'sleeve': 1.0, 'sleeve_puff': 1.0, 'girth': 1.06, 'coat_len': 84, 'skirt_len': 22, 'hair': 'scarf', 'collar': True}},
    'Mehmet': {'colors': {'Skin': (0.7, 0.5, 0.4), 'Hair': (0.35, 0.33, 0.31), 'Top': (0.55, 0.55, 0.5), 'Bottom': (0.22, 0.2, 0.18),
                          'Shoes': (0.12, 0.09, 0.07), 'Accent': (0.2, 0.19, 0.17)},
               'opts': {'sleeve': 1.0, 'girth': 1.12, 'vest': True, 'hair': 'short', 'cap': True}},
    # the townspeople the opening introduces: the grocer with his apron, the doctor's white coat, the mechanic's overalls and cap
    'Shopkeeper': {'colors': {'Skin': (0.7, 0.5, 0.4), 'Hair': (0.6, 0.6, 0.58), 'Top': (0.42, 0.4, 0.36), 'Bottom': (0.2, 0.19, 0.18),
                              'Shoes': (0.1, 0.08, 0.07), 'Accent': (0.82, 0.8, 0.74)},
                   'opts': {'sleeve': 1.0, 'girth': 1.18, 'apron': True, 'hair': 'short'}},
    'Doctor': {'colors': {'Skin': (0.75, 0.57, 0.47), 'Hair': (0.1, 0.07, 0.05), 'Top': (0.88, 0.89, 0.9), 'Bottom': (0.18, 0.2, 0.26),
                          'Shoes': (0.1, 0.1, 0.1), 'Accent': (0.4, 0.5, 0.6)},
               'opts': {'sleeve': 1.0, 'coat_len': 58, 'hair': 'long'}},
    'Mechanic': {'colors': {'Skin': (0.68, 0.48, 0.38), 'Hair': (0.1, 0.08, 0.06), 'Top': (0.2, 0.26, 0.34), 'Bottom': (0.2, 0.26, 0.34),
                            'Shoes': (0.12, 0.1, 0.08), 'Accent': (0.5, 0.18, 0.12)},
                 'opts': {'sleeve': 1.0, 'girth': 1.1, 'hair': 'short', 'cap': True}},
    # the evacuation crowd (backs and silhouettes only)
    'TownsfolkA': {'colors': {'Skin': (0.72, 0.53, 0.43), 'Hair': (0.15, 0.1, 0.07), 'Top': (0.35, 0.28, 0.2), 'Bottom': (0.2, 0.2, 0.22),
                              'Shoes': (0.1, 0.08, 0.06), 'Accent': (0.5, 0.4, 0.3)},
                   'opts': {'sleeve': 1.0, 'sleeve_puff': 1.2, 'coat_len': 70, 'girth': 1.05, 'hair': 'long'}},
    'TownsfolkB': {'colors': {'Skin': (0.7, 0.5, 0.4), 'Hair': (0.1, 0.08, 0.06), 'Top': (0.25, 0.3, 0.22), 'Bottom': (0.25, 0.23, 0.2),
                              'Shoes': (0.1, 0.08, 0.06), 'Accent': (0.18, 0.18, 0.2)},
                   'opts': {'sleeve': 1.0, 'sleeve_puff': 1.3, 'girth': 1.1, 'hair': 'short', 'cap': True}},
    'TownsfolkC': {'colors': {'Skin': (0.74, 0.55, 0.45), 'Hair': (0.2, 0.12, 0.08), 'Top': (0.5, 0.2, 0.18), 'Bottom': (0.15, 0.15, 0.2),
                              'Shoes': (0.15, 0.12, 0.1), 'Accent': (0.3, 0.3, 0.32)},
                   'opts': {'sleeve': 1.0, 'sleeve_puff': 1.1, 'hair': 'short', 'collar': True}},
}


def build_figure(sc, name, spec, arm):
    o = spec['opts']
    bm = bmesh.new()
    parts = {}
    for part, fn in (('legs', legs), ('torso', torso), ('arms', arms), ('head', head)):
        before = set(bm.verts)
        fn(bm, o)
        parts[part] = [v for v in bm.verts if v not in before]
    # new bmesh verts carry no valid index until this (all weights went to one vertex before)
    bm.verts.index_update()
    parts = {k: [v.index for v in vs] for k, vs in parts.items()}
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    orient_open_shells()
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new('SK_Fig_' + name)
    bm.to_mesh(me)
    bm.free()
    for slot in ('Skin', 'Hair', 'Top', 'Bottom', 'Shoes', 'Accent'):
        mname = '%s_%s' % (name, slot)
        m = bpy.data.materials.get(mname) or bpy.data.materials.new(mname)
        m.use_nodes = True
        bsdf = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
        col = spec['colors'][slot]
        bsdf.inputs['Base Color'].default_value = col + (1,)
        m.diffuse_color = col + (1,)
        me.materials.append(m)
    ob = bpy.data.objects.new('SK_Fig_' + name, me)
    sc.collection.objects.link(ob)
    skin(ob, arm, parts)
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    print('SK_Fig_%s %d tris' % (name, tris))
    return ob


# ------------------------------------------------------------------ skinning
def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (p - (a + ab * t)).length


def allowed_for(part, p):
    side = 'r' if p.y > 0 else 'l'
    if part == 'legs':
        if p.z < 12 and (p.x > 3 or p.z < 7):
            return ['foot_' + side, 'ball_' + side, 'calf_' + side]
        return ['pelvis', 'thigh_' + side, 'calf_' + side]
    if part == 'torso':
        if p.z < 102:
            return ['pelvis', 'thigh_' + side, 'spine_01'] if p.z > 70 or abs(p.y) < 4 else ['thigh_' + side, 'calf_' + side]
        if p.z > 145:
            return ['spine_03', 'neck_01', 'head']
        return ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'clavicle_' + side]
    if part == 'arms':
        return ['spine_03', 'clavicle_' + side, 'upperarm_' + side, 'lowerarm_' + side, 'hand_' + side]
    return ['neck_01', 'head']


def skin(ob, arm, parts):
    ob.parent = arm
    mod = ob.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm
    groups = {}
    for part, idx in parts.items():
        for i in idx:
            v = ob.data.vertices[i]
            p = U(v.co)
            cand = sorted((seg_dist(p, *SEGS[n]), n) for n in allowed_for(part, p))
            best = cand[:2]
            ws = [1.0 / (max(d, 0.5) ** 4) for d, _n in best]
            tot = sum(ws)
            for (d, n), w in zip(best, ws):
                g = groups.get(n) or ob.vertex_groups.new(name=n)
                groups[n] = g
                g.add([i], w / tot, 'REPLACE')


def export_mesh(arm, ob):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, ob.name + '.fbx'), use_selection=True, apply_scale_options='FBX_SCALE_UNITS',
                             object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X',
                             armature_nodetype='NULL', mesh_smooth_type='FACE', bake_space_transform=True, bake_anim=False)


def build(names=None):
    sc = setup_scene()
    arm = build_armature(sc)
    obs = {}
    for name in (names or FIGURES):
        obs[name] = build_figure(sc, name, FIGURES[name], arm)
    return sc, arm, obs


if __name__ == '__main__':
    want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, arm, obs = build(want)
    for ob in obs.values():
        export_mesh(arm, ob)
    print('figures exported', sorted(obs))
