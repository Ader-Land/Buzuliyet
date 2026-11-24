"""Furnishes Araz's house on L_Town with the Phase 1 survival actors (stove, bed, snow sill, wardrobe items)."""
import unreal, math, json, os

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
B = next(b for b in L['buildings'] if b['tag'] == 'ArazHouse')
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
FOLDER = 'Town/ArazHouse'
for a in list(eas.get_all_level_actors()):
    if a.get_folder_path() == FOLDER and a.get_class().get_name() != 'StaticMeshActor' and 'Indoor' not in a.get_actor_label() and a.get_actor_label() != 'PlayerStart':
        eas.destroy_actor(a)

ang = math.radians(B['yaw'])
ca, sa = math.cos(ang), math.sin(ang)
V = unreal.Vector
ITEMS = '/Game/Buzuliyet/Survival/Items/'
I = lambda n: unreal.load_asset(ITEMS + n)
wood, lighter = I('DA_Item_Wood'), I('DA_Item_Lighter')


def world(lx, ly, lz=0.0):
    return V((B['x'] + lx * ca - ly * sa) * 100, (B['y'] + lx * sa + ly * ca) * 100, (B['z'] + lz) * 100)


MESH = lambda n: unreal.load_asset(n)


def spawn(cls_path, label, lx, ly, lz, yaw_off=0.0, mesh=None, **props):
    a = eas.spawn_actor_from_class(unreal.load_class(None, cls_path), world(lx, ly, lz), unreal.Rotator(roll=0, pitch=0, yaw=B['yaw'] + yaw_off))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    for k, v in props.items():
        a.set_editor_property(k, v)
    if mesh:   # the class default is a scaled gray-box cube; real meshes have their origin at the base centre
        a.get_component_by_class(unreal.StaticMeshComponent).set_static_mesh(MESH(mesh))
        a.set_actor_scale3d(V(1, 1, 1))
    return a


IT = '/Game/Buzuliyet/Environment/Items/'
# main room is lx -4.2..1.4 (door at lx -1.4 on the ly=+3 side), bedroom lx 1.8..4.2; the back wall is ly = -3
spawn('/Script/Buzuliyet.BuzFireSource', 'ArazHouse_Stove', -3.0, -2.3, 0.0, mesh=IT + 'SM_Item_Stove', accepted_fuel=[wood], lighter_item=lighter, is_save_point=True)
# SM_I_Bed runs along its X with the headboard at -X: turned round so the head is against the outer wall (lx 4.2)
spawn('/Script/Buzuliyet.BuzBed', 'ArazHouse_Bed', 3.1, -1.7, 0.0, 180.0, mesh='/Game/Buzuliyet/Environment/Interiors/SM_I_Bed')
spawn('/Script/Buzuliyet.BuzSnowSource', 'ArazHouse_SnowSill', -4.0, 0.6, 0.95, mesh=IT + 'SM_Item_SnowSill',
      empty_container=I('DA_Item_CupEmpty'), filled_container=I('DA_Item_CupSnow'))
# pickups take their mesh (base-centred) from the item's WorldMesh, so they stand right on the surface
for k, (nm, itm) in enumerate([('Coat', 'DA_Item_Coat'), ('Pants', 'DA_Item_Pants'), ('Gloves', 'DA_Item_Gloves'), ('HatBoots', 'DA_Item_HatBoots')]):
    # the clothes lie on the low chest that furnish_interiors.py puts against the bedroom's outer wall (top at 0.94 m)
    spawn('/Script/Buzuliyet.BuzPickupActor', 'ArazHouse_Pickup_' + nm, 3.87, -0.75 + k * 0.38, 0.94, item=I(itm), count=1)
# the hand radio stands at the end of the same chest (GDD: it waits in the bedroom; Araz cannot leave without it)
spawn('/Script/Buzuliyet.BuzPickupActor', 'ArazHouse_Pickup_Radio', 3.87, 0.77, 0.94, item=I('DA_Item_Radio'), count=1)
# supplies lie on the kitchen counter along the back wall (top at 0.94 m)
for nm, itm, cnt, lx, ly in (('Lighter', 'DA_Item_Lighter', 1, -0.9, -2.4), ('Wood', 'DA_Item_Wood', 6, 0.1, -2.4),
                             ('Cans', 'DA_Item_CannedFood', 3, -0.4, -2.4), ('Cup', 'DA_Item_CupEmpty', 1, 0.5, -2.4)):
    spawn('/Script/Buzuliyet.BuzPickupActor', 'ArazHouse_Pickup_' + nm, lx, ly, 0.94, item=I(itm), count=cnt)

# the player starts in the bedroom doorway
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.PlayerStart):
        a.set_actor_location(world(1.2, -0.6, 1.0), False, False)
        a.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=B['yaw'] + 90), False)
les.save_current_level()
print('araz house furnished')
