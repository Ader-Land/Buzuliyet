"""Procedural building generator (runs inside Blender, metres).

Local frame: origin at the footprint centre, floor top at z = 0, the FRONT facade on the -Y side (Blender -Y becomes
Unreal +Y after the FBX import, so an unrotated building faces south). Ridge runs along X.
Wall openings are described per side in metres along the wall (u), measured from the footprint corner.
"""
import bpy, bmesh, math, os, json, random
from mathutils import Vector

MATS = {
    'Stone': (0.45, 0.43, 0.40), 'Plaster': (0.78, 0.74, 0.66), 'Wood': (0.40, 0.27, 0.17), 'WoodDark': (0.22, 0.15, 0.10),
    'Floor': (0.45, 0.33, 0.22), 'Roof': (0.28, 0.32, 0.31), 'RoofTile': (0.55, 0.26, 0.17), 'Concrete': (0.55, 0.55, 0.53),
    'Glass': (0.05, 0.08, 0.10), 'Metal': (0.50, 0.50, 0.52), 'Awning': (0.70, 0.18, 0.15), 'Sign': (0.85, 0.85, 0.80),
    'Trim': (0.88, 0.86, 0.80),
}
ORDER = list(MATS.keys())
_mats = {}


def get_mat(name):
    if name in _mats and _mats[name].name in bpy.data.materials:
        return _mats[name]
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = MATS[name] + (1,)
    m.diffuse_color = MATS[name] + (1,)
    _mats[name] = m
    return m


class MB:
    """Mesh builder: accumulates boxes and prisms into one mesh plus convex collision boxes."""

    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.cols = []

    def _cube(self, mat):
        v = bmesh.ops.create_cube(self.bm, size=1.0)['verts']
        idx = ORDER.index(mat)
        for f in {f for p in v for f in p.link_faces}:
            f.material_index = idx
        return v

    def box(self, x0, x1, y0, y1, z0, z1, mat, col=False):
        if x1 - x0 <= 1e-4 or y1 - y0 <= 1e-4 or z1 - z0 <= 1e-4:
            return
        for p in self._cube(mat):
            p.co = (x0 + (p.co.x + .5) * (x1 - x0), y0 + (p.co.y + .5) * (y1 - y0), z0 + (p.co.z + .5) * (z1 - z0))
        if col:
            self.cols.append(('b', (x0, x1, y0, y1, z0, z1)))

    def rbox(self, x0, x1, s0, s1, t0, t1, ye, ze, ang, dr, mat, col=False):
        """Slab sloping up from an eave line (y = ye, z = ze): s along the slope, t above it; dr = +1/-1 picks the +Y/-Y rise."""
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        for p in self._cube(mat):
            x = x0 + (p.co.x + .5) * (x1 - x0)
            s = s0 + (p.co.y + .5) * (s1 - s0)
            t = t0 + (p.co.z + .5) * (t1 - t0)
            p.co = (x, ye + dr * (s * ca - t * sa), ze + s * sa + t * ca)
        if col:
            self.cols.append(('r', (x0, x1, s0, s1, t0, t1, ye, ze, ang, dr)))

    def prism_x(self, x0, x1, pts_yz, mat, col=False):
        """Convex polygon in the YZ plane extruded along X."""
        idx = ORDER.index(mat)
        a = [self.bm.verts.new((x0, y, z)) for y, z in pts_yz]
        b = [self.bm.verts.new((x1, y, z)) for y, z in pts_yz]
        fs = [self.bm.faces.new(a[::-1]), self.bm.faces.new(b)]
        n = len(pts_yz)
        for i in range(n):
            j = (i + 1) % n
            fs.append(self.bm.faces.new((a[i], a[j], b[j], b[i])))
        for f in fs:
            f.material_index = idx
        if col:
            self.cols.append(('p', (x0, x1, list(pts_yz))))

    def zbox(self, cx, cy, w, t, z0, z1, ang, mat, pivot=None):
        """Box w x t (centred at cx, cy) rotated about the vertical axis by ang degrees around pivot."""
        px, py = pivot if pivot else (cx, cy)
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        for p in self._cube(mat):
            x = cx + p.co.x * w
            y = cy + p.co.y * t
            dx, dy = x - px, y - py
            p.co = (px + dx * ca - dy * sa, py + dx * sa + dy * ca, z0 + (p.co.z + .5) * (z1 - z0))

    def cyl(self, cx, cy, z0, z1, r, mat, seg=10, col=False):
        idx = ORDER.index(mat)
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=z1 - z0)
        for p in res['verts']:
            p.co = (cx + p.co.x, cy + p.co.y, (z0 + z1) / 2 + p.co.z)
        for f in {f for p in res['verts'] for f in p.link_faces}:
            f.material_index = idx
        if col:
            self.cols.append(('b', (cx - r, cx + r, cy - r, cy + r, z0, z1)))

    def finish(self, export_dir=None, uv=True):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for n in ORDER:
            me.materials.append(get_mat(n))
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        objs = [ob]
        if uv:
            bpy.context.view_layer.objects.active = ob
            bpy.ops.object.select_all(action='DESELECT')
            ob.select_set(True)
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.cube_project(cube_size=1.0)
            bpy.ops.object.mode_set(mode='OBJECT')
        for i, (kind, a) in enumerate(self.cols, 1):
            c = MB('UCX_%s_%02d' % (self.name, i))
            if kind == 'b':
                c.box(*a, 'Stone')
            elif kind == 'r':
                c.rbox(*a, 'Stone')
            else:
                c.prism_x(a[0], a[1], a[2], 'Stone')
            bmesh.ops.recalc_face_normals(c.bm, faces=c.bm.faces)
            m2 = bpy.data.meshes.new(c.name)
            c.bm.to_mesh(m2)
            c.bm.free()
            m2.materials.append(get_mat('Stone'))
            o2 = bpy.data.objects.new(c.name, m2)
            bpy.context.scene.collection.objects.link(o2)
            objs.append(o2)
        if export_dir:
            bpy.ops.object.select_all(action='DESELECT')
            for o in objs:
                o.select_set(True)
            bpy.context.view_layer.objects.active = objs[0]
            bpy.ops.export_scene.fbx(filepath=os.path.join(export_dir, self.name + '.fbx'), use_selection=True,
                                     apply_scale_options="FBX_SCALE_ALL", object_types={'MESH'}, mesh_smooth_type='FACE',
                                     add_leaf_bones=False)
        return objs


