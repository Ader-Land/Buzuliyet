"""The way out of Araz's house (editor; Phase 4, "Disari cikis ani" and "Aile evine ilk gidis"). Idempotent: clears folder Town/ExitScene.
- frozen hand prints on Araz's door and the wall beside it (the family knocked; GDD "Aile yanilgisinin kanitlari")
- one clear line of boot prints from Araz's door through the square to the family house door (the night snow covered the way back)
- (the family house door is frozen too, but place_doors.py hangs it; it stays shut until the market's heat source, Phase 5)
- a stove with wood in the tea house: the halfway shelter and save point
Reads layout_final.json and Terrain/height.bin. Run after place_doors.py and furnish_interiors.py."""
import unreal, json, math, os, array, random

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))
HM = json.load(open(os.path.join(HERE, 'Terrain', 'height_meta.json')))
H = array.array('f')
with open(os.path.join(HERE, 'Terrain', 'height.bin'), 'rb') as f:
    H.frombytes(f.read())
R = random.Random(31)
M = 100.0
V = unreal.Vector
ITEMS = '/Game/Buzuliyet/Survival/Items/'
FOLDER = 'Town/ExitScene'


def tz(x, y):
    fx, fy = (x - HM['x0']) / HM['cell'], (y - HM['y0']) / HM['cell']
    ix, iy = int(math.floor(fx)), int(math.floor(fy))
    tx, ty = fx - ix, fy - iy
    n = HM['nx']
    a, b, c, d = H[iy * n + ix], H[iy * n + ix + 1], H[(iy + 1) * n + ix], H[(iy + 1) * n + ix + 1]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty


les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
for a in list(eas.get_all_level_actors()):
    if str(a.get_folder_path()) == FOLDER:
        eas.destroy_actor(a)

plane = unreal.load_asset('/Engine/BasicShapes/Plane')
foot_mat = unreal.load_asset('/Game/Buzuliyet/Environment/Materials/MI_FootMark')
hand_mat = unreal.load_asset('/Game/Buzuliyet/Environment/Materials/MI_HandMark')
inst_cls = unreal.load_class(None, '/Script/Buzuliyet.BuzInstanceActor')

# ------------------------------------------------------------------ hand prints (frost on the door's outer face and the wall beside it)
araz = next(b for b in L['buildings'] if b['tag'] == 'ArazHouse')
ang = math.radians(araz['yaw'])
out = (-math.sin(ang), math.cos(ang))                 # building front = outside direction
side = (math.cos(ang), math.sin(ang))                 # along the front wall
door = next(a for a in eas.get_all_level_actors() if a.get_actor_label() == 'ArazHouse_Door_0')
leaf = next(c for c in door.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == 'Leaf')
dp = door.get_actor_location()
door_x, door_y = dp.x / M, dp.y / M
fz = araz['z']
# the leaf runs from the hinge (door actor origin) along the door's forward axis for 0.9 m; measure along that, not the
# building's yaw (that sign put the "door" prints on the wall and two "wall" prints in the open doorway)
fwd = door.get_actor_forward_vector()
side = (fwd.x, fwd.y)
# (offset along the wall from the hinge in metres, height above the floor, tilt degrees, on the door leaf?)
HANDS = [(0.25, 1.05, -8, True), (0.55, 1.42, 6, True), (0.38, 1.7, -14, True), (0.70, 0.95, 12, True),
         (-0.35, 1.25, 5, False), (-0.65, 1.55, -10, False), (1.30, 1.3, 9, False), (1.60, 1.0, -7, False)]
