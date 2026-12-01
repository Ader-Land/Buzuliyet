"""Hospital exterior, Phase 6.B (editor). Idempotent: clears Town/Hospital/Exterior first.
The generator shed (SM_P_GeneratorShed, open front facing the square) stands north-east of the hospital's entrance with the two parts of the generator
(panel: fuse + switch, engine: starter) as ABuzGenerator actors; the ambulance (SM_P_Ambulance, rear doors open) is parked in front of the hospital with
the spare fuse lying in its cargo bay. Positions are world metres; the heights come from a ground trace."""
import unreal, math

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
FOLDER = 'Town/Hospital/Exterior'
for a in list(eas.get_all_level_actors()):
    if a.get_folder_path() == FOLDER:
        eas.destroy_actor(a)

V = unreal.Vector
world_ = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
PROPS = '/Game/Buzuliyet/Environment/Props/'
ITEMS = '/Game/Buzuliyet/Survival/Items/'


def ground_z(x, y):
    hit = unreal.SystemLibrary.line_trace_single(world_, V(x * 100, y * 100, 5000), V(x * 100, y * 100, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                 True, [], unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple() if hit else None
    return t[4].z / 100.0 if t and t[0] else -2.9


def label(a, name):
    a.set_actor_label(name)
    a.set_folder_path(FOLDER)
    return a


def static(name, mesh, x, y, yaw, dz=0.0):
    z = ground_z(x, y) + dz
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(x * 100, y * 100, z * 100), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    c.set_mobility(unreal.ComponentMobility.STATIC)
    c.set_static_mesh(unreal.load_asset(PROPS + mesh))
    return label(a, name)


# ---- the shed
SX, SY, SYAW = 13.5, 99.5, -90.0
shed = static('Hospital_GeneratorShed', 'SM_P_GeneratorShed', SX, SY, SYAW)
sloc = shed.get_actor_location()
srot = shed.get_actor_rotation()
ca, sa = math.cos(math.radians(SYAW)), math.sin(math.radians(SYAW))


def shed_world(lx, ly, lz):
    """A point given in the shed's own frame (metres) as a world position in cm."""
    return V(sloc.x + (lx * ca - ly * sa) * 100, sloc.y + (lx * sa + ly * ca) * 100, sloc.z + lz * 100)


def part(name, part_enum, centre, extent):
    a = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzGenerator'), shed_world(*centre), unreal.Rotator(roll=0, pitch=0, yaw=SYAW))
    a.set_editor_property('part', part_enum)
    a.get_component_by_class(unreal.BoxComponent).set_box_extent(V(extent[0] * 100, extent[1] * 100, extent[2] * 100))
    return label(a, name)


panel = part('Hospital_GeneratorPanel', unreal.BuzGeneratorPart.PANEL, (-1.2, -0.825, 1.3), (0.3, 0.375, 0.5))
panel.set_editor_property('fuse_item', unreal.load_asset(ITEMS + 'DA_Item_Fuse'))
engine = part('Hospital_GeneratorEngine', unreal.BuzGeneratorPart.ENGINE, (-0.8, -0.05, 0.6), (0.55, 0.4, 0.5))
engine.set_editor_property('panel_actor', panel)
# the panel's blown fuse and the switch lever sit where the shed model has the fuse box and the switch plate (panel centre is (-1.2, -0.825, 1.3))
for c in panel.get_components_by_class(unreal.StaticMeshComponent):
    if c.get_name() == 'FuseMesh':
        c.set_relative_location(V(9, 34.5, -2), False, False)
        c.set_relative_rotation(unreal.Rotator(roll=0, pitch=0, yaw=90), False, False)
    elif c.get_name() == 'LeverMesh':
        c.set_relative_location(V(11, 2.5, -10), False, False)
panel_light = panel.get_component_by_class(unreal.PointLightComponent)
panel_light.set_relative_location(V(12, 20, 30), False, False)

fill = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzInteriorFill'), shed_world(0.0, 0.0, 1.9))
fill.set_editor_property('day_intensity', 260.0)
fill.set_editor_property('radius', 380.0)
fill.set_editor_property('night_intensity', 260.0 * 0.08)
label(fill, 'Hospital_GeneratorShed_Fill')

# ---- the ambulance (front towards +X, rear doors towards the hospital entrance)
AX, AY, AYAW = 7.5, 93.0, 0.0
amb = static('Hospital_Ambulance', 'SM_P_Ambulance', AX, AY, AYAW, 0.0)
aloc = amb.get_actor_location()
aca, asa = math.cos(math.radians(AYAW)), math.sin(math.radians(AYAW))
fx, fy, fz = -2.12, -0.55, 0.62
fuse = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzPickupActor'),
                                  V(aloc.x + (fx * aca - fy * asa) * 100, aloc.y + (fx * asa + fy * aca) * 100, aloc.z + fz * 100), unreal.Rotator(roll=0, pitch=0, yaw=AYAW + 90))
fuse.set_editor_property('item', unreal.load_asset(ITEMS + 'DA_Item_Fuse'))
fuse.set_editor_property('count', 1)
label(fuse, 'Hospital_Pickup_Fuse')

les.save_current_level()
print('hospital exterior placed; shed z', round(sloc.z / 100, 2), 'ambulance z', round(aloc.z / 100, 2))
