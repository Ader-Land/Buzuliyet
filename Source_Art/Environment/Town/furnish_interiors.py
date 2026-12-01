"""Furnishes every building interior on L_Town with the SM_I_* kit (editor). Idempotent: clears folder Town/Interiors first.
Layouts are written per building type in the building's Blender frame (+X right, +Y toward the back wall, front at -Y, metres);
phi is the Blender-frame facing angle of a piece (0 = +X, 90 = +Y, 270 = toward the front door). One HISM actor per mesh."""
import unreal, json, math, os, random

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))
T = 0.30
FH = 2.6

SIZE = {'Bed': (2.1, 0.95), 'BedDouble': (2.1, 1.6), 'Table': (1.2, 0.8), 'TableLong': (1.8, 0.9), 'Chair': (0.44, 0.44), 'Sofa': (0.85, 1.9),
        'Wardrobe': (0.58, 1.2), 'Bookshelf': (0.41, 1.6), 'ShelfWall': (0.47, 2.0), 'MarketShelf': (0.6, 2.0), 'Counter': (0.82, 2.48),
        'CounterShort': (0.82, 1.68), 'Fridge': (0.73, 0.7), 'KitchenUnit': (0.64, 1.82), 'GasCooker': (0.6, 0.6), 'Rug': (2.4, 1.6),
        'HospitalBed': (2.04, 0.9), 'Desk': (0.75, 1.5), 'MedCabinet': (0.42, 1.0), 'ScreenPanel': (0.04, 1.6), 'WaitingBench': (0.44, 2.0),
        'Generator': (1.0, 1.7), 'Workbench': (0.8, 2.4), 'ToolRack': (0.06, 2.0), 'EngineBlock': (0.8, 0.7), 'TireStack': (0.64, 0.66),
        'Stove': (0.46, 0.6), 'BarrelStove': (0.6, 0.6), 'Samovar': (0.24, 0.24), 'Stool': (0.34, 0.36), 'CrateStack': (0.81, 0.61),
        'Boxes': (0.6, 0.5), 'ReceptionDesk': (0.9, 3.3), 'Pipe2m': (0.14, 0.14), 'P:SM_P_Tractor': (3.9, 2.1), 'FloorSlab': (1.0, 1.0)}


class Room:
    """Collects the pieces of one floor of one building, rejecting anything outside the walls, on a keep-out zone or overlapping another piece."""

    def __init__(self, xa, xb, ya, yb, z=0.0, keep=()):
        self.xa, self.xb, self.ya, self.yb, self.z = xa, xb, ya, yb, z
        self.keep = list(keep)
        self.items = []
        self.rects = []

    def rect(self, mesh, x, y, phi, scale):
        sx, sy = SIZE[mesh]
        sx, sy = sx * scale[0], sy * scale[1]
        if round(phi) % 180 == 90:
            sx, sy = sy, sx
        return (x - sx / 2, x + sx / 2, y - sy / 2, y + sy / 2)

    def add(self, mesh, x, y, phi, z=0.0, scale=(1, 1, 1), ontop=False, free=False):
        r = self.rect(mesh, x, y, phi, scale)
        e = 0.03
        if r[0] < self.xa - e or r[1] > self.xb + e or r[2] < self.ya - e or r[3] > self.yb + e:
            return False
        if not free and not ontop:
            for k in self.keep:
                if r[0] < k[1] and r[1] > k[0] and r[2] < k[3] and r[3] > k[2]:
                    return False
            for o in self.rects:
                if r[0] < o[1] - 0.02 and r[1] > o[0] + 0.02 and r[2] < o[3] - 0.02 and r[3] > o[2] + 0.02:
                    return False
        self.items.append((mesh, x, y, self.z + z, phi, scale))
        if not free and not ontop:
            self.rects.append(r)
        return True

    def first(self, mesh, cands, phi, **kw):
        """Place at the first candidate (x, y) that fits; returns it or None."""
        for (x, y) in cands:
            if self.add(mesh, x, y, phi, **kw):
                return (x, y)
        return None


def dining(room, cx, cy, table='Table', chairs=2, opt_rng=None):
    pos = room.first(table, [(cx, cy), (cx + 0.5, cy), (cx - 0.5, cy), (cx, cy + 0.5), (cx, cy - 0.5)], 0)
    if not pos:
        return
    x, y = pos
    sy = SIZE[table][1]
    room.add('Chair', x, y - sy / 2 - 0.22, 90)
    if chairs >= 2:
        room.add('Chair', x, y + sy / 2 + 0.22, 270)