# =============================================================================================== walls
T = 0.30          # outer wall thickness
INNER_T = 0.15
H1 = 2.6          # storey height (floor top to floor top)
PLINTH_TOP = 0.9  # stone plinth height on the ground floor
SKIRT = 1.3       # foundation skirt below the floor so buildings sit on sloping ground


def wbox(m, side, r, u0, u1, d0, d1, za, zb, mat, col=False):
    """Box on a wall: u along the wall from the footprint corner, d = depth from the OUTER face inwards (negative = outside)."""
    x0, x1, y0, y1 = r
    if side == 'front':
        m.box(x0 + u0, x0 + u1, y0 + d0, y0 + d1, za, zb, mat, col)
    elif side == 'back':
        m.box(x0 + u0, x0 + u1, y1 - d1, y1 - d0, za, zb, mat, col)
    elif side == 'left':
        m.box(x0 + d0, x0 + d1, y0 + u0, y0 + u1, za, zb, mat, col)
    else:
        m.box(x1 - d1, x1 - d0, y0 + u0, y0 + u1, za, zb, mat, col)


def side_len(side, r):
    x0, x1, y0, y1 = r
    return (x1 - x0) if side in ('front', 'back') else (y1 - y0)


def O(kind, u, w=None, **kw):
    d = dict(kind=kind, u=u)
    if w is not None:
        d['w'] = w
    d.update(kw)
    return d


DEFAULTS = {
    'window': dict(w=1.0, h=1.25, sill=0.95),
    'smallwindow': dict(w=0.6, h=0.7, sill=1.4),
    'door': dict(w=1.0, h=2.15, sill=0.0),
    'doubledoor': dict(w=1.8, h=2.2, sill=0.0),
    'shopfront': dict(w=2.6, h=2.1, sill=0.45),
    'strip': dict(w=2.4, h=1.2, sill=0.95),
    'garage': dict(w=3.6, h=2.8, sill=0.0),
    'plainhole': dict(w=1.0, h=2.1, sill=0.0),
}


