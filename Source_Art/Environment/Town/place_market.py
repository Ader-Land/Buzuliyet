"""Market interior, Phase 5.C (editor). Idempotent: clears Town/Market/Interior first.
Panic and greed, no sign that anyone left: two toppled shelves, empty opened cans and cups on the floor, the credit ledger on the counter.
The storeroom holds the fuel tank (ABuzFuelTank) and the empty jerrycan. Loot (orta kitlik, see GDD "Market kaynaklari"): gas stove 1, gas canister 1,
cans 5 (2+2+1), wood 4, thick coat 1, empty jerrycan 1, a spare lighter 1, a spare gas canister 1. Positions are written in the building's Blender frame (+X right, +Y toward the back wall) and
converted like furnish_interiors.py (world x = B.x + bx, world y = B.y - by)."""
import unreal, json, os, math, random

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
B = next(b for b in L['buildings'] if b['tag'] == 'Market')
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
FOLDER = 'Town/Market/Interior'
for a in list(eas.get_all_level_actors()):
    if a.get_folder_path() == FOLDER:
        eas.destroy_actor(a)

V = unreal.Vector
ITEMS = '/Game/Buzuliyet/Survival/Items/'
ENV = '/Game/Buzuliyet/Environment/'
item = lambda n: unreal.load_asset(ITEMS + 'DA_Item_' + n)
mesh = lambda p: unreal.load_asset(ENV + p)


def W(bx, by, z=0.0):
    return V((B['x'] + bx) * 100, (B['y'] - by) * 100, (B['z'] + z) * 100)


def label(a, name):
    a.set_actor_label(name)
    a.set_folder_path(FOLDER)
    return a


def decor(name, m, bx, by, z, yaw, pitch=0.0, roll=0.0, collide=False):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, W(bx, by, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    c.set_mobility(unreal.ComponentMobility.STATIC)
    c.set_static_mesh(m)
    c.set_collision_profile_name('BlockAll' if collide else 'NoCollision')
    return label(a, name)


pick_cls = unreal.load_class(None, '/Script/Buzuliyet.BuzPickupActor')


def pickup(name, it, count, bx, by, z, yaw=0.0):
    p = eas.spawn_actor_from_class(pick_cls, W(bx, by, z + 0.02), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    p.set_editor_property('item', item(it))
    p.set_editor_property('count', count)
    return label(p, name)


# ---- two toppled shelves (they stood at (-2.5, 0.9) and (3.7, -0.7)); lying on their sides, long axis along X
shelf = mesh('Interiors/SM_I_MarketShelf')
decor('Market_ToppledShelf_A', shelf, -2.5, 1.75, 0.3, 90, pitch=90, collide=True)
decor('Market_ToppledShelf_B', shelf, 3.5, -1.55, 0.3, -90, pitch=-90, collide=True)

# ---- looted debris: opened cans and cups on the floor, a few where the shelves fell
rng = random.Random(5)
canopen, cup = mesh('Items/SM_Item_CanOpen'), mesh('Items/SM_Item_Cup')
for i in range(11):
    side = i % 2
    bx = (-3.6 + rng.random() * 2.2) if side == 0 else (2.4 + rng.random() * 2.4)
    by = (0.2 + rng.random() * 1.2) if side == 0 else (-2.3 + rng.random() * 1.2)
    m = canopen if i % 3 else cup
    decor('Market_Debris_%02d' % i, m, bx, by, 0.0, rng.random() * 360, roll=(90 if rng.random() < 0.3 else 0))

# ---- counter: the credit ledger and the gas canister
decor('Market_Ledger', mesh('Items/SM_Item_Ledger'), 5.2, -3.05, 1.0, 100)

# ---- storeroom: the tank (tap towards -X, where the player stands) and the loot
tank = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzFuelTank'), W(3.45, 2.95), unreal.Rotator(roll=0, pitch=0, yaw=180))
tank.set_editor_property('empty_can', item('FuelCanEmpty'))
tank.set_editor_property('full_can', item('FuelCanFull'))
label(tank, 'Market_FuelTank')

# ---- loot (z = plank top on the shelves, 0 on the floor)
pickup('Market_Pickup_GasStove', 'GasStove', 1, 1.2, 1.05, 0.325)
pickup('Market_Pickup_GasCanister', 'GasCanister', 1, 5.2, -3.7, 1.0)
pickup('Market_Pickup_Lighter', 'Lighter', 1, 5.2, -2.2, 1.0, 60)            # a spare lighter by the till (the first one has 20 uses; nothing else lights a fire)
pickup('Market_Pickup_SpareGas', 'GasCanister', 1, 5.2, -2.6, 1.0)           # the spare cartridge (was in the hospital, reached only after the family door it is for; Phase 9.C)
pickup('Market_Pickup_Cans_A', 'CannedFood', 2, -4.6, -0.9, 0.925)
pickup('Market_Pickup_Cans_B', 'CannedFood', 2, 1.6, -0.5, 0.625)
pickup('Market_Pickup_Cans_C', 'CannedFood', 1, 3.7, 1.05, 1.225)
pickup('Market_Pickup_Wood', 'Wood', 4, -3.6, 2.65, 0.0)
pickup('Market_Pickup_CoatThick', 'CoatThick', 1, -2.9, 2.6, 0.0, 30)
pickup('Market_Pickup_FuelCanEmpty', 'FuelCanEmpty', 1, 1.0, 2.5, 0.0, 20)

# ---- faint daylight fill (no shadows, follows the sun, nearly dark at night): the windows alone leave the hall black
fill = unreal.load_class(None, '/Script/Buzuliyet.BuzInteriorFill')
for name, bx, by, day, radius in (('Market_Fill_West', -3.2, -0.6, 380.0, 650.0), ('Market_Fill_East', 3.2, -0.6, 380.0, 650.0), ('Market_Fill_Store', 0.0, 3.2, 260.0, 600.0)):
    f = eas.spawn_actor_from_class(fill, W(bx, by, 2.2))
    f.set_editor_property('day_intensity', day)
    f.set_editor_property('radius', radius)
    f.set_editor_property('night_intensity', day * 0.08)
    label(f, name)

les.save_current_level()
print('market interior placed')
