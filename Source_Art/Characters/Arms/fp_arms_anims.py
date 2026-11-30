"""First-person arm animations (runs inside Blender; rebuilds the rig with fp_arms.py first).
Poses are written as hand targets in camera space (Unreal cm: wrist position, hand forward, back-of-hand up) plus finger
curls; an analytic two-bone IK places the elbow, so every key is an exact FK pose and nothing needs baking.
Each animation starts and ends with the arms low out of view (the arms are only shown while an action plays).
Exports one armature-only FBX per action: A_FP_<Name>.fbx (30 fps)."""
import bpy, math, os
from mathutils import Vector, Matrix, Quaternion

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Characters\Arms"
G = {'__name__': 'fp_arms'}
exec(open(os.path.join(HERE, 'fp_arms.py'), encoding='utf-8').read(), G)
B, side_point = G['B'], G['side_point']
OUT = G['OUT']
FPS = 30


def V(*a):
    return Vector(a)


# ------------------------------------------------------------------ pose maths
def frame_matrix(head, y_dir, z_hints):
    """Armature-space matrix (Blender) of a bone whose Y axis is y_dir and Z axis leans to the first usable hint (Unreal space).
    A hint nearly parallel to the bone collapsed the frame (the radio arm rendered as a flat streak), so fall through."""
    y = B(y_dir).normalized()
    z = None
    for hint in list(z_hints) + [Vector((0, 0, 1)), Vector((1, 0, 0))]:
        h = B(hint)
        perp = h - y * h.dot(y)
        if perp.length > 0.3 * max(h.length, 1e-6):
            z = perp.normalized()
            break
    x = y.cross(z).normalized()
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = B(head)
    return m


def solve_elbow(s, w, l1, l2, pole):
    d = w - s
    dist = min(d.length, l1 + l2 - 0.05)
    w = s + d.normalized() * dist
    a = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    h = math.sqrt(max(l1 * l1 - a * a, 0.0))
    n = d.normalized()
    p = (pole - n * pole.dot(n)).normalized()
    return s + n * a + p * h, w


FINGERS = ('thumb', 'index', 'middle', 'ring', 'pinky')


class Rig:
    def __init__(self, arm):
        self.arm = arm
        self.pb = arm.pose.bones
        rest = arm.data.bones
        self.len = {}
        for side in 'rl':
            for n in ('upperarm', 'lowerarm'):
                self.len['%s_%s' % (n, side)] = rest['%s_%s' % (n, side)].length
        for b in self.pb:
            b.rotation_mode = 'QUATERNION'

    def set_arm(self, side, wrist, fwd, up, pole=None):
        s = side_point(G['SHOULDER'], side)
        pole = pole or Vector((0.0, 1.0 if side == 'r' else -1.0, -1.0))
        e, w = solve_elbow(s, Vector(wrist), self.len['upperarm_' + side], self.len['lowerarm_' + side], pole)
        fwd, up = Vector(fwd).normalized(), Vector(up)
        n = (w - s).normalized()
        bend = (e - s) - n * (e - s).dot(n)          # the elbow's bend direction, perpendicular to both segments
        for name, head, ydir, zh in (('upperarm', s, e - s, (up, bend)), ('lowerarm', e, w - e, (up, bend)), ('hand', w, fwd, (up,))):
            pb = self.pb['%s_%s' % (name, side)]
            pb.matrix = frame_matrix(head, ydir, zh)
            bpy.context.view_layer.update()

    def set_fingers(self, side, curls):
        """curls: {finger: (deg1, deg2, deg3)} added to the bind curl; positive closes towards the palm."""
        for f in FINGERS:
            c = curls.get(f, (0.0, 0.0, 0.0))
            for i in range(3):
                # +X rotation lifts a finger towards the back of the hand, so closing is negative
                self.pb['%s_%02d_%s' % (f, i + 1, side)].rotation_quaternion = Quaternion((1, 0, 0), math.radians(-c[i]))

    def key(self, frame, sides='rl'):
        for side in sides:
            for b in self.pb:
                if b.name.endswith('_' + side):
                    b.keyframe_insert('rotation_quaternion', frame=frame)
                    if b.name.startswith('upperarm'):
                        b.keyframe_insert('location', frame=frame)


