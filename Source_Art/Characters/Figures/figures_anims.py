"""Figure animations (Phase 8.C; runs headless after figures.py builds the rig, or on its own:
blender.exe -b --factory-startup --python figures_anims.py -- [Walk Idle ...]).
A pose is a few angles (thigh swing, knee bend, arm swing, elbow, spine lean ...) turned into bone directions in Unreal space; every bone is
aimed with its full frame (Y along the bone, Z kept in the sagittal plane as in the rest roll), so each key is an exact FK pose.
In-place cycles: the pelvis drops so the lower foot stays on the ground. Walk speed (for Sequencer moves): WALK_SPEED cm/s.
Exports one armature-only FBX per action: A_Fig_<Name>.fbx (30 fps), for SK_Figure_Skeleton."""
import bpy, math, os, sys
from mathutils import Vector, Matrix

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Characters\Figures"
FIG = globals().get('FIG')
if FIG is None:
    FIG = {'__name__': 'figures'}
    exec(open(os.path.join(HERE, 'figures.py'), encoding='utf-8').read(), FIG)
B, JOINTS, ORDER = FIG['B'], FIG['JOINTS'], FIG['ORDER']
OUT = FIG['OUT']
FPS = 30

L_THIGH = (Vector(JOINTS['thigh_r'][1]) - Vector(JOINTS['thigh_r'][0])).length
L_CALF = (Vector(JOINTS['calf_r'][1]) - Vector(JOINTS['calf_r'][0])).length
WALK_FRAMES = 32
WALK_SWING = 24.0
# two steps per cycle, each as long as the feet are apart at the widest swing
WALK_SPEED = 2 * 2 * (L_THIGH + L_CALF) * math.sin(math.radians(WALK_SWING)) / (WALK_FRAMES / FPS)


def rad(d):
    return math.radians(d)


def sag(angle_from_down):
    """Direction at an angle from straight down, forward positive (Unreal), and its forward-facing perpendicular (the rest Z)."""
    a = rad(angle_from_down)
    return Vector((math.sin(a), 0, -math.cos(a))), Vector((math.cos(a), 0, math.sin(a)))


def up_dir(lean):
    a = rad(lean)
    return Vector((math.sin(a), 0, math.cos(a))), Vector((math.cos(a), 0, -math.sin(a)))


def frame(y_dir, z_hint):
    y = B(y_dir).normalized()
    z = B(z_hint)
    x = y.cross(z).normalized()
    z = x.cross(y).normalized()
    m = Matrix((x, y, z)).transposed()
    return m


def leg_height(a, k):
    return L_THIGH * math.cos(rad(a)) + L_CALF * math.cos(rad(a - k))