def kitchen(room, xs, yb_wall, with_fridge=True):
    """Kitchen run along the back wall: units facing the front, a fridge at the end."""
    p = room.first('KitchenUnit', [(x, yb_wall - 0.33) for x in xs], 270)
    if p and with_fridge:
        room.first('Fridge', [(p[0] + 1.35, yb_wall - 0.38), (p[0] - 1.35, yb_wall - 0.38)], 270)
    return p


def cottage_rooms(W, D, meta, opt):
    """Returns (living, bedroom) rooms in the Blender frame; None when a room is too narrow."""
    ya, yb = -D / 2 + T, D / 2 - T
    xa, xb = -W / 2 + T, W / 2 - T
    px = meta['part_x']
    door_x = -W / 2 + meta['door_u']
    keep_door = (door_x - 0.85, door_x + 0.85, ya, ya + 1.3)
    gap = (px - 0.7, px + 0.7, -0.75, 0.7)
    left = (xa, px - 0.075)
    right = (px + 0.075, xb)
    living, bed = (left, right) if door_x < px else (right, left)
    return ya, yb, px, living, bed, [keep_door, gap]


def layout_cottage(W, D, meta, rng, hero=False):
    ya, yb, px, living, bed, keep = cottage_rooms(W, D, meta, None)
    items = []
    lv = Room(living[0], living[1], ya, yb, 0.0, keep)
    bd = Room(bed[0], bed[1], ya, yb, 0.0, keep)
    wl, wb = living[1] - living[0], bed[1] - bed[0]
    mid = (living[0] + living[1]) / 2
    living_on_left = living[1] < px
    # kitchen at the back wall
    if wl >= 2.4:
        kitchen(lv, ([living[0] + 1.1, living[1] - 1.1, mid] if rng.random() < 0.5 else [living[1] - 1.1, living[0] + 1.1, mid]), yb)
    # sofa against the partition, bookshelf on the outer wall
    if wl >= 3.0 and rng.random() < 0.85:
        sx = px - 0.075 - 0.43 if living_on_left else px + 0.075 + 0.43
        lv.first('Sofa', [(sx, -1.7), (sx, 1.4)], 180 if living_on_left else 0)
    outer = living[0] + 0.21 if living_on_left else living[1] - 0.21
    if wl >= 3.4 and rng.random() < 0.6:
        lv.first('Bookshelf', [(outer, -1.2), (outer, 1.0)], 0 if living_on_left else 180)
    if wl >= 2.6:
        if rng.random() < 0.75:
            dining(lv, mid, 0.2)
        if rng.random() < 0.7 and wl >= 3.0:
            lv.add('Rug', mid, 0.2, 90 if rng.random() < 0.5 else 0, free=True)
    # bedroom
    if wb >= 1.9:
        bmid = (bed[0] + bed[1]) / 2
        bed_on_left = bed[1] < px
        kind = 'BedDouble' if wb >= 3.3 else 'Bed'
        bd.first(kind, [(bmid, yb - 1.06)], 270)
        outer_b = bed[0] + 0.3 if bed_on_left else bed[1] - 0.3
        bd.first('Wardrobe', [(outer_b, ya + 0.78), (outer_b, ya + 1.6)], 0 if bed_on_left else 180)
        if wb >= 3.0:
            bd.first('Desk', [(bmid, ya + 0.5)], 270)
    elif wb >= 1.3:
        bd.first('Wardrobe', [((bed[0] + bed[1]) / 2, yb - 0.31)], 270)
    return lv.items + bd.items