# ------------------------------------------------------------------ pose library (right hand; mirror() makes the left)
def mirror(p):
    w, f, u = p
    return ((w[0], -w[1], w[2]), (f[0], -f[1], f[2]), (u[0], -u[1], u[2]))


# The view (90 deg horizontal FOV, 16:9) shows about 29 deg below the centre: wrists at -12..-20 deg read well.
POSES = {
    'low':        ((12, 21, -62), (0.55, -0.05, -0.83), (0.8, 0.1, 0.55)),
    'reach':      ((42, 5, -12), (0.95, -0.15, -0.25), (0.25, 0.05, 0.97)),
    'carry':      ((30, 12, -20), (0.9, -0.3, -0.3), (0.3, 0.25, 0.92)),
    'fist_up':    ((34, 7, -12), (0.95, -0.15, 0.1), (0.05, 0.97, 0.2)),      # palm facing in, thumb on top
    'fist_fwd':   ((44, 4, -12), (0.97, -0.1, 0.05), (0.05, 0.97, 0.2)),
    'mouth':      ((22, 5, -17), (0.5, -0.35, 0.79), (0.05, 0.97, 0.2)),      # cup comes up, still fist-upright
    'mouth_tip':  ((19, 4, -14), (0.25, -0.3, 0.92), (0.05, 0.97, 0.2)),      # wrist bent back, cup tips towards the mouth
    'pour_hold':  ((40, 6, -10), (0.97, -0.15, 0.05), (0.05, 0.98, 0.15)),
    'pour_tilt':  ((42, 6, -12), (0.6, -0.15, -0.78), (0.05, 0.98, 0.15)),     # fist pitched down: the cup's mouth tips forward
    'press':      ((40, 16, -18), (0.7, 0.0, -0.71), (0.71, 0.0, 0.7)),
    'press_down': ((44, 17, -24), (0.6, 0.0, -0.8), (0.8, 0.0, 0.6)),
}
RADIO_L = {   # the radio sits in the left hand, held up and turned towards the face
    'radio_up':   ((28, -8, -9), (0.75, 0.55, 0.35), (-0.2, -0.85, 0.45)),
    'radio_sway': ((28, -8.5, -8.3), (0.74, 0.56, 0.37), (-0.22, -0.84, 0.47)),
}

OPEN = {}
REST = {f: (0, 0, 0) for f in FINGERS}
SPREAD = {'thumb': (-5, -5, 0), 'index': (-8, -6, -4), 'middle': (-8, -6, -4), 'ring': (-8, -6, -4), 'pinky': (-8, -6, -4)}
GRIP = {'thumb': (35, 40, 30), 'index': (55, 70, 45), 'middle': (58, 72, 45), 'ring': (60, 72, 45), 'pinky': (62, 70, 45)}
LIGHTER = {'thumb': (0, 5, 0), 'index': (55, 65, 40), 'middle': (60, 70, 45), 'ring': (62, 72, 45), 'pinky': (64, 70, 45)}
STRIKE = dict(LIGHTER, thumb=(25, 45, 35))
FLAT = {'thumb': (-5, 0, 0), 'index': (-6, -8, -6), 'middle': (-6, -8, -6), 'ring': (-6, -8, -6), 'pinky': (-6, -8, -6)}


def pose(rig, side, name, curls):
    w, f, u = POSES[name] if name in POSES else RADIO_L[name]
    if side == 'l' and name in POSES:
        w, f, u = mirror((w, f, u))
    rig.set_arm(side, w, f, u)
    rig.set_fingers(side, curls)