def pose_dirs(p):
    """p: dict of angles -> {bone: (y_dir, z_hint)} in Unreal space, plus 'pelvis_offset'."""
    d = {}
    lean = p.get('lean', 0.0)
    for i, b in enumerate(('pelvis', 'spine_01', 'spine_02', 'spine_03')):
        d[b] = up_dir(lean * (0.4 if b == 'pelvis' else 1.0) + p.get('spine_extra', 0.0) * (i / 3))
    d['neck_01'] = up_dir(lean + p.get('head', 0.0) * 0.5 + 6)
    d['head'] = up_dir(lean + p.get('head', 0.0))
    for s in 'rl':
        sy = 1 if s == 'r' else -1
        a, k = p.get('thigh_' + s, 0.0), p.get('knee_' + s, 2.0)
        d['thigh_' + s] = sag(a)
        d['calf_' + s] = sag(a - k)
        # the foot keeps its rest slope (sole flat) plus the ankle angle; the toe stays forward
        fp = 28.0 + p.get('ankle_' + s, 0.0)
        f = rad(fp)
        d['foot_' + s] = (Vector((math.cos(f), 0, -math.sin(f))), Vector((math.sin(f), 0, math.cos(f))))
        tp = rad(p.get('toe_' + s, 0.0))
        d['ball_' + s] = (Vector((math.cos(tp), 0, -math.sin(tp))), Vector((math.sin(tp), 0, math.cos(tp))))
        sw, ab, el = p.get('arm_' + s, 3.0), p.get('abduct_' + s, 7.0), p.get('elbow_' + s, 10.0)
        ya = math.sin(rad(ab)) * sy
        up_a, hint_a = sag(sw)
        d['upperarm_' + s] = ((up_a + Vector((0, ya, 0))).normalized(), hint_a)
        lo, hint_l = sag(sw + el)
        d['lowerarm_' + s] = ((lo + Vector((0, ya * 0.4, 0))).normalized(), hint_l)
        hd, hint_h = sag(sw + el + p.get('wrist_' + s, 4.0))
        d['hand_' + s] = (hd, hint_h)
        if 'arm_dir_' + s in p:                       # gestures give explicit directions (wave, reach)
            for bone in ('upperarm', 'lowerarm', 'hand'):
                key = '%s_dir_%s' % (bone.replace('upperarm', 'arm').replace('lowerarm', 'fore'), s)
                if key in p:
                    v = Vector(p[key]).normalized()
                    hint = Vector((0, 0, 1)) if abs(v.z) < 0.7 else Vector((1, 0, 0))
                    hint = (hint - v * hint.dot(v)).normalized()
                    d['%s_%s' % (bone, s)] = (v, hint)
    rest = leg_height(0, 2.0)
    stance = max(leg_height(p.get('thigh_r', 0.0), p.get('knee_r', 2.0)), leg_height(p.get('thigh_l', 0.0), p.get('knee_l', 2.0)))
    # 'free' poses (lying) keep the pelvis where it is: there is no floor under the feet to hold
    ground = 0.0 if p.get('free') else stance - rest
    d['pelvis_offset'] = Vector(p.get('pelvis', (0, 0, 0))) + Vector((0, 0, ground + p.get('drop', 0.0)))
    return d


def apply_pose(arm, p):
    dirs = pose_dirs(p)
    pbs = arm.pose.bones
    for pb in pbs:
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
    for name in ORDER:
        if name not in dirs:
            continue
        pb = pbs[name]
        bpy.context.view_layer.update()
        if name == 'pelvis':
            t = B(Vector(JOINTS['pelvis'][0]) + dirs['pelvis_offset'])
        else:
            t = pb.matrix.translation.copy()
        y_dir, hint = dirs[name]
        pb.matrix = Matrix.Translation(t) @ frame(y_dir, hint).to_4x4()
    bpy.context.view_layer.update()


def key_all(arm, f):
    for pb in arm.pose.bones:
        pb.keyframe_insert('rotation_quaternion', frame=f)
        if pb.name == 'pelvis':
            pb.keyframe_insert('location', frame=f)


# ------------------------------------------------------------------ actions: name -> (frames, fn(t in 0..1) -> pose dict, loop)
def walk(t):
    ph = 2 * math.pi * t
    p = {'lean': 3.0, 'head': -2.0}
    for s, off in (('r', 0.0), ('l', math.pi)):
        q = ph + off
        a = WALK_SWING * math.sin(q)
        swing = max(0.0, math.cos(q))
        p['thigh_' + s] = a
        p['knee_' + s] = 5.0 + 34.0 * swing ** 1.4
        # heel strike with the toe up, push off with the toe down
        p['ankle_' + s] = -10.0 * max(0.0, math.sin(q)) ** 2 + 18.0 * max(0.0, -math.sin(q + 0.5)) ** 3
        p['arm_' + s] = -15.0 * math.sin(q)
        p['elbow_' + s] = 14.0 + 8.0 * max(0.0, -math.sin(q))
    p['pelvis'] = (0, 1.2 * math.sin(ph), 0)
    return p