def layout_house2f(W, D, meta, rng, hero=False):
    ya, yb = -D / 2 + T, D / 2 - T
    xa, xb = -W / 2 + T, W / 2 - T
    px = meta['part_x']
    door_x = -W / 2 + meta['door_u']
    sx0, sx1, sy0, sy1 = meta['stair_x0'], meta['stair_x1'], meta['stair_y0'], meta['stair_y1']
    stairs_g = (sx0 - 0.1, sx1 + 0.1, sy0 - 0.1, sy1 + 0.3)
    stairs_u = (sx0 - 0.1, sx1 + 0.1, sy0 - 0.1, sy1 + 0.9)
    keep_door = (door_x - 0.85, door_x + 0.85, ya, ya + 1.4)
    gap = (px - 0.7, px + 0.7, -0.75, 0.75)
    left, right = (xa, px - 0.075), (px + 0.075, xb)
    living, kit = (left, right) if door_x < px else (right, left)
    items = []
    lv = Room(living[0], living[1], ya, yb, 0.0, [keep_door, gap, stairs_g])
    kt = Room(kit[0], kit[1], ya, yb, 0.0, [keep_door, gap, stairs_g])
    lmid, kmid = sum(living) / 2, sum(kit) / 2
    on_left = living[1] < px
    sx = px - 0.075 - 0.43 if on_left else px + 0.075 + 0.43
    lv.first('Sofa', [(sx, -1.6), (sx, 1.5)], 180 if on_left else 0)
    lv.add('Rug', lmid, 0.1, 90, free=True)
    lv.first('Bookshelf', [(living[0] + 0.21 if on_left else living[1] - 0.21, 1.2), (living[0] + 0.21 if on_left else living[1] - 0.21, -1.2)], 0 if on_left else 180)
    dining(lv, lmid, 0.1)
    kitchen(kt, [kit[0] + 1.1, kit[1] - 1.1, kmid], yb)
    dining(kt, kmid, -0.2, 'Table')
    up = []
    ya2 = -D / 2 - 0.55 + T
    for (rm, big) in ((left, rm_big(left, right)), (right, not rm_big(left, right))):
        u = Room(rm[0], rm[1], ya2, yb, FH, [(px - 0.7, px + 0.7, -0.75, 0.75), stairs_u])
        wm = rm[1] - rm[0]
        mid = sum(rm) / 2
        outer_left = rm[1] < px
        if not (hero and big):                 # the family house's own bed is the ABuzBed actor (place_family_house.py)
            u.first('BedDouble' if big else 'Bed', [(mid, yb - 1.06)], 270)
        u.first('Wardrobe', [(rm[0] + 0.3 if outer_left else rm[1] - 0.3, ya2 + 0.8), (rm[0] + 0.3 if outer_left else rm[1] - 0.3, ya2 + 1.7)], 0 if outer_left else 180)
        if not big:
            u.first('Desk', [(mid, ya2 + 0.5)], 270)
            u.first('Chair', [(mid, ya2 + 1.2)], 270)
        else:
            u.add('Rug', mid, 0.2, 90, free=True)
        up += u.items
    return lv.items + kt.items + up


def rm_big(a, b):
    return (a[1] - a[0]) >= (b[1] - b[0])


def layout_apartment(W, D, meta, rng, floors):
    xa, xb = -W / 2 + T, W / 2 - T
    ya, yb = -D / 2 + T, D / 2 - T
    FHa = 2.9
    items = []
    stairs = (-W / 2 + 0.3, -W / 2 + 2.0, -D / 2 + 0.3, -D / 2 + 0.5 + 15 * 0.27 + 1.0)
    for s in range(floors):
        keep = [stairs]
        if s == 0:
            keep.append((-1.2, 1.2, ya, ya + 1.8))
        r = Room(xa, xb, ya, yb, s * FHa, keep)
        kitchen(r, [xa + 1.3, xa + 3.3], yb, True)
        dining(r, xa + 3.2, 0.9)
        r.add('Rug', xb - 2.6, -2.4, 90, free=True)
        r.first('Sofa', [(xb - 0.5, -2.4)], 180)
        r.first('BedDouble', [(xb - 1.0, yb - 1.06)], 270)
        r.first('Bed', [(xb - 3.2, yb - 1.06), (xb - 2.8, yb - 1.06)], 270)
        r.first('Wardrobe', [(xb - 0.3, 0.6), (xb - 0.3, 1.8)], 180)
        r.first('Bookshelf', [(xa + 0.22, 1.9), (xa + 0.22, 0.4)], 0)
        items += r.items
    return items


