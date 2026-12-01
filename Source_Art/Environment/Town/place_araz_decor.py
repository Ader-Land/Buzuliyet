"""Home decor and the faint daylight fill for Araz's house on L_Town (editor). Idempotent: clears Town/ArazHouse/Decor first.
Positions are in the house's plan frame of place_araz_house.py: (lx, ly) metres from the house centre, main room lx -4.2..1.4, bedroom lx 1.8..4.2,
front (door) wall at ly +2.7, back wall at ly -2.7, bedroom outer wall at lx +4.2. theta is the plan direction an item looks along (its +X):
90 = towards +ly, 180 = towards -lx, 270 = towards -ly. Nothing here hints that anyone has left (GDD twist protection)."""
import unreal, math, json, os

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
B = next(b for b in L['buildings'] if b['tag'] == 'ArazHouse')
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
FOLDER = 'Town/ArazHouse/Decor'
for a in list(eas.get_all_level_actors()):
    if a.get_folder_path() == FOLDER:
        eas.destroy_actor(a)

ca, sa = math.cos(math.radians(B['yaw'])), math.sin(math.radians(B['yaw']))
V = unreal.Vector
ITEMS = '/Game/Buzuliyet/Environment/Items/SM_Item_'
INNER = 2.7                     # inner face of the long walls (house is 6 m deep, 0.3 m walls)
INNER_X = 4.2                   # inner face of the bedroom's outer wall
GLASS_DEPTH = 0.135             # the frost sheet sits this far behind a wall's inner face (glass is mid-wall)


def world(lx, ly, lz=0.0):
    return V((B['x'] + lx * ca - ly * sa) * 100, (B['y'] + lx * sa + ly * ca) * 100, (B['z'] + lz) * 100)


def place(mesh, label, lx, ly, lz, theta=0.0, scale=1.0):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, world(lx, ly, lz), unreal.Rotator(roll=0, pitch=0, yaw=B['yaw'] + theta))
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    c.set_mobility(unreal.ComponentMobility.STATIC)
    c.set_static_mesh(unreal.load_asset(ITEMS + mesh))
    c.set_collision_profile_name('NoCollision')      # decor never blocks the player or the interaction rays
    a.set_actor_scale3d(V(scale, scale, scale))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def on_wall(mesh, label, theta, along, lz, inset=0.0):
    """Mounts a wall piece on the long walls (theta 90 back / 270 front: along = lx) or the bedroom's outer wall (theta 180: along = ly).
    inset > 0 moves it into the wall (windows' glass)."""
    if theta == 270:
        return place(mesh, label, along, INNER + inset, lz, theta)
    if theta == 90:
        return place(mesh, label, along, -INNER - inset, lz, theta)
    return place(mesh, label, INNER_X + inset, along, lz, theta)


# window centres read from the glass of SM_B_Cottage_01: (theta, along-wall coordinate)
WINDOWS = [(270, 2.25), (270, 3.24), (90, -2.52), (90, 0.0), (180, 0.9), (180, -1.2)]
for k, (th, al) in enumerate(WINDOWS):
    on_wall('Curtains', 'ArazHouse_Curtains_%d' % k, th, al, 0.97)
    on_wall('FrostPane', 'ArazHouse_Frost_%d' % k, th, al, 1.575, GLASS_DEPTH)

on_wall('WallClock', 'ArazHouse_Clock', 90, -1.26, 1.9)            # back wall between the two windows, above the counter
on_wall('HookRail', 'ArazHouse_HookRail', 270, -3.0, 1.6)          # front wall beside the door, with a scarf
place('DoorMat', 'ArazHouse_DoorMat', -1.4, 2.3, 0.004, 0.0)       # just inside the door (door at lx -1.4)
place('Kettle', 'ArazHouse_Kettle', -2.93, -2.3, 0.915, 20.0)      # on the stove top (stove at -3.0, -2.3)
place('TableSet', 'ArazHouse_TableSet', -2.4, 0.3, 0.75, 8.0)      # on the dining table
place('Blanket', 'ArazHouse_Blanket', 2.75, -1.7, 0.63, 0.0)       # over the foot of the bed (head is against lx 4.2)

# faint daylight fill: one per room, no shadows; it follows the sun, so it is dark at night
fill = unreal.load_class(None, '/Script/Buzuliyet.BuzInteriorFill')
for label, lx, ly, day, radius in (('ArazHouse_Fill_Main', -1.4, -0.3, 500.0, 650.0), ('ArazHouse_Fill_Bedroom', 3.0, 0.0, 300.0, 450.0)):
    a = eas.spawn_actor_from_class(fill, world(lx, ly, 2.2))
    a.set_editor_property('day_intensity', day)
    a.set_editor_property('radius', radius)
    a.set_editor_property('night_intensity', day * 0.08)       # a very faint moonlit fill so the room is not pitch black at night
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)

# faint water stains under the ceiling (deferred decals, material M_DampStain): the old roof has let some damp in
STAIN = unreal.load_asset('/Game/Buzuliyet/Environment/Materials/M_DampStain')
for k, (th, al, seed) in enumerate([(90, 1.15, 0.0), (270, -3.5, 1.7), (180, -2.0, 3.1), (270, 3.4, 4.6)]):
    if th == 270:
        lx, ly = al, INNER - 0.06
    elif th == 90:
        lx, ly = al, -INNER + 0.06
    else:
        lx, ly = INNER_X - 0.06, al
    d = eas.spawn_actor_from_class(unreal.DecalActor, world(lx, ly, 2.28), unreal.Rotator(roll=0, pitch=0, yaw=B['yaw'] + th + 180))
    comp = d.get_component_by_class(unreal.DecalComponent)
    comp.set_decal_material(STAIN)
    comp.set_editor_property('decal_size', V(12, 36, 30))
    d.set_actor_label('ArazHouse_Damp_%d' % k)
    d.set_folder_path(FOLDER)

les.save_current_level()
print('araz decor placed')
