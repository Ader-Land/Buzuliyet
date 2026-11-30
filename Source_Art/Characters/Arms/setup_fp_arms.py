"""Creates/updates DA_FPArms (editor): meshes, one animation per action, the radio rest spot and the grip rotations. Idempotent.
Grip rotation = item frame (X along the fingers, Z out of the thumb side) relative to the prop bone's bind pose; the
bind-pose rotations below were read with animation_query get_bone_ref_pose (component space) after import_fp_arms.py."""
import unreal

D = '/Game/Buzuliyet/Characters/FPArms/'
P = D + 'DA_FPArms'
lib = unreal.EditorAssetLibrary
L = unreal.load_asset
if not lib.does_asset_exist(P):
    unreal.AssetToolsHelpers.get_asset_tools().create_asset('DA_FPArms', D[:-1], unreal.BuzFPArmsSettings, unreal.DataAssetFactory())
s = L(P)
s.set_editor_property('sweater_arms', L(D + 'SK_FPArms_Sweater'))
s.set_editor_property('coat_arms', L(D + 'SK_FPArms_Coat'))
s.set_editor_property('bare_hands', L(D + 'SK_FPHands_Bare'))
s.set_editor_property('glove_hands', L(D + 'SK_FPHands_Glove'))


def act(anim, socket='prop_r', show=0.0, hide=-1.0, rate=1.0):
    a = unreal.BuzArmsActionData()
    a.set_editor_property('animation', L(D + anim))
    a.set_editor_property('play_rate', rate)
    a.set_editor_property('item_socket', socket)
    a.set_editor_property('item_show_time', show)
    a.set_editor_property('item_hide_time', hide)
    return a


A = unreal.BuzArmsAction
s.set_editor_property('actions', {
    A.PICKUP: act('A_FP_Pickup', show=13 / 30.0),          # the item appears when the fingers close
    A.PLACE: act('A_FP_Pickup', show=0.0, hide=13 / 30.0),  # the same reach, letting go at the grip
    A.LIGHT_FIRE: act('A_FP_LightFire'),
    A.DRINK: act('A_FP_Drink'),
    A.POUR: act('A_FP_Pour'),
    A.LIE_DOWN: act('A_FP_LieDown'),
})
s.set_editor_property('radio_item', L('/Game/Buzuliyet/Survival/Items/DA_Item_Radio'))
# radio rests flat at the lower-left screen edge, front to the camera (camera space, cm)
s.set_editor_property('radio_held_transform', unreal.Transform(location=unreal.Vector(55, -41, -30), rotation=unreal.Rotator(roll=0, pitch=0, yaw=90), scale=unreal.Vector(1, 1, 1)))


def norm(v):
    return v * (1.0 / v.length())


def grip(side, bone_rot):
    s_ = 1 if side == 'r' else -1
    fwd = norm(unreal.Vector(1.0, -0.22 * s_, 0.06))
    up = unreal.Vector(0.0, 0.38 * s_, 1.0)
    up = norm(up - fwd * up.dot(fwd))
    across = up.cross(fwd) * s_                 # towards the little finger (fp_arms.hand_basis)
    thumb = across * -1.0
    desired = unreal.Transform(rotation=unreal.MathLibrary.make_rot_from_xz(fwd, thumb))
    bone = unreal.Transform(rotation=bone_rot)
    return unreal.MathLibrary.make_relative_transform(desired, bone).rotation.rotator()


s.set_editor_property('grip_rotation_right', grip('r', unreal.Rotator(roll=80.414767, pitch=-69.432419, yaw=-93.422874)))
s.set_editor_property('grip_rotation_left', grip('l', unreal.Rotator(roll=80.414786, pitch=69.432426, yaw=-86.577106)))
lib.save_asset(P)
print('DA_FPArms ready', s.get_editor_property('grip_rotation_right'), s.get_editor_property('grip_rotation_left'))