def layout_market(W, D, meta, rng):
    xa, xb, ya, yb = -W / 2 + T, W / 2 - T, -D / 2 + T, D / 2 - T
    py = D / 2 - 2.4                       # partition line; the storeroom lies behind it
    door_x = -W / 2 + meta['door_u']
    keep = [(door_x - 1.1, door_x + 1.1, ya, ya + 1.6), (-1.4, 0.4, py - 0.9, py + 1.5)]
    r = Room(xa, xb, ya, py - 0.1, 0.0, keep)
    for y in (-0.7, 0.9):
        for x in (-4.6, -2.5, 1.6, 3.7):
            if (x, y) in ((-2.5, 0.9), (3.7, -0.7)):
                continue                       # these two lie toppled in the panic (place_market.py)
            r.add('MarketShelf', x, y, 90)
    r.add('Counter', xb - 0.5, -2.85, 180)
    r.add('Fridge', xb - 0.4, 0.3, 180)
    r.add('CrateStack', xa + 0.5, ya + 0.5, 0)
    r.add('Boxes', xa + 0.45, ya + 1.2, 0)
    s = Room(xa, xb, py + 0.1, yb, 0.0, [(-1.4, 0.4, py, py + 1.6)])
    for x in (-4.5, -2.4, 1.4, 3.5):
        s.add('ShelfWall', x, yb - 0.235, 270)
    s.add('CrateStack', xb - 0.5, py + 0.7, 0)
    s.add('CrateStack', xb - 0.5, py + 1.4, 0)
    s.add('Boxes', xa + 0.45, py + 0.55, 0)
    s.add('Boxes', xa + 1.2, py + 0.55, 0)
    return r.items + s.items


def layout_hospital(W, D, meta, rng):
    xa, xb, ya, yb = -W / 2 + T, W / 2 - T, -D / 2 + T, D / 2 - T
    items = []
    stairs = (-9.5, -8.1, -5.5, -0.4)
    gaps = [(-6.3, -4.6), (-0.7, 1.0), (4.7, 6.4)]
    for z, floor in ((0.0, 0), (3.3, 1)):
        if floor == 0:
            front = Room(xa, xb, ya, 0.42, z, [stairs, (-1.6, 1.6, ya, ya + 2.2)] + [(g[0], g[1], -1.4, 0.45) for g in gaps])
            front.add('ReceptionDesk', 4.2, -1.8, 270)
            front.add('Chair', 4.2, -0.85, 270)
            for x in (-6.0, -3.7, 3.7, 6.0):
                front.add('WaitingBench', x, ya + 0.24, 90)
            front.add('Desk', -3.0, -1.8, 270)
            front.add('Chair', -3.0, -0.9, 270)
            front.add('MedCabinet', -6.4, -0.4 - 0.2, 270, free=False)
            back = Room(xa, xb, 0.58, yb, z, [(g[0], g[1], 0.5, 1.9) for g in gaps])
            for x in (-8.5, -7.3, -6.1, 3.3, 4.5, 5.7):
                if x == 3.3:
                    continue                   # the usable bed (ABuzBed, place_hospital_interior.py) stands here
                back.add('HospitalBed', x, yb - 1.04, 270)
            for x in (-3.0, -1.9, 1.9, 3.0):
                pass
            back.add('MedCabinet', -2.6, yb - 0.23, 270)
            back.add('MedCabinet', -1.5, yb - 0.23, 270)
            back.add('Generator', 7.9, yb - 0.55, 270)
            back.add('ScreenPanel', -7.9, 2.2, 0)
            back.add('Desk', -3.2, 2.9, 270)
            back.add('Chair', -3.2, 3.75, 270)
            items += front.items + back.items
        else:
            up = Room(xa, xb, ya, yb, z, [stairs])
            for i in range(10):
                up.add('HospitalBed', -7.0 + i * 1.7, yb - 1.04, 270)
            for i in range(8):
                up.add('HospitalBed', -6.2 + i * 1.7, ya + 1.04, 90)
            up.add('MedCabinet', -0.8, 0.0, 0)
            items += up.items
    return items


