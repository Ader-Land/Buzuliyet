"""Workshop exterior and roof route, Phase 6.D (editor). Idempotent: clears Town/Workshop/Exterior first.
West (front) facade at x = 302, garage openings at y = 180.5 (main, u 4.0) and y = 185.3 (second, u 8.8), side door at y = 189.0 (u 12.5).
- the main garage door ABuzGarageDoor (frozen from outside, opened by the chain inside) and a second, permanently shut one
- ABuzGarageChain inside beside the main door (raises it; sets GarageOpen)
- the side door stays locked (inner voice)
- a ladder leaning on the front eave near the right end, ABuzClimbPoint at its foot (up) and on the roof (down), invisible barriers around the roof edge
- ABuzRoofHatch (roof window) on the front slope above the garage; it drops the player in beside the chain
Roof heights from traces: eave z = -0.40 at x 301.5, slope 0.29 m/m up to the ridge at x 308 (1.55), ground z = -5.6 outside."""
import unreal, json, math, os

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
B = next(b for b in L['buildings'] if b['tag'] == 'Workshop')
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
FOLDER = 'Town/Workshop/Exterior'
for a in list(eas.get_all_level_actors()):
    if a.get_folder_path() == FOLDER:
        eas.destroy_actor(a)

V = unreal.Vector
PROPS = '/Game/Buzuliyet/Environment/Props/'
world_ = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def label(a, name):
    a.set_actor_label(name)
    a.set_folder_path(FOLDER)
    return a


def trace(x, y):
    h = unreal.SystemLibrary.line_trace_single(world_, V(x * 100, y * 100, 3000), V(x * 100, y * 100, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    return t[4].z / 100.0 if t and t[0] else None


def roof_z(x):
    return -0.40 + (x - 301.5) * 0.2985


FLOOR = B['z']                       # the workshop floor
GROUND = -5.6
FRONT_X = 308.0 - 5.85               # the door plane

# ---- garage doors (mesh faces +X = outside = world -X, so yaw 180)
cls = unreal.load_class(None, '/Script/Buzuliyet.BuzGarageDoor')
main_y, second_y = 185.5 - 5.0, 185.5 - 0.2
door = eas.spawn_actor_from_class(cls, V(FRONT_X * 100, main_y * 100, (FLOOR + 0.04) * 100), unreal.Rotator(roll=0, pitch=0, yaw=180))
label(door, 'Workshop_GarageDoor_Main')
second = eas.spawn_actor_from_class(cls, V(FRONT_X * 100, second_y * 100, (FLOOR + 0.04) * 100), unreal.Rotator(roll=0, pitch=0, yaw=180))
label(second, 'Workshop_GarageDoor_Second')

# ---- the chain inside, between the two openings (hook at 2.55 m, handle at about 1 m)
chain = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzGarageChain'), V((FRONT_X + 0.25) * 100, 182.9 * 100, (FLOOR + 2.55) * 100), unreal.Rotator(roll=0, pitch=0, yaw=0))
chain.set_actor_scale3d(V(1, 1, 0.62))
chain.set_editor_property('door', door)
label(chain, 'Workshop_GarageChain')

# ---- the side door stays locked
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith('Workshop_Door'):
        a.set_editor_property('locked', True)
        a.set_editor_property('locked_line', 'Workshop_SideDoorLocked')
        print('side door locked:', a.get_actor_label())

# ---- the ladder (leans on the eave near the right end) and its climb points
LY = 193.0
ladder = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(300.75 * 100, LY * 100, GROUND * 100), unreal.Rotator(roll=0, pitch=-6.5, yaw=180))
c = ladder.get_component_by_class(unreal.StaticMeshComponent)
c.set_mobility(unreal.ComponentMobility.STATIC)
c.set_static_mesh(unreal.load_asset(PROPS + 'SM_P_Ladder'))
label(ladder, 'Workshop_Ladder')

up = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzClimbPoint'), V(300.2 * 100, LY * 100, (GROUND + 1.3) * 100), unreal.Rotator(roll=0, pitch=0, yaw=0))
up.set_editor_property('destination_world', V(302.9 * 100, LY * 100, (roof_z(302.9) + 0.92) * 100))
up.set_editor_property('climb_seconds', 4.5)
up.get_component_by_class(unreal.BoxComponent).set_box_extent(V(45, 45, 130))
label(up, 'Workshop_ClimbUp')
down = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzClimbPoint'), V(302.2 * 100, LY * 100, (roof_z(302.2) + 0.9) * 100), unreal.Rotator(roll=0, pitch=0, yaw=0))
down.set_editor_property('destination_world', V(299.4 * 100, LY * 100, (GROUND + 0.92) * 100))
down.set_editor_property('climb_seconds', 4.0)
down.get_component_by_class(unreal.BoxComponent).set_box_extent(V(40, 70, 90))
label(down, 'Workshop_ClimbDown')

# ---- invisible barriers around the roof edge (the roof spans x 301.5..314.5, y 176.2..194.8)
def barrier(name, cx, cy, ex, ey):
    a = eas.spawn_actor_from_class(unreal.TriggerBox, V(cx * 100, cy * 100, 2.5 * 100))
    comp = a.get_component_by_class(unreal.BoxComponent)
    comp.set_box_extent(V(ex * 100, ey * 100, 400))
    comp.set_collision_profile_name('BlockAll')
    label(a, name)


barrier('Workshop_RoofBarrier_West', 301.55, 185.5, 0.12, 9.5)
barrier('Workshop_RoofBarrier_East', 314.35, 185.5, 0.12, 9.5)
barrier('Workshop_RoofBarrier_North', 308.0, 176.35, 6.6, 0.12)
barrier('Workshop_RoofBarrier_South', 308.0, 194.65, 6.6, 0.12)

# ---- the roof window on the front slope, above the garage (pitched to the roof); it drops the player beside the chain
hx, hy = 305.0, 182.9
hatch = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzRoofHatch'), V(hx * 100, hy * 100, (roof_z(hx) + 0.02) * 100), unreal.Rotator(roll=0, pitch=16.6, yaw=0))
hatch.set_editor_property('inside_world', V((FRONT_X + 1.3) * 100, hy * 100, (FLOOR + 1.0) * 100))
hatch.set_editor_property('inside_yaw', 0.0)
label(hatch, 'Workshop_RoofHatch')

# ---- faint daylight fill inside (the workshop interior proper follows in 6.E; the hatch drop must not land in the dark)
fill = unreal.load_class(None, '/Script/Buzuliyet.BuzInteriorFill')
for name, wx, wy, day in (('Front', 304.0, 182.5, 300.0), ('Middle', 308.0, 186.0, 300.0), ('Back', 311.0, 190.0, 260.0)):
    f = eas.spawn_actor_from_class(fill, V(wx * 100, wy * 100, (FLOOR + 2.4) * 100))
    f.set_editor_property('day_intensity', day)
    f.set_editor_property('night_intensity', day * 0.08)
    f.set_editor_property('radius', 700.0)
    label(f, 'Workshop_Fill_' + name)

les.save_current_level()
print('workshop exterior placed; roof z at hatch', round(roof_z(hx), 2), 'trace', trace(hx, hy))