hands = 0
for (along, height, tilt, on_door) in HANDS:
    off = 0.012 if on_door else 0.0
    # SM_Kit_Door_90 is 12 cm thick (outer face 6 cm out); the wall face is 15 cm out
    px = door_x + side[0] * along + out[0] * (0.067 if on_door else 0.16 + off)
    py = door_y + side[1] * along + out[1] * (0.067 if on_door else 0.16 + off)
    n = unreal.Vector(out[0], out[1], 0.0)
    rot = unreal.MathLibrary.make_rot_from_zx(n, unreal.Vector(0, 0, 1))
    rot = unreal.Rotator(roll=rot.roll + tilt, pitch=rot.pitch, yaw=rot.yaw)
    s = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(px * M, py * M, (fz + height) * M), rot)
    s.static_mesh_component.set_static_mesh(plane)
    s.static_mesh_component.set_material(0, hand_mat)
    # the profile is what gets saved; set_collision_enabled alone left BlockAll and the prints blocked the doorway
    s.static_mesh_component.set_collision_profile_name('NoCollision')
    s.static_mesh_component.set_cast_shadow(False)
    s.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sc = R.uniform(0.22, 0.27)
    s.set_actor_scale3d(V(sc, sc, 1))
    s.set_actor_label('HandPrint_%d' % hands)
    s.set_folder_path(FOLDER)
    if on_door:   # swing with the leaf instead of hanging in the open doorway
        s.attach_to_component(leaf, '', unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
    hands += 1

# ------------------------------------------------------------------ boot prints along the road from Araz's door to the family house
fam = next(b for b in L['buildings'] if b['tag'] == 'FamilyHouse')
fam_door = next(a for a in eas.get_all_level_actors() if a.get_actor_label().startswith('FamilyHouse_Door'))
fp = fam_door.get_actor_location()
fang = math.radians(fam['yaw'])
fam_out = (-math.sin(fang), math.cos(fang))
route = [(door_x + out[0] * 1.6, door_y + out[1] * 1.6)]
route += [tuple(p) for p in L['roads']['main_west']['pts'] if p[0] > route[0][0] + 1.0]
route += [(-20.0, 0.0), (20.0, 0.0)]
route += [tuple(p) for p in L['roads']['main_east']['pts']]
route.append((fp.x / M + fam_out[0] * 1.5, fp.y / M + fam_out[1] * 1.5 + 0.4))
# resample every 0.74 m
pts, acc = [], 0.0
for a, b in zip(route[:-1], route[1:]):
    seg = math.hypot(b[0] - a[0], b[1] - a[1])
    if seg < 1e-6:
        continue
    d = acc
    while d < seg:
        t = d / seg
        pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))))
        d += 0.74
    acc = d - seg
tr = []
for i, (x, y, yaw) in enumerate(pts):
    # keep to the road's south edge so the line is easy to follow, and step left/right
    a = math.radians(yaw)
    lane = 1.3 + R.uniform(-0.12, 0.12)
    step = 0.17 if i % 2 == 0 else -0.17
    px = x - math.sin(a) * (lane + step)
    py = y + math.cos(a) * (lane + step)
    tr.append(unreal.Transform(V(px * M, py * M, (tz(px, py) + 0.025) * M), unreal.Rotator(roll=0, pitch=0, yaw=yaw + R.uniform(-5, 5)),
                               V(0.36, 0.16, 1)))
a = eas.spawn_actor_from_class(inst_cls, V(0, 0, 0))
a.set_actor_label('BootPrints')
a.set_folder_path(FOLDER)
a.set_mesh(plane)
a.add_instances_from_transforms(tr)
a.set_collision_enabled_for_instances(False)
comp = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
comp.set_material(0, foot_mat)
comp.set_cast_shadow(False)
a.set_cull_distance(6000.0)
print('hand prints', hands, 'boot prints', len(tr))

# ------------------------------------------------------------------ tea house stove with wood (halfway shelter and save point)
tea = next(b for b in L['buildings'] if b['tag'] == 'TeaHouse')
m = META[tea['type']]
ta = math.radians(tea['yaw'])
lx, ly = m['W'] / 2 - 0.3 - 0.55, -(-m['D'] / 2 + 0.3 + 0.6)      # Blender (xb-0.55, ya+0.6) -> UE local (lx, -by)


def tea_world(lx_, ly_, lz_):
    return V((tea['x'] + lx_ * math.cos(ta) - ly_ * math.sin(ta)) * M, (tea['y'] + lx_ * math.sin(ta) + ly_ * math.cos(ta)) * M, (tea['z'] + lz_) * M)


wood, lighter = unreal.load_asset(ITEMS + 'DA_Item_Wood'), unreal.load_asset(ITEMS + 'DA_Item_Lighter')
stove = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzFireSource'), tea_world(lx, ly, 0.0), unreal.Rotator(roll=0, pitch=0, yaw=tea['yaw']))
# the working stove itself (base-centred); furnish_interiors.py leaves the tea house's decorative SM_I_Stove out
stove.get_component_by_class(unreal.StaticMeshComponent).set_static_mesh(unreal.load_asset('/Game/Buzuliyet/Environment/Items/SM_Item_Stove'))
stove.set_actor_scale3d(V(1, 1, 1))
stove.set_editor_property('accepted_fuel', [wood])
stove.set_editor_property('lighter_item', lighter)
stove.set_editor_property('is_save_point', True)
stove.set_actor_label('TeaHouse_Stove')
stove.set_folder_path(FOLDER)
pile = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzPickupActor'), tea_world(lx - 0.9, ly - 0.2, 0.0), unreal.Rotator(roll=0, pitch=0, yaw=tea['yaw']))
pile.set_editor_property('item', wood)
pile.set_editor_property('count', 6)
pile.set_actor_label('TeaHouse_Wood')
pile.set_folder_path(FOLDER)
les.save_current_level()
print('exit scene placed; tea stove at', lx, ly)