def idle(t):
    ph = 2 * math.pi * t
    br = math.sin(ph)
    return {'lean': 1.0 + 0.6 * br, 'head': -1.5 - 0.8 * br, 'arm_r': 2.0 + 0.6 * br, 'arm_l': 1.5 + 0.6 * br, 'elbow_r': 9.0, 'elbow_l': 10.0,
            'knee_r': 4.0, 'knee_l': 2.0, 'pelvis': (0, 0.6 * math.sin(ph * 0.5), 0)}


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def mix(a, b, t):
    """Blend two poses key by key (numbers and vectors); keys missing on one side keep the other's value."""
    out = dict(a)
    for k, vb in b.items():
        va = a.get(k)
        if va is None or isinstance(vb, bool):
            out[k] = vb
        elif isinstance(vb, (tuple, list)):
            out[k] = tuple(x + (y - x) * t for x, y in zip(va, vb))
        else:
            out[k] = va + (vb - va) * t
    return out


def keys(t, poses):
    """poses: [(time 0-1, pose)], eased between neighbours."""
    for (t0, p0), (t1, p1) in zip(poses[:-1], poses[1:]):
        if t <= t1:
            return mix(p0, p1, ease((t - t0) / max(t1 - t0, 1e-6)))
    return poses[-1][1]


# hanging arms written as explicit directions, so a keyed gesture can blend from them (a pose without them would snap)
REST_ARMS = {'arm_dir_r': (0.05, 0.12, -0.99), 'fore_dir_r': (0.17, 0.05, -0.98), 'hand_dir_r': (0.24, 0.04, -0.97),
             'arm_dir_l': (0.05, -0.12, -0.99), 'fore_dir_l': (0.17, -0.05, -0.98), 'hand_dir_l': (0.24, -0.04, -0.97)}


def breathe(t, p, amount=0.6):
    br = math.sin(2 * math.pi * t)
    q = dict(p)
    q['lean'] = q.get('lean', 1.0) + amount * br
    q['head'] = q.get('head', -1.5) - amount * 1.2 * br
    return q


def wave(t):
    # right hand up beside the head, the forearm swinging side to side (a greeting across the square)
    sw = math.sin(2 * math.pi * t * 2)
    p = idle(t)
    p.update({'arm_dir_r': (0.15, 0.55, 0.8), 'fore_dir_r': (0.1, 0.25 + 0.35 * sw, 1.0), 'hand_dir_r': (0.1, 0.3 + 0.4 * sw, 1.0), 'head': 2.0})
    return p


def phone(t):
    # the doctor on the hospital steps: right hand at the ear, the other arm folded across the waist
    p = breathe(t, {'lean': 2.0, 'head': 6.0, 'knee_r': 8.0, 'knee_l': 2.0, 'pelvis': (0, 2.0, 0)}, 0.5)
    p.update({'arm_dir_r': (0.35, 0.35, -0.87), 'fore_dir_r': (0.2, -0.55, 0.81), 'hand_dir_r': (0.0, -0.45, 0.9),
              'arm_dir_l': (0.35, -0.2, -0.92), 'fore_dir_l': (0.55, 0.8, 0.1), 'hand_dir_l': (0.4, 0.9, 0.1)})
    return p


def gesture(t):
    # talking while standing: forearms forward, the right hand opening and turning with the words
    a = math.sin(2 * math.pi * t)
    b = math.sin(2 * math.pi * t * 2 + 1.0)
    p = breathe(t, {'lean': 2.0, 'head': 0.0}, 0.4)
    p.update({'arm_dir_r': (0.3, 0.2, -0.93), 'fore_dir_r': (0.85, 0.15 + 0.15 * a, 0.3 + 0.2 * b), 'hand_dir_r': (0.9, 0.2 + 0.2 * a, 0.35 + 0.2 * b),
              'arm_dir_l': (0.2, -0.15, -0.97), 'fore_dir_l': (0.75, -0.2, 0.05 + 0.1 * a), 'hand_dir_l': (0.85, -0.2, 0.05)})
    return p