def layout_workshop(W, D, meta, rng):
    xa, xb, ya, yb = -W / 2 + T, W / 2 - T, -D / 2 + T, D / 2 - T
    py = D / 2 - 3.0
    keep = [(-7.0, 1.8, ya, ya + 3.2), (2.9, 4.1, ya, ya + 1.8), (-8.2, -6.6, py - 1.0, py + 0.8)]
    h = Room(xa, xb, ya, py - 0.1, 0.0, keep)
    # the building's concrete floor takes world-space snow, so a snow-free slab covers it
    fl = Room(xa, xb, ya, yb, 0.0)
    fl.add('FloorSlab', 0.0, 0.0, 0, scale=(xb - xa, yb - ya, 1), free=True)
    # the tractor is the ABuzVehicleRepair actor (place_workshop_interior.py)
    for y in (-3.4, -0.9, 1.6):
        h.add('Workbench', xb - 0.42, y, 180)
        h.add('ToolRack', xb - 0.03, y, 180, z=1.3, ontop=True)
    h.add('EngineBlock', xb - 0.5, -0.9, 180, z=0.95, ontop=True)
    h.add('TireStack', xa + 0.5, ya + 0.5, 0)
    h.add('TireStack', xa + 1.3, ya + 0.5, 0)
    h.add('CrateStack', xa + 0.5, 1.6, 0)
    h.add('CrateStack', xa + 0.5, 0.8, 0)
    h.add('Boxes', xb - 0.5, ya + 0.5, 0)
    h.add('ShelfWall', 5.0, py - 0.28, 270)
    b = Room(xa, xb, py + 0.1, yb, 0.0, [(-8.2, -6.6, py, py + 1.4)])
    # the workshop stove (ABuzFireSource with its own flue) stands at (-6.0, 4.8): place_workshop_interior.py
    b.add('Desk', 2.5, yb - 0.55, 270)
    b.add('Chair', 2.5, yb - 1.35, 90)
    for x in (-3.0, -0.9, 5.2):
        b.add('ShelfWall', x, yb - 0.235, 270)
    b.add('Boxes', xb - 0.45, py + 0.6, 0)
    b.add('Stool', -4.2, 4.9, 0)
    return fl.items + h.items + b.items


def layout_teahouse(W, D, meta, rng):
    xa, xb, ya, yb = -W / 2 + T, W / 2 - T, -D / 2 + T, D / 2 - T
    door_x = -W / 2 + meta['door_u']
    # keep-out for the working stove (SM_Item_Stove with its own flue) that place_exit_scene.py puts in the front-right corner
    r = Room(xa, xb, ya, yb, 0.0, [(door_x - 0.85, door_x + 0.85, ya, ya + 1.3), (xb - 1.1, xb, ya, ya + 1.2)])
    r.add('Counter', 1.5, yb - 0.5, 270)
    r.add('Samovar', 2.2, yb - 0.5, 0, z=1.0, ontop=True)
    for x in (0.6, 1.5, 2.4):
        r.add('Stool', x, yb - 1.25, 0)
    r.add('ShelfWall', -2.4, yb - 0.235, 270)
    dining(r, -2.3, 0.4)
    dining(r, 0.5, -0.5)
    dining(r, 2.3, -0.9)
    r.add('Rug', -0.1, -0.4, 0, free=True)
    return r.items


def layout_shed(W, D, meta, rng):
    xa, xb, ya, yb = -W / 2 + T, W / 2 - T, -D / 2 + T, D / 2 - T
    door_x = -W / 2 + meta['door_u']
    r = Room(xa, xb, ya, yb, 0.0, [(door_x - 1.0, door_x + 1.0, ya, ya + 1.1), (xb - 2.1, xb, yb - 1.4, yb)])
    r.add('Workbench', xa + 0.42, 0.2, 0)
    r.add('CrateStack', xa + 0.5, yb - 0.4, 0)
    r.add('Boxes', door_x + 0.8, yb - 0.35, 0)
    r.add('TireStack', xb - 0.4, ya + 0.4, 0)
    return r.items


def layout_mosque(W, D, meta, rng):
    xa, xb, ya, yb = -W / 2 + T, W / 2 - T, -D / 2 + T, D / 2 - T
    r = Room(xa, xb, ya, yb, 0.0, [(-1.5, 1.5, ya, ya + 1.6)])
    for y in (-0.8, 1.8, 4.4):
        for x in (-3.6, 0.0, 3.6):
            r.add('Rug', x, y, 90, free=True)
    return r.items