# ------------------------------------------------------------------ actions: list of (frame, {side: (pose, curls)})
ACTIONS = {
    # reach to an item in front, close the hand, pull it back and drop out of view
    'Pickup': [(0, {'r': ('low', REST), 'l': ('low', REST)}),
               (9, {'r': ('reach', SPREAD)}),
               (13, {'r': ('reach', GRIP)}),
               (22, {'r': ('carry', GRIP)}),
               (32, {'r': ('low', GRIP), 'l': ('low', REST)})],
    # bring the lighter up, push it forward into the stove, strike with the thumb, pull back
    'LightFire': [(0, {'r': ('low', LIGHTER), 'l': ('low', REST)}),
                  (10, {'r': ('fist_up', LIGHTER)}),
                  (20, {'r': ('fist_fwd', LIGHTER)}),
                  (24, {'r': ('fist_fwd', STRIKE)}),
                  (28, {'r': ('fist_fwd', LIGHTER)}),
                  (31, {'r': ('fist_fwd', STRIKE)}),
                  (40, {'r': ('fist_fwd', LIGHTER)}),
                  (50, {'r': ('low', LIGHTER), 'l': ('low', REST)})],
    # cup or can to the mouth, tip it, hold, lower
    'Drink': [(0, {'r': ('low', GRIP), 'l': ('low', REST)}),
              (14, {'r': ('mouth', GRIP)}),
              (22, {'r': ('mouth_tip', GRIP)}),
              (44, {'r': ('mouth_tip', GRIP)}),
              (52, {'r': ('mouth', GRIP)}),
              (66, {'r': ('low', GRIP), 'l': ('low', REST)})],
    # hold the cup out over the frozen seam and tip it for the length of the hold (2.5 s)
    'Pour': [(0, {'r': ('low', GRIP), 'l': ('low', REST)}),
             (10, {'r': ('pour_hold', GRIP)}),
             (22, {'r': ('pour_tilt', GRIP)}),
             (62, {'r': ('pour_tilt', GRIP)}),
             (68, {'r': ('pour_hold', GRIP)}),
             (78, {'r': ('low', GRIP), 'l': ('low', REST)})],
    # radio: raise to the face (0.5 s), a gentle hold loop, lower again
    'RadioRaise': [(0, {'l': ('low', GRIP), 'r': ('low', REST)}),
                   (15, {'l': ('radio_up', GRIP), 'r': ('low', REST)})],
    'RadioHold': [(0, {'l': ('radio_up', GRIP), 'r': ('low', REST)}),
                  (30, {'l': ('radio_sway', GRIP)}),
                  (60, {'l': ('radio_up', GRIP), 'r': ('low', REST)})],
    'RadioLower': [(0, {'l': ('radio_up', GRIP), 'r': ('low', REST)}),
                   (15, {'l': ('low', GRIP), 'r': ('low', REST)})],
    # hands on the bed edge, lean in (the sleep fade covers the rest)
    'LieDown': [(0, {'r': ('low', REST), 'l': ('low', REST)}),
                (14, {'r': ('press', FLAT), 'l': ('press', FLAT)}),
                (30, {'r': ('press_down', FLAT), 'l': ('press_down', FLAT)}),
                (45, {'r': ('press_down', FLAT), 'l': ('press_down', FLAT)})],
}


def build_action(rig, name, keys):
    arm = rig.arm
    act = bpy.data.actions.get('A_FP_' + name)
    if act:
        bpy.data.actions.remove(act)
    act = bpy.data.actions.new('A_FP_' + name)
    arm.animation_data_create()
    arm.animation_data.action = act
    last = {}
    for frame, sides in keys:
        for side in 'rl':
            spec = sides.get(side, last.get(side))
            if spec is None:
                continue
            last[side] = spec
            pose(rig, side, spec[0], spec[1])
        bpy.context.view_layer.update()
        rig.key(frame)
    end = keys[-1][0]
    return act, end


def export_action(arm, act, end):
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 0, end
    arm.animation_data.action = act
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, act.name + '.fbx'), use_selection=True, apply_scale_options='FBX_SCALE_UNITS',
                             object_types={'ARMATURE'}, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X',
                             armature_nodetype='NULL', bake_space_transform=True, bake_anim=True, bake_anim_use_all_actions=False,
                             bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0.0)


def run(export_meshes=True):
    sc, arm, meshes = G['build']()
    sc.render.fps = FPS
    if export_meshes:
        G['export'](arm, meshes)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    rig = Rig(arm)
    built = {}
    for name, keys in ACTIONS.items():
        act, end = build_action(rig, name, keys)
        built[name] = (act, end)
    bpy.ops.object.mode_set(mode='OBJECT')
    for name, (act, end) in built.items():
        export_action(arm, act, end)
        print('A_FP_%s  %d frames (%.2f s)' % (name, end, end / FPS))
    return sc, arm, built


if __name__ == '__main__':
    run()
