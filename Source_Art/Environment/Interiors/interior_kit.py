"""Furniture and equipment for building interiors (runs inside Blender; metres; origin at the base centre; the piece faces +X).
Reuses the box/cylinder builder of the street props kit. Each mesh exports as SM_I_<Name>.fbx."""
import bpy, os

PROPS = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Props\props_kit.py"
src = open(PROPS, encoding='utf-8').read()
exec(src[:src.index('def wheels(')])
OUT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Interiors\FBX"
os.makedirs(OUT, exist_ok=True)
for extra, col in (('Fabric', (0.32, 0.18, 0.16)), ('WoodDark', (0.22, 0.15, 0.1)), ('Green', (0.35, 0.5, 0.45)), ('White', (0.85, 0.85, 0.82))):
    SL.append(extra)
    COL[extra] = col


def new(name):
    return P('SM_I_' + name)


def bed(name, L=2.0, W=0.95, dbl=False):
    p = new(name)
    w = 1.6 if dbl else W
    p.box(-L / 2, L / 2, -w / 2, w / 2, 0.08, 0.42, 'WoodDark', True)         # frame
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box(sx * (L / 2 - 0.06) - 0.04, sx * (L / 2 - 0.06) + 0.04, sy * (w / 2 - 0.06) - 0.04, sy * (w / 2 - 0.06) + 0.04, 0.0, 0.08, 'WoodDark')
    p.box(-L / 2 + 0.04, L / 2 - 0.04, -w / 2 + 0.04, w / 2 - 0.04, 0.42, 0.58, 'Fabric')   # mattress
    p.box(-L / 2 + 0.06, -L / 2 + 0.5, -w / 2 + 0.1, w / 2 - 0.1, 0.58, 0.68, 'White')    # pillow
    p.box(-L / 2 - 0.05, -L / 2, -w / 2, w / 2, 0.0, 1.0, 'WoodDark')             # headboard
    p.box(L / 2, L / 2 + 0.04, -w / 2, w / 2, 0.0, 0.55, 'WoodDark')
    p.box(-L / 2 + 0.2, L / 2 - 0.3, -w / 2 + 0.05, w / 2 - 0.05, 0.58, 0.64, 'Fabric')  # blanket
    p.finish()