def layout_araz(W, D, meta, rng):
    """Araz's house: the survival actors (stove, bed, pickups) stay where place_araz_house.py puts them; this adds the furniture around them."""
    xa, xb, ya, yb = -W / 2 + T, W / 2 - T, -D / 2 + T, D / 2 - T
    px = meta['part_x']
    door_x = -W / 2 + meta['door_u']
    r = Room(xa, xb, ya, yb, 0.0, [(door_x - 0.85, door_x + 0.85, ya, ya + 1.4), (px - 0.7, px + 0.7, -0.75, 0.75),
                                   (-3.5, -2.5, 1.7, 2.9),          # stove
                                   (2.5, 3.9, 0.9, 2.8)])           # bed
    r.add('KitchenUnit', -0.25, yb - 0.33, 270, free=True)           # counter that carries the pickups
    r.add('KitchenUnit', xb - 0.33, 0.05, 180, free=True)            # chest that carries the clothes
    r.add('Rug', -1.2, -0.3, 90, free=True)
    r.add('Sofa', px - 0.075 - 0.43, -1.8, 180)
    dining(r, -2.4, -0.3)
    r.add('Wardrobe', xb - 0.3, ya + 0.8, 180)
    r.add('Bookshelf', xa + 0.22, -1.6, 0)
    return r.items


LAYOUTS = {
    'Cottage': layout_cottage, 'House2F': layout_house2f, 'Shop': layout_market, 'Hospital': layout_hospital, 'Workshop': layout_workshop,
    'TeaHouse': layout_teahouse, 'Shed': layout_shed, 'Mosque': layout_mosque,
}

# ------------------------------------------------------------------------------------------------ placement
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
FOLDER = 'Town/Interiors'
for a in list(eas.get_all_level_actors()):
    if a.get_folder_path() == FOLDER:
        eas.destroy_actor(a)

inst_cls = unreal.load_class(None, '/Script/Buzuliyet.BuzInstanceActor')
PER_MESH = {}
placed = skipped = 0
for idx, b in enumerate(L['buildings']):
    t = b['type']
    m = META[t]
    rng = random.Random(idx * 7919 + 13)
    key = t.replace('SM_B_', '').split('_')[0]
    if b['tag'] == 'ArazHouse':
        items = layout_araz(m['W'], m['D'], m, rng)
    elif key == 'Apartment':
        items = layout_apartment(m['W'], m['D'], m, rng, m['floors'])
    elif key in LAYOUTS:
        items = LAYOUTS[key](m['W'], m['D'], m, rng, ) if key not in ('Cottage', 'House2F') else LAYOUTS[key](m['W'], m['D'], m, rng, b['hero'])
    else:
        continue
    ang = math.radians(b['yaw'])
    ca, sa = math.cos(ang), math.sin(ang)
    for (mesh, bx, by, z, phi, scale) in items:
        lx, ly = bx, -by
        loc = unreal.Vector((b['x'] + lx * ca - ly * sa) * 100, (b['y'] + lx * sa + ly * ca) * 100, (b['z'] + z) * 100)
        PER_MESH.setdefault(mesh, []).append(unreal.Transform(loc, unreal.Rotator(roll=0, pitch=0, yaw=b['yaw'] - phi), unreal.Vector(*scale)))
        placed += 1

for mesh, tr in PER_MESH.items():
    path = '/Game/Buzuliyet/Environment/Props/' + mesh[2:] if mesh.startswith('P:') else '/Game/Buzuliyet/Environment/Interiors/SM_I_' + mesh
    a = eas.spawn_actor_from_class(inst_cls, unreal.Vector(0, 0, 0))
    a.set_actor_label('Interiors_' + mesh.replace('P:', ''))
    a.set_folder_path(FOLDER)
    sm = unreal.load_asset(path)
    a.set_mesh(sm)
    if mesh.startswith('P:'):
        # street props carry snow-taking materials; swap them for the snow-free interior ones
        comp = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
        for i, s in enumerate(list(sm.static_materials)):
            nm = str(s.material_slot_name).replace('V_', '')          # vehicle meshes name their slots V_<slot>
            if nm == 'Paint' and 'Tractor' in sm.get_name():
                nm = 'PaintTractor'                                   # MI_I_PaintTractor (make_vehicle_paints.py)
            mp = '/Game/Buzuliyet/Environment/Materials/MI_I_' + nm
            if unreal.EditorAssetLibrary.does_asset_exist(mp):
                comp.set_material(i, unreal.load_asset(mp))
    a.add_instances_from_transforms(tr)
    a.set_cull_distance(7000)
les.save_current_level()
print('furnished: pieces', placed, 'mesh types', len(PER_MESH))