def resolve(o):
    d = dict(DEFAULTS[o['kind']])
    d.update(o)
    d['u0'] = d['u'] - d['w'] / 2
    d['u1'] = d['u'] + d['w'] / 2
    d['zb'] = d['sill']
    d['zt'] = d['sill'] + d['h']
    return d


def build_wall(m, side, r, z0, z1, openings, ground, thick=T, wall_mat='Plaster', plinth=True, rng=None, shutters=True,
               frame_mat='Trim', gable_extra=None):
    """One wall of one storey, with its openings and the detail around them."""
    x0, x1, y0, y1 = r
    L = side_len(side, r)
    start, end = (0.0, L) if side in ('front', 'back') else (T, L - T)
    ops = sorted([resolve(o) for o in openings], key=lambda d: d['u0'])

    def piece(u0, u1, za, zb):
        if u1 - u0 < 1e-3 or zb - za < 1e-3:
            return
        if ground and plinth and za < PLINTH_TOP:
            zs = min(zb, PLINTH_TOP)
            wbox(m, side, r, u0, u1, -0.04, thick, za, zs, 'Stone', True)
            if zb > PLINTH_TOP:
                wbox(m, side, r, u0, u1, 0.0, thick, PLINTH_TOP, zb, wall_mat, True)
        else:
            wbox(m, side, r, u0, u1, 0.0, thick, za, zb, wall_mat, True)

    cur = start
    for o in ops:
        piece(cur, o['u0'], z0, z1)
        piece(o['u0'], o['u1'], z0, z0 + o['zb'])
        piece(o['u0'], o['u1'], z0 + o['zt'], z1)
        cur = o['u1']
    piece(cur, end, z0, z1)

    # eave band (visible timber plate on top of each storey)
    wbox(m, side, r, start, end, -0.05, thick + 0.02, z1 - 0.12, z1, 'WoodDark')

    for o in ops:
        zb, zt = z0 + o['zb'], z0 + o['zt']
        u0, u1 = o['u0'], o['u1']
        k = o['kind']
        if k in ('window', 'smallwindow'):
            wbox(m, side, r, u0, u1, thick * 0.45, thick * 0.55, zb, zt, 'Glass')
            for (a, b, c, d) in ((u0, u1, zb, zb + 0.06), (u0, u1, zt - 0.06, zt), (u0, u0 + 0.06, zb, zt), (u1 - 0.06, u1, zb, zt)):
                wbox(m, side, r, a, b, thick * 0.3, thick * 0.7, c, d, frame_mat)
            if k == 'window':
                wbox(m, side, r, (u0 + u1) / 2 - 0.025, (u0 + u1) / 2 + 0.025, thick * 0.35, thick * 0.65, zb, zt, frame_mat)
                wbox(m, side, r, u0, u1, thick * 0.35, thick * 0.65, (zb + zt) / 2 - 0.02, (zb + zt) / 2 + 0.02, frame_mat)
            wbox(m, side, r, u0 - 0.08, u1 + 0.08, -0.1, 0.05, zb - 0.06, zb, 'Stone')                # sill
            wbox(m, side, r, u0 - 0.1, u1 + 0.1, -0.04, 0.02, zt, zt + 0.1, 'Stone')                    # lintel
            if shutters and k == 'window' and (rng is None or rng.random() < 0.8):
                closed = rng is not None and rng.random() < 0.18
                sw = (u1 - u0) / 2
                if closed:
                    wbox(m, side, r, u0, u0 + sw, -0.05, -0.01, zb, zt, 'WoodDark')
                    wbox(m, side, r, u0 + sw, u1, -0.05, -0.01, zb, zt, 'WoodDark')
                else:
                    wbox(m, side, r, u0 - sw - 0.03, u0 - 0.03, -0.05, -0.01, zb, zt, 'WoodDark')
                    wbox(m, side, r, u1 + 0.03, u1 + sw + 0.03, -0.05, -0.01, zb, zt, 'WoodDark')
        elif k in ('door', 'doubledoor'):
            for (a, b, c, d) in ((u0 - 0.07, u0, z0, zt + 0.07), (u1, u1 + 0.07, z0, zt + 0.07), (u0 - 0.07, u1 + 0.07, zt, zt + 0.07)):
                wbox(m, side, r, a, b, -0.03, thick + 0.03, c, d, frame_mat)
            wbox(m, side, r, u0 - 0.12, u1 + 0.12, -0.12, 0.02, zt + 0.07, zt + 0.15, 'Stone')
            wbox(m, side, r, u0, u1, -0.05, thick + 0.05, z0 - 0.02, z0 + 0.04, 'Stone')                 # threshold
        elif k == 'shopfront':
            wbox(m, side, r, u0, u1, thick * 0.45, thick * 0.55, zb, zt, 'Glass')
            n = max(2, int(round((u1 - u0) / 0.9)))
            for i in range(n + 1):
                uu = u0 + (u1 - u0) * i / n
                wbox(m, side, r, uu - 0.03, uu + 0.03, thick * 0.25, thick * 0.75, zb, zt, 'Metal')
            wbox(m, side, r, u0, u1, thick * 0.25, thick * 0.75, zt - 0.05, zt + 0.02, 'Metal')
            wbox(m, side, r, u0, u1, thick * 0.25, thick * 0.75, zb - 0.03, zb + 0.03, 'Metal')
        elif k == 'garage':
            slats = int(o['h'] / 0.16)
            for i in range(slats):
                wbox(m, side, r, u0, u1, thick * 0.4, thick * 0.55, zb + i * 0.16, zb + i * 0.16 + 0.13, 'Metal')
            for (a, b) in ((u0 - 0.1, u0), (u1, u1 + 0.1)):
                wbox(m, side, r, a, b, -0.05, thick + 0.05, zb, zt + 0.1, 'Concrete')
            wbox(m, side, r, u0 - 0.1, u1 + 0.1, -0.05, thick + 0.05, zt, zt + 0.12, 'Concrete')
        elif k == 'strip':
            wbox(m, side, r, u0, u1, thick * 0.45, thick * 0.55, zb, zt, 'Glass')
            n = max(2, int(round((u1 - u0) / 1.2)))
            for i in range(n + 1):
                uu = u0 + (u1 - u0) * i / n
                wbox(m, side, r, uu - 0.03, uu + 0.03, thick * 0.3, thick * 0.7, zb, zt, 'Trim')
            wbox(m, side, r, u0, u1, thick * 0.3, thick * 0.7, zb - 0.04, zb + 0.04, 'Trim')
            wbox(m, side, r, u0, u1, thick * 0.3, thick * 0.7, zt - 0.04, zt + 0.04, 'Trim')
            wbox(m, side, r, u0 - 0.06, u1 + 0.06, -0.08, 0.04, zb - 0.07, zb - 0.03, 'Stone')
    return ops


