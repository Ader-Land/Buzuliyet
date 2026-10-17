"""Test helper (PIE): teleports the player into a building. Set TAG, BX, BY, Z, LOOK (Blender-frame heading in degrees, 270 = toward the front) before exec."""
import unreal, json, math, os
HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
b = next(x for x in L['buildings'] if (x['tag'] == TAG if TAG else x['type'] == TYPE))
a = math.radians(b['yaw'])
lx, ly = BX, -BY
x = (b['x'] + lx * math.cos(a) - ly * math.sin(a)) * 100
y = (b['y'] + lx * math.sin(a) + ly * math.cos(a)) * 100
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_pawn(w, 0)
p.set_actor_location(unreal.Vector(x, y, (b['z'] + Z) * 100 + 100), False, False)
unreal.GameplayStatics.get_player_controller(w, 0).set_control_rotation(unreal.Rotator(roll=0, pitch=PITCH if 'PITCH' in globals() else -8, yaw=b['yaw'] - LOOK))
print('at', x, y)