SIT = {'thigh_r': 86.0, 'thigh_l': 84.0, 'knee_r': 88.0, 'knee_l': 82.0, 'ankle_r': -5.0, 'ankle_l': -2.0, 'lean': 6.0, 'head': -2.0}


def sit(t):
    return breathe(t, dict(SIT), 0.5)


def sit_table(t):
    # at the kitchen table: forearms resting forward on the table top, hands together (the mother's tea glass)
    a = math.sin(2 * math.pi * t)
    p = breathe(t, dict(SIT, lean=12.0, head=-6.0), 0.4)
    p.update({'arm_dir_r': (0.3, 0.12, -0.95), 'fore_dir_r': (0.97, -0.25, 0.05 + 0.03 * a), 'hand_dir_r': (0.9, -0.4, 0.0),
              'arm_dir_l': (0.3, -0.12, -0.95), 'fore_dir_l': (0.97, 0.25, 0.05 - 0.03 * a), 'hand_dir_l': (0.9, 0.4, 0.0)})
    return p


def sit_reach(t):
    # seated, the right hand goes out to the radio and back (the father turning it off)
    rest = dict(sit_table(0.0))
    out = dict(rest, lean=18.0, head=-4.0)
    out.update({'arm_dir_r': (0.8, 0.25, -0.45), 'fore_dir_r': (0.95, 0.1, -0.1), 'hand_dir_r': (0.9, 0.05, -0.3)})
    return keys(t, [(0.0, rest), (0.35, out), (0.65, out), (1.0, rest)])


def reach(t):
    # standing, a hand on someone's shoulder in front (Araz to his mother)
    rest = dict(idle(0.0), **REST_ARMS)
    out = dict(rest, lean=8.0, head=-6.0)
    out.update({'arm_dir_r': (0.6, 0.05, -0.8), 'fore_dir_r': (0.95, -0.15, -0.25), 'hand_dir_r': (0.85, -0.2, -0.5)})
    return keys(t, [(0.0, rest), (0.3, out), (1.0, out)])


def lift_shutter(t):
    # the grocer opens his shutter: crouch, grip the bottom bar, rise pushing it up over the head
    low = {'lean': 32.0, 'head': -10.0, 'thigh_r': 45.0, 'thigh_l': 35.0, 'knee_r': 70.0, 'knee_l': 62.0, 'ankle_r': -20.0, 'ankle_l': -16.0,
           'arm_dir_r': (0.75, 0.15, -0.65), 'fore_dir_r': (0.6, 0.0, -0.8), 'hand_dir_r': (0.5, 0.0, -0.85),
           'arm_dir_l': (0.75, -0.15, -0.65), 'fore_dir_l': (0.6, 0.0, -0.8), 'hand_dir_l': (0.5, 0.0, -0.85)}
    mid = {'lean': 8.0, 'head': 4.0, 'thigh_r': 10.0, 'thigh_l': 6.0, 'knee_r': 14.0, 'knee_l': 10.0,
           'arm_dir_r': (0.6, 0.2, 0.2), 'fore_dir_r': (0.2, 0.0, 1.0), 'hand_dir_r': (0.1, 0.0, 1.0),
           'arm_dir_l': (0.6, -0.2, 0.2), 'fore_dir_l': (0.2, 0.0, 1.0), 'hand_dir_l': (0.1, 0.0, 1.0)}
    top = dict(mid, lean=-3.0, head=10.0, thigh_r=0.0, thigh_l=0.0, knee_r=3.0, knee_l=3.0,
               arm_dir_r=(0.15, 0.25, 0.95), arm_dir_l=(0.15, -0.25, 0.95), fore_dir_r=(0.15, 0.05, 1.0), fore_dir_l=(0.15, -0.05, 1.0))
    down = dict(idle(0.0), **REST_ARMS)
    return keys(t, [(0.0, down), (0.18, low), (0.32, low), (0.62, mid), (0.78, top), (0.86, top), (1.0, down)])