def table(name, L=1.2, W=0.8, H=0.75):
    p = new(name)
    p.box(-L / 2, L / 2, -W / 2, W / 2, H - 0.05, H, 'Wood', True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box(sx * (L / 2 - 0.08) - 0.03, sx * (L / 2 - 0.08) + 0.03, sy * (W / 2 - 0.08) - 0.03, sy * (W / 2 - 0.08) + 0.03, 0.0, H - 0.05, 'WoodDark')
    p.finish()


def chair(name):
    p = new(name)
    p.box(-0.22, 0.22, -0.22, 0.22, 0.43, 0.47, 'Wood', True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box(sx * 0.19 - 0.02, sx * 0.19 + 0.02, sy * 0.19 - 0.02, sy * 0.19 + 0.02, 0.0, 0.43, 'WoodDark')
    p.box(-0.22, -0.18, -0.22, 0.22, 0.47, 0.9, 'Wood')           # backrest at -X, seat faces +X
    p.finish()


def sofa(name, L=1.9, W=0.85):
    p = new(name)
    p.box(-W / 2, W / 2, -L / 2, L / 2, 0.1, 0.45, 'Fabric', True)
    p.box(-W / 2, -W / 2 + 0.2, -L / 2, L / 2, 0.45, 0.85, 'Fabric')
    for sy in (-1, 1):
        p.box(-W / 2, W / 2, sy * (L / 2 - 0.1) - 0.1, sy * (L / 2 - 0.1) + 0.1, 0.45, 0.65, 'Fabric')
    p.finish()


def wardrobe(name, L=1.2, W=0.55, H=2.0):
    p = new(name)
    p.box(-W / 2, W / 2, -L / 2, L / 2, 0.0, H, 'Wood', True)
    p.box(W / 2, W / 2 + 0.02, -0.01, 0.01, 0.1, H - 0.1, 'WoodDark')
    p.box(W / 2, W / 2 + 0.03, 0.1, 0.14, 0.9, 1.1, 'Metal')
    p.box(W / 2, W / 2 + 0.03, -0.14, -0.1, 0.9, 1.1, 'Metal')
    p.finish()


def shelf_unit(name, L=1.6, W=0.4, H=1.9, shelves=5, back=True):
    """Open shelving: uprights at the ends, boards between, optionally a back panel."""
    p = new(name)
    for sy in (-1, 1):
        p.box(-W / 2, W / 2, sy * (L / 2 - 0.02) - 0.02, sy * (L / 2 - 0.02) + 0.02, 0.0, H, 'Wood', True)
    for i in range(shelves):
        z = 0.12 + i * (H - 0.2) / (shelves - 1)
        p.box(-W / 2, W / 2, -L / 2, L / 2, z, z + 0.03, 'Wood', True)
    if back:
        p.box(-W / 2 - 0.015, -W / 2, -L / 2, L / 2, 0.0, H, 'WoodDark')
    p.finish()


def market_shelf(name):
    """Double-sided metal shop gondola, 2.0 m long, 1.6 m high."""
    p = new(name)
    p.box(-0.3, 0.3, -1.0, 1.0, 0.0, 0.12, 'Metal', True)
    p.box(-0.02, 0.02, -1.0, 1.0, 0.12, 1.6, 'Metal', True)
    for sy in (-1, 1):
        p.box(-0.3, 0.3, sy * 0.98 - 0.02, sy * 0.98 + 0.02, 0.0, 1.6, 'Metal')
    for i in range(4):
        z = 0.3 + i * 0.3
        p.box(-0.3, 0.3, -1.0, 1.0, z, z + 0.025, 'Metal')
    p.finish()


def counter(name, L=2.4, W=0.7, H=1.0, till=True):
    p = new(name)
    p.box(-W / 2, W / 2, -L / 2, L / 2, 0.0, H - 0.05, 'Wood', True)
    p.box(-W / 2 - 0.06, W / 2 + 0.06, -L / 2 - 0.04, L / 2 + 0.04, H - 0.05, H, 'WoodDark')
    if till:
        p.box(-0.2, 0.15, 0.3, 0.7, H, H + 0.2, 'Metal')
        p.box(-0.18, -0.1, 0.32, 0.68, H + 0.2, H + 0.38, 'Metal')
    p.finish()


def fridge(name, W=0.7, H=1.8):
    p = new(name)
    p.box(-W / 2, W / 2, -W / 2, W / 2, 0.0, H, 'White', True)
    p.box(W / 2, W / 2 + 0.03, -0.02, 0.02, 0.8, 1.7, 'Metal')
    p.box(W / 2, W / 2 + 0.005, -W / 2, W / 2, 1.2, 1.205, 'Metal')
    p.finish()


def kitchen_unit(name, L=1.8, W=0.6, H=0.9):
    p = new(name)
    p.box(-W / 2, W / 2, -L / 2, L / 2, 0.08, H, 'Wood', True)
    p.box(-W / 2, W / 2, -L / 2, L / 2, 0.0, 0.08, 'WoodDark')
    p.box(-W / 2 - 0.02, W / 2 + 0.02, -L / 2 - 0.01, L / 2 + 0.01, H, H + 0.04, 'Stone')
    p.box(-0.15, 0.15, -0.55, -0.15, H + 0.04, H + 0.06, 'Metal')                # sink plate
    p.finish()


def gas_cooker(name):
    p = new(name)
    p.box(-0.3, 0.3, -0.3, 0.3, 0.0, 0.85, 'White', True)
    p.box(-0.3, 0.3, -0.3, 0.3, 0.85, 0.88, 'Metal')
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.cyl_z(sx * 0.12, sy * 0.12, 0.88, 0.9, 0.07, 'Metal', 10)
    p.finish()


def rug(name, L=2.4, W=1.6):
    p = new(name)
    p.box(-L / 2, L / 2, -W / 2, W / 2, 0.0, 0.015, 'Fabric')
    p.box(-L / 2 + 0.12, L / 2 - 0.12, -W / 2 + 0.12, W / 2 - 0.12, 0.015, 0.02, 'Plaster')
    p.finish()


def hosp_bed(name):
    p = new(name)
    p.box(-1.0, 1.0, -0.45, 0.45, 0.4, 0.46, 'Metal', True)
    p.box(-0.95, 0.95, -0.42, 0.42, 0.46, 0.58, 'White')
    p.box(-0.95, -0.45, -0.38, 0.38, 0.58, 0.66, 'White')
    p.box(-1.02, -1.0, -0.45, 0.45, 0.4, 1.0, 'Metal')
    p.box(1.0, 1.02, -0.45, 0.45, 0.4, 0.8, 'Metal')
    for sx in (-0.9, 0.9):
        for sy in (-0.4, 0.4):
            p.cyl_z(sx, sy, 0.05, 0.4, 0.025, 'Metal', 8)
            p.cyl_z(sx, sy, 0.0, 0.05, 0.045, 'Rubber', 8)
    p.finish()


def desk(name, L=1.5, W=0.75, H=0.76):
    p = new(name)
    p.box(-W / 2, W / 2, -L / 2, L / 2, H - 0.04, H, 'Wood', True)
    p.box(-W / 2 + 0.04, -W / 2 + 0.08, -L / 2 + 0.04, L / 2 - 0.04, 0.0, H - 0.04, 'WoodDark')
    p.box(-W / 2 + 0.04, W / 2 - 0.04, L / 2 - 0.5, L / 2 - 0.04, 0.0, H - 0.04, 'WoodDark')
    p.finish()


def med_cabinet(name, L=1.0, W=0.4, H=1.8):
    p = new(name)
    p.box(-W / 2, W / 2, -L / 2, L / 2, 0.0, H, 'White', True)
    p.box(W / 2, W / 2 + 0.02, -L / 2 + 0.05, L / 2 - 0.05, 0.9, H - 0.08, 'Glass')
    p.box(W / 2, W / 2 + 0.02, -L / 2 + 0.05, L / 2 - 0.05, 0.06, 0.84, 'Green')
    p.finish()


def screen_panel(name, L=1.6, H=1.6):
    p = new(name)
    for i in range(3):
        y0 = -L / 2 + i * L / 3
        p.box(-0.02, 0.02, y0, y0 + L / 3 - 0.02, 0.1, H, 'Green')
    p.box(-0.02, 0.02, -L / 2, L / 2, 0.06, 0.1, 'Metal')
    p.finish()


def waiting_bench(name, L=2.0):
    p = new(name)
    p.box(-0.22, 0.22, -L / 2, L / 2, 0.42, 0.47, 'Metal', True)
    p.box(-0.22, -0.18, -L / 2, L / 2, 0.47, 0.85, 'Metal')
    for sy in (-1, 1):
        p.box(-0.2, 0.2, sy * (L / 2 - 0.1) - 0.02, sy * (L / 2 - 0.1) + 0.02, 0.0, 0.42, 'Metal')
    p.finish()


def generator(name):
    p = new(name)
    p.box(-0.45, 0.45, -0.8, 0.8, 0.12, 1.0, 'Green', True)
    p.box(-0.5, 0.5, -0.85, 0.85, 0.0, 0.12, 'Metal')
    p.box(0.45, 0.48, -0.5, 0.5, 0.5, 0.9, 'Metal')                              # control panel
    p.cyl_z(-0.15, -0.5, 1.0, 1.35, 0.06, 'Metal', 8)                           # exhaust
    for i in range(3):
        p.box(-0.46, 0.46, 0.5 + i * 0.1 - 0.5, 0.52 + i * 0.1 - 0.5, 0.2, 0.9, 'Metal')
    p.finish()


def workbench(name, L=2.4, W=0.8, H=0.95):
    p = new(name)
    p.box(-W / 2, W / 2, -L / 2, L / 2, H - 0.06, H, 'Wood', True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box(sx * (W / 2 - 0.06) - 0.04, sx * (W / 2 - 0.06) + 0.04, sy * (L / 2 - 0.08) - 0.04, sy * (L / 2 - 0.08) + 0.04, 0.0, H - 0.06, 'Metal')
    p.box(-W / 2 + 0.04, W / 2 - 0.04, -L / 2 + 0.06, L / 2 - 0.06, 0.25, 0.3, 'WoodDark')
    p.box(0.05, 0.2, 0.6, 0.78, H, H + 0.14, 'Metal')                            # vise
    p.finish()


def tool_rack(name, L=2.0, H=1.2):
    """Wall board with hanging tools; the board sits at -X (against the wall)."""
    p = new(name)
    p.box(-0.03, 0.0, -L / 2, L / 2, 0.0, H, 'WoodDark')
    for i in range(7):
        y = -L / 2 + 0.15 + i * (L - 0.3) / 6
        p.box(0.0, 0.03, y - 0.015, y + 0.015, 0.2, 0.9 + (i % 3) * 0.1, 'Metal')
        p.box(0.0, 0.03, y - 0.04, y + 0.04, 0.85 + (i % 3) * 0.1, 0.95 + (i % 3) * 0.1, 'Wood')
    p.finish()


def engine_block(name):
    p = new(name)
    p.box(-0.35, 0.35, -0.3, 0.3, 0.05, 0.5, 'Metal', True)
    for i in range(4):
        p.cyl_z(-0.2 + i * 0.13, 0.0, 0.5, 0.65, 0.05, 'Metal', 8)
    p.box(-0.4, 0.4, -0.35, 0.35, 0.0, 0.05, 'WoodDark')
    p.finish()


def tire_stack(name):
    p = new(name)
    for i in range(4):
        res = bmesh.ops.create_cone(p.bm, cap_ends=True, segments=14, radius1=0.33, radius2=0.33, depth=0.2)
        for v in res['verts']:
            v.co = (v.co.x, v.co.y, i * 0.2 + 0.1 + v.co.z)
        for f in {f for v in res['verts'] for f in v.link_faces}:
            f.material_index = SL.index('Rubber')
    p.cols.append((-0.33, 0.33, -0.33, 0.33, 0.0, 0.8))
    p.finish()


def stove(name):
    """Iron stove with a pipe running up to the ceiling (2.6 m)."""
    p = new(name)
    p.box(-0.22, 0.22, -0.3, 0.3, 0.2, 0.75, 'Metal', True)
    for sx in (-0.18, 0.18):
        for sy in (-0.26, 0.26):
            p.box(sx - 0.02, sx + 0.02, sy - 0.02, sy + 0.02, 0.0, 0.2, 'Metal')
    p.box(0.22, 0.24, -0.1, 0.1, 0.3, 0.55, 'Rubber')                            # door
    p.cyl_z(-0.1, 0.0, 0.75, 2.45, 0.06, 'Metal', 10)
    p.finish()


def barrel_stove(name):
    p = new(name)
    p.cyl_z(0.0, 0.0, 0.15, 0.95, 0.3, 'Metal', 12, True)
    for sx in (-0.22, 0.22):
        p.box(sx - 0.03, sx + 0.03, -0.03, 0.03, 0.0, 0.15, 'Metal')
    p.cyl_z(0.0, 0.0, 0.95, 2.9, 0.07, 'Metal', 10)
    p.finish()


def samovar(name):
    p = new(name)
    p.cyl_z(0, 0, 0.0, 0.35, 0.12, 'Metal', 12)
    p.cyl_z(0, 0, 0.35, 0.45, 0.06, 'Metal', 10)
    p.cyl_z(0, 0, 0.45, 0.5, 0.1, 'Metal', 10)
    p.finish()


def stool(name):
    p = new(name)
    p.cyl_z(0, 0, 0.42, 0.46, 0.18, 'Wood', 10, True)
    for a in range(3):
        import math
        x, y = 0.12 * math.cos(a * 2.094), 0.12 * math.sin(a * 2.094)
        p.box(x - 0.015, x + 0.015, y - 0.015, y + 0.015, 0.0, 0.42, 'WoodDark')
    p.finish()


def crate_stack(name):
    p = new(name)
    p.box(-0.4, 0.4, -0.3, 0.3, 0.0, 0.5, 'Wood', True)
    p.box(-0.35, 0.35, -0.25, 0.25, 0.5, 1.0, 'Wood', True)
    for z in (0.17, 0.34, 0.67, 0.84):
        p.box(-0.405, 0.405, -0.305, 0.305, z, z + 0.02, 'WoodDark')
    p.finish()


def cardboard_boxes(name):
    p = new(name)
    p.box(-0.3, 0.3, -0.25, 0.25, 0.0, 0.35, 'Plaster', True)
    p.box(-0.22, 0.22, -0.18, 0.18, 0.35, 0.65, 'Plaster', True)
    p.finish()


def reception_desk(name):
    p = new(name)
    p.box(-0.4, 0.4, -1.6, 1.6, 0.0, 1.05, 'White', True)
    p.box(-0.45, 0.45, -1.65, 1.65, 1.05, 1.1, 'Wood')
    p.finish()


def lamp_ceiling(name):
    p = new(name)
    p.box(-0.3, 0.3, -0.06, 0.06, 0.0, 0.05, 'Light')
    p.finish()


def pipe(name, h=2.0):
    p = new(name)
    p.cyl_z(0, 0, 0.0, h, 0.07, 'Metal', 10)
    p.finish()


def gas_lamp(name):
    """Small oil/gas lamp: brass base, glass chimney, cap and a carrying ring (about 0.32 m tall)."""
    p = new(name)
    p.cyl_z(0, 0, 0.0, 0.03, 0.09, 'Metal', 12)
    p.cyl_z(0, 0, 0.03, 0.10, 0.07, 'Metal', 12)
    p.cyl_z(0, 0, 0.10, 0.27, 0.055, 'Glass', 12)
    p.cyl_z(0, 0, 0.12, 0.17, 0.018, 'Light', 8)                                  # flame body
    p.cyl_z(0, 0, 0.27, 0.30, 0.065, 'Metal', 12)
    p.box(-0.004, 0.004, -0.04, 0.04, 0.30, 0.34, 'Metal')
    p.finish()


def floor_slab(name):
    """1 m square, 2 cm thick; scaled over a floor whose building material takes snow (the workshop's concrete)."""
    p = new(name)
    p.box(-0.5, 0.5, -0.5, 0.5, 0.0, 0.02, 'Concrete')
    p.finish()


clear()
gas_lamp('GasLamp')
floor_slab('FloorSlab')
pipe('Pipe2m')
for n in ('Bed', 'BedDouble'):
    bed(n, dbl=(n == 'BedDouble'))
table('Table')
table('TableLong', 1.8, 0.9)
chair('Chair')
sofa('Sofa')
wardrobe('Wardrobe')
shelf_unit('Bookshelf')
shelf_unit('ShelfWall', 2.0, 0.45, 2.0, 5)
market_shelf('MarketShelf')
counter('Counter')
counter('CounterShort', 1.6, 0.7, 1.0, False)
fridge('Fridge')
kitchen_unit('KitchenUnit')
gas_cooker('GasCooker')
rug('Rug')
hosp_bed('HospitalBed')
desk('Desk')
med_cabinet('MedCabinet')
screen_panel('ScreenPanel')
waiting_bench('WaitingBench')
generator('Generator')
workbench('Workbench')
tool_rack('ToolRack')
engine_block('EngineBlock')
tire_stack('TireStack')
stove('Stove')
barrel_stove('BarrelStove')
samovar('Samovar')
stool('Stool')
crate_stack('CrateStack')
cardboard_boxes('Boxes')
reception_desk('ReceptionDesk')
print('interior kit exported')
