"""Hangs a ABuzDoor leaf in every building's front doorway on L_Town (editor). Idempotent: clears Town/Doors first."""
import unreal, json, math, os

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
for a in list(eas.get_all_level_actors()):
    if a.get_folder_path() == 'Town/Doors':
        eas.destroy_actor(a)

LEAF = unreal.load_asset('/Game/Buzuliyet/Environment/Kit/SM_Kit_Door_90')
DOOR_CLS = unreal.load_class(None, '/Script/Buzuliyet.BuzDoor')
FROZEN_CLS = unreal.load_class(None, '/Script/Buzuliyet.BuzFrozenDoor')
ITEMS = '/Game/Buzuliyet/Survival/Items/'
LEAF_W, LEAF_H = 0.88, 2.08

# (type prefix) -> list of (u from the left corner or None for door_u, opening width, opening height, double)
SPEC = {
    'SM_B_Cottage': [(None, 1.0, 2.15, False)],
    'SM_B_House2F': [(None, 1.0, 2.15, False)],
    'SM_B_TeaHouse': [(None, 1.0, 2.15, False)],
    'SM_B_Apartment': [(None, 1.6, 2.2, True)],
    'SM_B_Shop': [(None, 1.9, 2.4, True)],
    # 'SM_B_Hospital': the automatic sliding door ABuzAutoDoor is placed by place_hospital_interior.py (Phase 6.C)
    'SM_B_Mosque': [(None, 2.2, 3.0, True)],
    'SM_B_Workshop': [(12.5, 1.0, 2.2, False)],
}


def hang(b, u, w, h, hinge_on_left, sign, label, frozen=False):
    m = META[b['type']]
    a = math.radians(b['yaw'])
    ca, sa = math.cos(a), math.sin(a)
    lx = -m['W'] / 2 + u
    ly = m['D'] / 2 - 0.15
    x = b['x'] + lx * ca - ly * sa
    y = b['y'] + lx * sa + ly * ca
    leaf_w = w - 0.04
    d = eas.spawn_actor_from_class(FROZEN_CLS if frozen else DOOR_CLS, unreal.Vector(x * 100, y * 100, (b['z'] + 0.04) * 100),
                                   unreal.Rotator(roll=0, pitch=0, yaw=b['yaw'] + (0 if hinge_on_left else 180)))
    d.set_actor_scale3d(unreal.Vector(leaf_w / LEAF_W, 1.0, (h - 0.03) / LEAF_H))
    d.get_component_by_class(unreal.StaticMeshComponent).set_static_mesh(LEAF)
    d.set_editor_property('default_swing_sign', sign)
    if frozen == 'family':
        # the family house door: ice too thick for hot water; stays shut until the market's heat source (Phase 5)
        d.set_editor_property('stuck_line', 'FamilyDoor_Stuck')
    elif frozen:
        # Araz's own door: jammed by ice from outside. Hot water (the melted-snow cup) frees it; the hand radio must be in the pocket first.
        d.set_editor_property('thaw_item', unreal.load_asset(ITEMS + 'DA_Item_CupWater'))
        d.set_editor_property('required_item', unreal.load_asset(ITEMS + 'DA_Item_Radio'))
        d.set_editor_property('lines_after_open', ['Radio_B2_1', 'Radio_B2_2'])
    d.set_actor_label(label)
    d.set_folder_path('Town/Doors')
    return d


count = 0
for b in L['buildings']:
    spec = next((v for k, v in SPEC.items() if b['type'].startswith(k)), None)
    if not spec:
        continue
    m = META[b['type']]
    tag = b['tag'] if b['hero'] else b['type'].replace('SM_B_', '')
    for (uu, w, h, dbl) in spec:
        u = m['door_u'] if uu is None else uu
        if dbl:
            half = w / 2
            hang(b, u - w / 2 + 0.02, half, h, True, 1.0, '%s_DoorL_%d' % (tag, count))
            hang(b, u + w / 2 - 0.02, half, h, False, 1.0, '%s_DoorR_%d' % (tag, count))
        else:
            hang(b, u - w / 2 + 0.02, w, h, True, 1.0, '%s_Door_%d' % (tag, count), frozen={'ArazHouse': True, 'FamilyHouse': 'family'}.get(b['tag'], False))
        count += 1
les.save_current_level()
print('doors hung for', count, 'openings;', len([a for a in eas.get_all_level_actors() if a.get_folder_path() == 'Town/Doors']), 'leaves')