def lie(t):
    # lying on the back (the actor is turned onto its back): legs straight, arms by the sides, slow breathing
    p = breathe(t, {'lean': 0.0, 'head': 0.0, 'knee_r': 6.0, 'knee_l': 4.0, 'ankle_r': 30.0, 'ankle_l': 28.0, 'arm_r': 2.0, 'arm_l': 2.0,
                    'elbow_r': 6.0, 'elbow_l': 6.0, 'free': True}, 0.3)
    return p


def lie_knees_up(t):
    # on the back under the tractor, knees up, both hands up at the engine
    a = math.sin(2 * math.pi * t * 2)
    p = {'lean': 0.0, 'head': -10.0, 'thigh_r': 55.0, 'thigh_l': 50.0, 'knee_r': 110.0, 'knee_l': 100.0, 'free': True,
         'arm_dir_r': (0.85, 0.3, 0.0), 'fore_dir_r': (0.4, 0.1, 0.0), 'hand_dir_r': (0.3, 0.0, 0.0),
         'arm_dir_l': (0.85, -0.3, 0.0), 'fore_dir_l': (0.4, -0.1, 0.0), 'hand_dir_l': (0.3, 0.0, 0.0)}
    # (in the lying actor's frame "forward" is up towards the engine)
    p['fore_dir_r'] = (0.9, 0.15, 0.25 + 0.2 * a)
    p['fore_dir_l'] = (0.9, -0.15, 0.2 - 0.15 * a)
    p['hand_dir_r'] = (0.95, 0.1, 0.3)
    p['hand_dir_l'] = (0.95, -0.1, 0.25)
    return p


# name -> (frames, fn(t) -> pose, loop). Non-looping actions are played once and hold their last pose in Sequencer.
ACTIONS = {
    'Walk': (WALK_FRAMES, walk, True),
    'Idle': (60, idle, True),
    'Wave': (40, wave, True),
    'Phone': (90, phone, True),
    'Gesture': (60, gesture, True),
    'Sit': (90, sit, True),
    'SitTable': (90, sit_table, True),
    'SitReach': (75, sit_reach, False),
    'Reach': (45, reach, False),
    'LiftShutter': (120, lift_shutter, False),
    'Lie': (120, lie, True),
    'LieKneesUp': (60, lie_knees_up, True),
}


def build_action(arm, name):
    frames, fn, loop = ACTIONS[name]
    act = bpy.data.actions.get('A_Fig_' + name)
    if act:
        bpy.data.actions.remove(act)
    act = bpy.data.actions.new('A_Fig_' + name)
    arm.animation_data_create()
    arm.animation_data.action = act
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    for f in range(frames + 1):
        # a loop's last key repeats its first exactly; a one-shot runs to t = 1
        apply_pose(arm, fn(((f % frames) / frames) if loop else f / frames))
        key_all(arm, f)
    bpy.ops.object.mode_set(mode='OBJECT')
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 0, frames
    return act


def export_action(arm, act):
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    arm.animation_data.action = act
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, act.name + '.fbx'), use_selection=True, apply_scale_options='FBX_SCALE_UNITS',
                             object_types={'ARMATURE'}, add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X',
                             armature_nodetype='NULL', bake_space_transform=True, bake_anim=True, bake_anim_use_all_actions=False,
                             bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0.0)


if __name__ == '__main__':
    want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(ACTIONS)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, arm, _obs = FIG['build'](['Araz'])
    sc.render.fps = FPS
    for name in want:
        act = build_action(arm, name)
        export_action(arm, act)
        print('A_Fig_%s %d frames' % (name, ACTIONS[name][0]))
    print('walk speed %.1f cm/s' % WALK_SPEED)
