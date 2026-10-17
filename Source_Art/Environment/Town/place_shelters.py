"""Shelter points along the route between Araz's house and the family house (editor): a bus shelter facing the road,
a woodpile and a barrel beside it, and a DURAK sign on the shelter's fascia. Visual only; warming/fire logic comes in Phase 4.
Idempotent: clears folder Town/Shelters first. Run place_signs.py once beforehand so the DURAK texture exists."""
import unreal, json, math, os, array

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))
HM = json.load(open(os.path.join(HERE, 'Terrain', 'height_meta.json')))
HEIGHT = array.array('f')
with open(os.path.join(HERE, 'Terrain', 'height.bin'), 'rb') as f:
    HEIGHT.frombytes(f.read())
M = 100.0
P = '/Game/Buzuliyet/Environment/Props/'


def tz(x, y):
    fx, fy = (x - HM['x0']) / HM['cell'], (y - HM['y0']) / HM['cell']
    ix, iy = max(0, min(int(math.floor(fx)), HM['nx'] - 2)), max(0, min(int(math.floor(fy)), HM['ny'] - 2))
    tx, ty = fx - ix, fy - iy
    n = HM['nx']
    a, b, c, d = HEIGHT[iy * n + ix], HEIGHT[iy * n + ix + 1], HEIGHT[(iy + 1) * n + ix], HEIGHT[(iy + 1) * n + ix + 1]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty


def inside_building(x, y, pad=2.5):
    for b in L['buildings']:
        m = META[b['type']]
        if math.hypot(x - b['x'], y - b['y']) > math.hypot(m['W'], m['D']) / 2 + 4:
            continue
        a = math.radians(b['yaw'])
        dx, dy = x - b['x'], y - b['y']
        rx, ry = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        if abs(rx) < m['W'] / 2 + pad and abs(ry) < m['D'] / 2 + pad:
            return True
    return False


def on_road(road, s, side, off):
    """Point at arc length s along the road, offset sideways; returns (x, y, tangent dx, dy)."""
    pts = L['roads'][road]['pts']
    acc = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        if acc + seg >= s:
            t = (s - acc) / seg
            tx, ty = (b[0] - a[0]) / seg, (b[1] - a[1]) / seg
            o = L['roads'][road]['w'] / 2 + off
            return a[0] + (b[0] - a[0]) * t - ty * side * o, a[1] + (b[1] - a[1]) * t + tx * side * o, tx, ty
        acc += seg
    return None


les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
for a in list(eas.get_all_level_actors()):
    if str(a.get_folder_path()) == 'Town/Shelters':
        eas.destroy_actor(a)
inst_cls = unreal.load_class(None, '/Script/Buzuliyet.BuzInstanceActor')
sign_cls = unreal.load_class(None, '/Script/Buzuliyet.BuzSign')
sign_tex = unreal.load_asset('/Game/Buzuliyet/Environment/Textures/Signs/T_SignText_Sign_BusStop')
sign_mat = unreal.load_asset('/Game/Buzuliyet/Environment/M_SignText')
board_mat = unreal.load_asset('/Game/Buzuliyet/Environment/Materials/MI_S_PlasterCream')

# (road, arc length, side to try first): two between Araz's house and the square, two on the way to the family house
SPOTS = [('main_west', 70.0, 1), ('main_west', 150.0, -1), ('main_east', 85.0, -1), ('main_east', 165.0, 1)]
bins = {}
shelters = []
for road, s, side in SPOTS:
    for sd in (side, -side):
        for ds in (0.0, 6.0, -6.0, 12.0, -12.0):
            p = on_road(road, s + ds, sd, 3.2)
            if p and not inside_building(p[0], p[1]):
                break
            p = None
        if p:
            break
    if not p:
        print('no free spot for', road, s)
        continue
    x, y, tx, ty = p
    # open front (+Y of the mesh) faces the road: front = (-sin yaw, cos yaw) = (ty * side, -tx * side)
    yaw = math.degrees(math.atan2(-ty * sd, -tx * sd))
    z = tz(x, y)
    bins.setdefault('SM_P_BusShelter', []).append(unreal.Transform(unreal.Vector(x * M, y * M, z * M), unreal.Rotator(roll=0, pitch=0, yaw=yaw), unreal.Vector(1, 1, 1)))
    # woodpile and barrel along the road beside the shelter
    for k, (mesh, along, oy) in enumerate((('SM_P_Woodpile', 3.4, 0.2), ('SM_P_Barrel', -3.0, -0.2))):
        q = on_road(road, s + ds + along, sd, 3.4 + oy)
        if q and not inside_building(q[0], q[1], 1.5):
            bins.setdefault(mesh, []).append(unreal.Transform(unreal.Vector(q[0] * M, q[1] * M, tz(q[0], q[1]) * M),
                                                              unreal.Rotator(roll=0, pitch=0, yaw=math.degrees(math.atan2(q[3], q[2])) + k * 40), unreal.Vector(1, 1, 1)))
    shelters.append((x, y, z, yaw))

for mesh, tr in bins.items():
    a = eas.spawn_actor_from_class(inst_cls, unreal.Vector(0, 0, 0))
    a.set_actor_label('Shelters_' + mesh.replace('SM_P_', ''))
    a.set_folder_path('Town/Shelters')
    a.set_mesh(unreal.load_asset(P + mesh))
    a.add_instances_from_transforms(tr)

# the square's own shelter gets a sign too (placed by place_props.py at (30, 14), yaw 90)
shelters.append((30.0, 14.0, tz(30, 14), 90.0))
for (x, y, z, yaw) in shelters:
    fx, fy = -math.sin(math.radians(yaw)), math.cos(math.radians(yaw))        # open front direction
    s = eas.spawn_actor_from_class(sign_cls, unreal.Vector((x + fx * 0.96) * M, (y + fy * 0.96) * M, (z + 2.38) * M),
                                   unreal.Rotator(roll=0, pitch=0, yaw=yaw + 90))
    s.set_editor_property('text_key', 'Sign_BusStop')
    s.set_editor_property('text_texture', sign_tex)
    s.set_editor_property('face_material', sign_mat)
    s.set_editor_property('face_width', 150.0)
    s.set_editor_property('draw_board', True)
    s.set_editor_property('board_size', unreal.Vector2D(180.0, 26.0))
    for c in s.get_components_by_class(unreal.StaticMeshComponent):
        if c.get_name() == 'Board':
            c.set_material(0, board_mat)
    s.set_actor_label('Sign_BusStop')
    s.set_folder_path('Town/Shelters')
les.save_current_level()
print('shelters', len(shelters) - 1, 'mesh bins', {k: len(v) for k, v in bins.items()})
