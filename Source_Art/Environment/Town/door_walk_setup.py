"""Places the pawn 4.5 m in front of door N of a list of buildings so a real movement test can walk it in.
Set IDX before exec. Prints the door target (inside point) to compare afterwards."""
import unreal, json, math, os
HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
pc = unreal.GameplayStatics.get_player_controller(w, 0)
mv = pawn.get_component_by_class(unreal.CharacterMovementComponent)
mv.set_movement_mode(unreal.MovementMode.MOVE_WALKING)
cands = [b for b in L['buildings'] if 'Shed' not in b['type']]
b = cands[IDX]
m = META[b['type']]
a = math.radians(b['yaw'])
lx, ly = -m['W'] / 2 + m['door_u'], m['D'] / 2
dx = b['x'] + lx * math.cos(a) - ly * math.sin(a)
dy = b['y'] + lx * math.sin(a) + ly * math.cos(a)
fx, fy = -math.sin(a), math.cos(a)
sx, sy = dx + fx * 4.5, dy + fy * 4.5
# ground height by line trace
hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(sx * 100, sy * 100, 3000), unreal.Vector(sx * 100, sy * 100, -2000),
                                             unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [pawn], unreal.DrawDebugTrace.NONE, True)
gz = hit.to_tuple()[4].z
pawn.set_actor_location(unreal.Vector(sx * 100, sy * 100, gz + 100), False, True)
yaw = math.degrees(math.atan2(-fy, -fx))
pc.set_control_rotation(unreal.Rotator(roll=0, pitch=0, yaw=yaw))
G['door'] = (dx, dy, b['z'], b['type'], b.get('tag'), fx, fy)
print('start', round(sx, 1), round(sy, 1), 'ground', round(gz / 100, 2), 'door', round(dx, 1), round(dy, 1), 'floor z', round(b['z'], 2), b['type'], b.get('tag'))