def foundation(m, r):
    x0, x1, y0, y1 = r
    m.box(x0 - 0.04, x1 + 0.04, y0 - 0.04, y1 + 0.04, -SKIRT, -0.05, 'Stone', True)


def floor_slab(m, r, z, thick=0.2, hole=None, mat='Floor'):
    """Interior floor with top at z; hole = (x0, x1, y0, y1) cut for a staircase."""
    x0, x1, y0, y1 = r
    ix0, ix1, iy0, iy1 = x0 + T, x1 - T, y0 + T, y1 - T
    if not hole:
        m.box(ix0, ix1, iy0, iy1, z - thick, z, mat, True)
        return
    hx0, hx1, hy0, hy1 = hole
    m.box(ix0, hx0, iy0, iy1, z - thick, z, mat, True)
    m.box(hx1, ix1, iy0, iy1, z - thick, z, mat, True)
    m.box(hx0, hx1, iy0, hy0, z - thick, z, mat, True)
    m.box(hx0, hx1, hy1, iy1, z - thick, z, mat, True)


def partition(m, axis, pos, r, z0, z1, gaps, mat='Plaster'):
    """Interior wall: axis 'x' means a wall at x = pos running along Y; gaps = [(u0, u1)] door openings in absolute coordinates."""
    x0, x1, y0, y1 = r
    if axis == 'x':
        a, b = y0 + T, y1 - T
    else:
        a, b = x0 + T, x1 - T
    cuts = sorted(gaps)
    cur = a
    segs = []
    for (g0, g1) in cuts:
        segs.append((cur, g0, z0, z1))
        segs.append((g0, g1, z0 + 2.1, z1))
        cur = g1
    segs.append((cur, b, z0, z1))
    for (s0, s1, za, zb) in segs:
        if axis == 'x':
            m.box(pos - INNER_T / 2, pos + INNER_T / 2, s0, s1, za, zb, mat, True)
        else:
            m.box(s0, s1, pos - INNER_T / 2, pos + INNER_T / 2, za, zb, mat, True)


