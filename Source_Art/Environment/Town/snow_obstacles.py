"""Keep-out circles for ground snow (editor; exec'd by place_araz_exterior.py and place_route_snow.py).
Reads every instanced prop the snow banks must not sit on or poke through: trees, fences, walls, vehicles, crates, shelters, lamps, poles.
Defines blocked(x, y) with x, y in metres (a hit within the circle's radius, radii include the half-length of a bank)."""
import unreal, math

_OBSTACLES = {   # label prefix -> radius in metres
    'Inst_Plane': 2.8, 'Inst_Spruce': 2.4, 'Props_Fence_Wire': 4.4, 'Props_Fence_Picket': 4.4, 'Props_Wall_Stone': 4.6,
    'Props_Car_Sedan': 4.6, 'Props_Pickup': 4.8, 'Props_Minibus': 5.2, 'Props_Tractor': 4.4, 'Props_Crate': 2.8, 'Props_Barrel': 2.4,
    'Props_Woodpile': 3.0, 'Props_TrashBin': 2.4, 'Props_BusShelter': 4.2, 'Shelters_': 4.2, 'Props_Bench': 2.8, 'Props_StreetLamp': 2.4,
    'Props_UtilityPole': 2.4, 'Props_Fountain': 6.0, 'Props_Monument': 6.0, 'Props_WaterTower': 6.0,
}
_CELL = 6.0
_grid = {}
_count = 0
for _a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if _a.get_class().get_name() != 'BuzInstanceActor':
        continue
    _lbl = _a.get_actor_label()
    _r = next((v for k, v in _OBSTACLES.items() if _lbl.startswith(k)), None)
    if _r is None:
        continue
    _c = _a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    for _i in range(_c.get_instance_count()):
        _t = _c.get_instance_transform(_i, True).translation
        _x, _y = _t.x / 100.0, _t.y / 100.0
        _grid.setdefault((int(_x // _CELL), int(_y // _CELL)), []).append((_x, _y, _r))
        _count += 1


def blocked(x, y, extra=0.0):
    cx, cy = int(x // _CELL), int(y // _CELL)
    for gx in (cx - 1, cx, cx + 1):
        for gy in (cy - 1, cy, cy + 1):
            for (ox, oy, r) in _grid.get((gx, gy), ()):
                if math.hypot(x - ox, y - oy) < r + extra:
                    return True
    return False


print('snow obstacles:', _count)