def stairs(m, x_start, y_start, direction, width, rise_total, steps=14, mat='Wood', z_base=0.0):
    """Straight staircase climbing along +Y (direction=+1) or -Y from (x_start, y_start); x spans width."""
    rise = rise_total / steps
    tread = 0.27
    for i in range(steps):
        ya = y_start + direction * i * tread
        yb = y_start + direction * (i + 1) * tread
        m.box(x_start, x_start + width, min(ya, yb), max(ya, yb), z_base, z_base + (i + 1) * rise, mat, True)


# =============================================================================================== roofs
def gable_roof(m, r, z_top, ang=30.0, mat='Roof', over_front=0.6, over_side=0.35, thick=0.14, ridge_cap=True):
    """Gable roof with the ridge along X. Returns the ridge height."""
    x0, x1, y0, y1 = r
    D = y1 - y0
    a = math.radians(ang)
    run = D / 2
    smax = run / math.cos(a) + 0.03
    rx0, rx1 = x0 - over_side, x1 + over_side
    s0 = -over_front / math.cos(a)
    ymid = (y0 + y1) / 2
    zr = z_top + run * math.tan(a)
    # the two slopes
    m.rbox(rx0, rx1, s0, smax, 0.0, thick, y0, z_top, ang, +1, mat, True)
    m.rbox(rx0, rx1, s0, smax, 0.0, thick, y1, z_top, ang, -1, mat, True)
    # fascia boards along the eaves and barge boards on the gables
    m.rbox(rx0, rx1, s0, s0 + 0.04, -0.14, thick + 0.04, y0, z_top, ang, +1, 'Trim')
    m.rbox(rx0, rx1, s0, s0 + 0.04, -0.14, thick + 0.04, y1, z_top, ang, -1, 'Trim')
    for xe in (rx0, rx1 - 0.05):
        m.rbox(xe, xe + 0.05, s0, smax, -0.03, thick + 0.05, y0, z_top, ang, +1, 'Trim')
        m.rbox(xe, xe + 0.05, s0, smax, -0.03, thick + 0.05, y1, z_top, ang, -1, 'Trim')
    if ridge_cap:
        top = zr + thick / math.cos(a)
        m.prism_x(rx0, rx1, [(ymid - 0.28, top - 0.28 * math.tan(a) + 0.01), (ymid + 0.28, top - 0.28 * math.tan(a) + 0.01), (ymid, top + 0.08)], 'Metal' if mat == 'Roof' else mat)
    # gable triangles of plaster under the roof, on both ends
    for gx in (x0, x1 - T):
        m.prism_x(gx, gx + T, [(y0, z_top), (y1, z_top), (ymid, zr + 0.02)], 'Plaster', True)
    # ceiling closing the attic
    m.box(x0 + T, x1 - T, y0 + T, y1 - T, z_top, z_top + 0.1, 'Plaster', True)
    return zr


def roof_height_at(y, r, z_top, ang):
    x0, x1, y0, y1 = r
    ymid = (y0 + y1) / 2
    return z_top + (ymid - abs(y - ymid) - y0) * math.tan(math.radians(ang)) if y0 <= y <= y1 else z_top


def flat_roof(m, r, z_top, parapet=0.6, mat='Concrete'):
    x0, x1, y0, y1 = r
    m.box(x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, z_top, z_top + 0.25, mat, True)
    for (a, b, c, d) in ((x0, x1, y0, y0 + 0.25), (x0, x1, y1 - 0.25, y1), (x0, x0 + 0.25, y0, y1), (x1 - 0.25, x1, y0, y1)):
        m.box(a, b, c, d, z_top + 0.25, z_top + 0.25 + parapet, 'Plaster', True)
        m.box(a - 0.04, b + 0.04, c - 0.04, d + 0.04, z_top + 0.25 + parapet, z_top + 0.32 + parapet, 'Stone')
    return z_top + 0.25


def mono_roof(m, r, z_top, ang=12.0, mat='Roof', over=0.4, thick=0.12):
    x0, x1, y0, y1 = r
    D = y1 - y0
    a = math.radians(ang)
    smax = D / math.cos(a) + over
    m.rbox(x0 - over, x1 + over, -over, smax, 0.0, thick, y0, z_top, ang, +1, mat, True)
    return z_top + D * math.tan(a)


def chimney(m, x, y, z0, z1, w=0.55):
    m.box(x - w / 2, x + w / 2, y - w / 2, y + w / 2, max(z0, 0.0), z1, 'Stone', True)
    m.box(x - w / 2 - 0.06, x + w / 2 + 0.06, y - w / 2 - 0.06, y + w / 2 + 0.06, z1, z1 + 0.1, 'Concrete')
    m.box(x - w / 2 + 0.05, x + w / 2 - 0.05, y - w / 2 + 0.05, y + w / 2 - 0.05, z1 + 0.1, z1 + 0.14, 'WoodDark')


def stovepipe(m, x, y, z0, z1):
    m.cyl(x, y, z0, z1, 0.065, 'Metal', 10, False)
    m.cyl(x, y, z1 - 0.02, z1 + 0.04, 0.11, 'Metal', 10, False)
    m.cyl(x, y, z1 + 0.04, z1 + 0.09, 0.05, 'Metal', 8, False)


def porch(m, r, side, u_center, width=2.0, depth=1.4, roof=True):
    """Flush stone landing with three shallow steps (each at most 19 cm) and an optional pent roof on two posts.
    The steps reach far below the floor so they never float on sloping ground; the lower ones are buried when the ground is higher."""
    x0, x1, y0, y1 = r
    u0, u1 = u_center - width / 2, u_center + width / 2
    if side == 'front':
        m.box(x0 + u0, x0 + u1, y0 - depth, y0 - 0.04, -1.4, 0.0, 'Stone', True)
        for i in range(3):
            ya, yb = y0 - depth - 0.36 * (i + 1), y0 - depth - 0.36 * i
            m.box(x0 + u0 - 0.1 * (i + 1), x0 + u1 + 0.1 * (i + 1), ya, yb, -1.4, -0.19 * (i + 1), 'Stone', True)
        if roof:
            for ux in (u0 + 0.05, u1 - 0.05):
                m.box(x0 + ux - 0.06, x0 + ux + 0.06, y0 - depth + 0.1, y0 - depth + 0.22, 0.0, 2.3, 'WoodDark', True)
            ang = 10
            m.rbox(x0 + u0 - 0.3, x0 + u1 + 0.3, -0.1, (depth + 0.05) / math.cos(math.radians(ang)) + 0.2, 0.0, 0.08, y0 - depth - 0.1, 2.32, ang, +1, 'Roof')
    elif side == 'back':
        m.box(x0 + u0, x0 + u1, y1 + 0.04, y1 + depth, -1.4, 0.0, 'Stone', True)
        m.box(x0 + u0 - 0.2, x0 + u1 + 0.2, y1 + depth, y1 + depth + 0.4, -1.4, -0.19, 'Stone', True)


def balcony(m, r, side, u0, u1, z, depth=1.2, rail=1.0):
    x0, x1, y0, y1 = r
    if side != 'front':
        return
    m.box(x0 + u0, x0 + u1, y0 - depth, y0, z - 0.15, z, 'Concrete', True)
    m.box(x0 + u0, x0 + u1, y0 - depth, y0 - depth + 0.04, z, z + rail, 'Metal')
    for i in range(int((u1 - u0) / 0.12) + 1):
        xx = x0 + u0 + i * 0.12
        m.box(xx - 0.01, xx + 0.01, y0 - depth, y0 - depth + 0.02, z, z + rail, 'Metal')
    for xx in (x0 + u0, x0 + u1 - 0.04):
        m.box(xx, xx + 0.04, y0 - depth, y0, z, z + rail, 'Metal')
    m.box(x0 + u0, x0 + u1, y0 - depth, y0 - depth + 0.06, z + rail, z + rail + 0.04, 'Metal')


def water_tank(m, x, y, z):
    m.cyl(x, y, z, z + 1.1, 0.55, 'Metal', 14, True)
    m.box(x - 0.8, x + 0.8, y - 0.8, y + 0.8, z - 0.1, z, 'Concrete')


def dish(m, x, y, z, yaw_dir=-1):
    m.box(x - 0.02, x + 0.02, y - 0.02, y + 0.02, z, z + 0.5, 'Metal')
    m.box(x - 0.28, x + 0.28, y - 0.03 + yaw_dir * 0.15, y + 0.03 + yaw_dir * 0.15, z + 0.4, z + 0.85, 'Trim')


def sign_band(m, r, side, u0, u1, z, h=0.7, depth=0.1):
    wbox(m, side, r, u0, u1, -depth, 0.0, z, z + h, 'Sign')
    wbox(m, side, r, u0 - 0.04, u1 + 0.04, -depth - 0.02, 0.0, z - 0.04, z, 'Metal')
    wbox(m, side, r, u0 - 0.04, u1 + 0.04, -depth - 0.02, 0.0, z + h, z + h + 0.04, 'Metal')


def awning(m, r, side, u0, u1, z_top, depth=1.3, drop=0.5):
    x0, x1, y0, y1 = r
    if side == 'front':
        m.prism_x(x0 + u0, x0 + u1, [(y0, z_top), (y0 - depth, z_top - drop), (y0 - depth, z_top - drop - 0.04), (y0, z_top - 0.04)], 'Awning')
        for ux in (u0 + 0.05, u1 - 0.05):
            m.box(x0 + ux - 0.015, x0 + ux + 0.015, y0 - depth, y0 - depth + 0.03, z_top - drop - 1.3, z_top - drop, 'Metal')


def build_meta(name, r, front_doors):
    x0, x1, y0, y1 = r
    return dict(name=name, W=x1 - x0, D=y1 - y0, doors=front_doors)


def cone(m, cx, cy, z0, z1, r0, r1, mat, seg=16, col=False):
    res = bmesh.ops.create_cone(m.bm, cap_ends=True, segments=seg, radius1=r0, radius2=r1, depth=z1 - z0)
    idx = ORDER.index(mat)
    for p in res['verts']:
        p.co = (cx + p.co.x, cy + p.co.y, (z0 + z1) / 2 + p.co.z)
    for f in {f for p in res['verts'] for f in p.link_faces}:
        f.material_index = idx
    if col:
        r = max(r0, r1)
        m.cols.append(('b', (cx - r, cx + r, cy - r, cy + r, z0, z1)))


def dome(m, cx, cy, z, r, mat, seg=20):
    res = bmesh.ops.create_uvsphere(m.bm, u_segments=seg, v_segments=12, radius=r)
    idx = ORDER.index(mat)
    dele = [p for p in res['verts'] if p.co.z < -0.01]
    for p in res['verts']:
        p.co = (cx + p.co.x, cy + p.co.y, z + max(p.co.z, 0.0))
    for f in {f for p in res['verts'] for f in p.link_faces}:
        f.material_index = idx
    m.cols.append(('b', (cx - r, cx + r, cy - r, cy + r, z, z + r * 0.9)))


def timber_frame(m, side, r, z0, z1, u0, u1, spacing=1.3):
    """Decorative half-timbering: posts and rails on the outer face."""
    n = max(1, int((u1 - u0) / spacing))
    for i in range(n + 1):
        uu = u0 + (u1 - u0) * i / n
        wbox(m, side, r, uu - 0.05, uu + 0.05, -0.06, 0.0, z0, z1, 'WoodDark')
    for zz in (z0, (z0 + z1) / 2, z1 - 0.1):
        wbox(m, side, r, u0, u1, -0.06, 0.0, zz, zz + 0.1, 'WoodDark')
