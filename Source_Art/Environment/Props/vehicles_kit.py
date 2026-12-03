"""The town's vehicles: SM_P_Car_Sedan, SM_P_Pickup, SM_P_Minibus, SM_P_Tractor (runs in Blender; see vehicles_lib.py).
Run: blender.exe -b --factory-startup --python vehicles_kit.py [-- Sedan Pickup ...]   (default: all)
Generic late-80s / 90s regional look, no real make or model. Budget: ~4-6k triangles per vehicle (HISM instances, non-Nanite because of the glass)."""
import sys
HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Props"
exec(open(HERE + r"\vehicles_lib.py", encoding='utf-8').read())

WANT = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


# ================================================================================================= sedan
def sedan(name='SM_P_Car_Sedan', open_trunk=False):
    """open_trunk: the boot is cut open and its lid stands up (the abandoned car by the market: crowbar and jack lie in the boot)."""
    c = Car(name)
    # (x, z_bottom, belt, top, half-width at the belt, half-width at the roof, crown)
    keys = [(-2.10, 0.34, 0.74, 0.80, 0.58, 0.54, 0.0), (-2.07, 0.30, 0.78, 0.88, 0.70, 0.64, 0.0), (-1.98, 0.27, 0.82, 0.95, 0.79, 0.72, 0.0),
            (-1.60, 0.25, 0.84, 0.99, 0.83, 0.76, 0.01), (-1.18, 0.25, 0.85, 1.00, 0.83, 0.76, 0.01), (-0.98, 0.25, 0.85, 1.14, 0.83, 0.73, 0.03),
            (-0.60, 0.25, 0.85, 1.40, 0.83, 0.68, 0.05), (0.38, 0.25, 0.85, 1.42, 0.83, 0.68, 0.05), (0.62, 0.25, 0.85, 1.20, 0.83, 0.72, 0.03),
            (0.92, 0.25, 0.85, 0.98, 0.83, 0.76, 0.02), (1.65, 0.26, 0.85, 0.93, 0.83, 0.76, 0.02), (1.98, 0.28, 0.80, 0.86, 0.78, 0.72, 0.0),
            (2.07, 0.31, 0.72, 0.78, 0.68, 0.64, 0.0), (2.10, 0.36, 0.66, 0.72, 0.56, 0.52, 0.0)]
    xs = sorted(set([k[0] for k in keys] + [round(-1.3 + 0.1 * i, 3) for i in range(25)] + [-1.85, -1.6, -1.45, 1.2, 1.45, 1.7, 1.85]))
    c.adopt(c.loft(xs, lambda x: section(*interp(keys, x))))
    # wheel arches
    WX, WY, R = (1.32, -1.25), (0.74,), 0.31
    cut = arch_cutters(WX, (0.76, -0.76), R, 0.5)
    if open_trunk:
        box_cutter(-2.02, -1.20, -0.70, 0.70, 0.50, 1.2, 'Interior', cut)        # the boot, dark inside
    c.cut(cut)
    # glass: windscreen, rear window, side windows (pillars stay paint); door panels
    belt = 0.85
    c.inset_glass(lambda f, p: p.z > belt + 0.05 and f.normal.x > 0.3 and f.normal.z > 0.2 and 0.5 < p.x < 1.0, 0.045, -0.012)
    c.inset_glass(lambda f, p: p.z > belt + 0.05 and f.normal.x < -0.3 and f.normal.z > 0.2 and -1.2 < p.x < -0.85, 0.045, -0.012)
    c.inset_glass(lambda f, p: p.z > belt + 0.05 and abs(f.normal.y) > 0.5 and (-1.00 < p.x < -0.30 or -0.16 < p.x < 0.52), 0.035, -0.012)
    c.inset_glass(lambda f, p: p.z < belt - 0.08 and p.z > 0.42 and abs(f.normal.y) > 0.6 and -1.06 < p.x < -0.26, 0.014, -0.010, 'Paint')
    c.inset_glass(lambda f, p: p.z < belt - 0.08 and p.z > 0.42 and abs(f.normal.y) > 0.6 and -0.20 < p.x < 0.66, 0.014, -0.010, 'Paint')
    # bumpers, grille, lamps, plates
    c.box(1.98, 2.17, -0.84, 0.84, 0.36, 0.52, 'Chrome', bevel=0.03, seg=1)
    c.box(-2.17, -1.98, -0.84, 0.84, 0.36, 0.52, 'Chrome', bevel=0.03, seg=1)
    for s in (-1, 1):
        c.box(1.80, 2.16, s * 0.80 - 0.04, s * 0.80 + 0.04, 0.36, 0.52, 'Chrome', bevel=0.02)       # wrap-around ends
        c.box(-2.16, -1.80, s * 0.80 - 0.04, s * 0.80 + 0.04, 0.36, 0.52, 'Chrome', bevel=0.02)
        c.box(2.02, 2.10, s * 0.50 - 0.15, s * 0.50 + 0.15, 0.62, 0.78, 'Chrome', bevel=0.012)      # headlamp surrounds
        c.box(2.06, 2.12, s * 0.50 - 0.12, s * 0.50 + 0.12, 0.645, 0.755, 'Light')
        c.box(2.04, 2.10, s * 0.74 - 0.04, s * 0.74 + 0.04, 0.64, 0.76, 'Amber')                   # indicators
        c.box(-2.12, -2.04, s * 0.58 - 0.16, s * 0.58 + 0.16, 0.66, 0.80, 'Chrome', bevel=0.01)     # tail lamp frames
        c.box(-2.15, -2.09, s * 0.58 - 0.14, s * 0.58 + 0.14, 0.68, 0.78, 'TailRed')
        c.box(-2.15, -2.09, s * 0.78 - 0.03, s * 0.78 + 0.03, 0.68, 0.78, 'Amber')
    c.box(2.10, 2.14, -0.34, 0.34, 0.58, 0.76, 'Interior')                                          # grille
    for k in range(4):
        c.box(2.12, 2.155, -0.33, 0.33, 0.605 + k * 0.04, 0.62 + k * 0.04, 'Chrome')
    c.box(2.09, 2.13, -0.2, 0.2, 0.36, 0.48, 'Interior')                                            # air intake under the bumper
    c.box(2.14, 2.18, -0.26, 0.26, 0.40, 0.48, 'Light')                                             # plate
    c.box(-2.18, -2.14, -0.26, 0.26, 0.60, 0.68, 'Light')
    # door handles, mirrors, wipers, trim strip, fuel cap, exhaust
    for s in (-1, 1):
        for x in (-0.36, 0.5):
            c.box(x - 0.07, x + 0.07, s * 0.835, s * 0.855, 0.84 - 0.06, 0.84 - 0.035, 'Chrome', bevel=0.004)
        c.box(0.56, 0.70, s * 0.88, s * 0.94, 0.95, 1.07, 'Paint', bevel=0.02)                    # mirror head
        c.box(0.60, 0.64, s * 0.80, s * 0.88, 0.97, 0.99, 'Metal')
    for s in (-0.18, 0.2):
        c.box(0.78, 0.98, s - 0.005, s + 0.005, 0.99, 1.005, 'Interior')
    c.box(-1.55, -1.45, 0.60, 0.70, 0.80, 0.84, 'Metal')
    c.cyl('x', (-2.18, -0.52, 0.30), 0.032, 0.18, 'Metal', seg=8)
    if open_trunk:
        # boot floor carpet, a spare wheel lying in it, and the lid hinged at the rear window base, stood up at 68 degrees
        c.box(-2.0, -1.22, -0.68, 0.68, 0.48, 0.5, 'Interior')
        c.cyl('z', (-1.62, 0.18, 0.60), 0.29, 0.17, 'Rubber', seg=18)
        c.cyl('z', (-1.62, 0.18, 0.68), 0.16, 0.02, 'Metal', seg=14)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = Vector((-0.45 + v.co.x * 0.9, v.co.y * 1.5, 0.02 + v.co.z * 0.05))
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.012, segments=1, profile=0.5, affect='EDGES', clamp_overlap=True)
        c.part(bm, 'Paint', xf((-1.19, 0.0, 0.99), (0, 68, 0)))
        bm2 = bmesh.new()
        bmesh.ops.create_cube(bm2, size=1.0)
        for v in bm2.verts:
            v.co = Vector((-0.45 + v.co.x * 0.84, v.co.y * 1.4, -0.012 + v.co.z * 0.01))
        c.part(bm2, 'Interior', xf((-1.19, 0.0, 0.99), (0, 68, 0)))          # the lid's lining
        for s_ in (-1, 1):
            c.box(-1.24, -1.16, s_ * 0.62 - 0.03, s_ * 0.62 + 0.03, 0.97, 1.0, 'Metal')    # hinges
    # interior: floor, seats, dashboard, steering wheel, headliner, rear shelf (the shell is solid, so this is what shows through the glass)
    c.box(-1.0, 1.0, -0.72, 0.72, 0.36, 0.40, 'Interior')
    c.box(-0.15, 0.55, -0.58, 0.58, 0.60, 0.62, 'Interior')
    c.box(0.58, 0.82, -0.66, 0.66, 0.88, 1.0, 'Interior', bevel=0.03, seg=1)
    c.box(-0.50, 0.34, -0.60, 0.60, 1.32, 1.355, 'Interior')
    c.box(-1.16, -0.86, -0.66, 0.66, 0.92, 0.96, 'Interior')
    for y in (-0.33, 0.33):
        c.box(0.05, 0.50, y - 0.24, y + 0.24, 0.42, 0.56, 'Interior', bevel=0.04, seg=1)
        c.box(-0.02, 0.12, y - 0.24, y + 0.24, 0.52, 1.02, 'Interior', bevel=0.04, seg=1)
    c.box(-0.78, -0.30, -0.66, 0.66, 0.42, 0.56, 'Interior', bevel=0.04, seg=1)
    c.box(-0.84, -0.70, -0.66, 0.66, 0.52, 1.02, 'Interior', bevel=0.04, seg=1)
    c.cyl('x', (0.50, -0.33, 0.98), 0.17, 0.02, 'Interior', seg=14, bevel=0.0)
    for x in WX:
        for s in (-1, 1):
            wheel(c, x, s * 0.725, R, 0.20, s)
    if open_trunk:
        # the boot is open: only its floor, side walls and tail panel collide, so the crowbar and jack inside can be seen and reached
        body = [(-1.2, 2.15, -0.84, 0.84, 0.26, 0.96), (-2.15, -2.0, -0.84, 0.84, 0.26, 0.96), (-2.0, -1.2, -0.84, -0.70, 0.26, 0.96),
                (-2.0, -1.2, 0.70, 0.84, 0.26, 0.96), (-2.0, -1.2, -0.70, 0.70, 0.26, 0.48)]
    else:
        body = [(-2.15, 2.15, -0.84, 0.84, 0.26, 0.96)]
    c.finish(body + [(-1.05, 0.68, -0.72, 0.72, 0.96, 1.42)])



# ================================================================================================= pickup
def pickup(name='SM_P_Pickup'):
    c = Car(name)
    keys = [(-2.45, 0.42, 0.86, 0.94, 0.78, 0.78, 0.0), (-2.42, 0.38, 0.88, 0.97, 0.86, 0.86, 0.0), (-2.30, 0.36, 0.90, 0.99, 0.87, 0.87, 0.0),
            (-0.50, 0.36, 0.90, 0.99, 0.87, 0.87, 0.0), (-0.44, 0.36, 0.92, 1.30, 0.87, 0.80, 0.0), (-0.40, 0.36, 0.92, 1.50, 0.87, 0.77, 0.02),
            (0.58, 0.36, 0.92, 1.56, 0.87, 0.76, 0.04), (0.94, 0.36, 0.92, 1.18, 0.87, 0.79, 0.03), (1.20, 0.36, 0.92, 1.07, 0.87, 0.80, 0.02),
            (2.05, 0.34, 0.92, 1.01, 0.87, 0.80, 0.02), (2.35, 0.34, 0.88, 0.95, 0.83, 0.76, 0.0), (2.43, 0.38, 0.76, 0.82, 0.70, 0.64, 0.0),
            (2.46, 0.42, 0.70, 0.76, 0.58, 0.54, 0.0)]
    xs = sorted(set([k[0] for k in keys] + [round(-0.4 + 0.12 * i, 3) for i in range(14)] + [-2.0, -1.6, -1.2, -0.85, 1.5, 1.8]))
    c.adopt(c.loft(xs, lambda x: section(*interp(keys, x), rl=0.08, rt=0.08)))
    WX, R = (1.55, -1.45), 0.34
    cut = arch_cutters(WX, (0.77, -0.77), R, 0.5)
    box_cutter(-2.30, -0.56, -0.76, 0.76, 0.70, 1.3, 'Rubber', cut)                                    # the bed
    c.cut(cut)
    belt = 0.92
    c.inset_glass(lambda f, p: p.z > belt + 0.06 and f.normal.x > 0.3 and f.normal.z > 0.15 and 0.62 < p.x < 0.95, 0.045, -0.012)
    c.inset_glass(lambda f, p: p.z > 1.06 and f.normal.x < -0.6 and -0.5 < p.x < -0.36, 0.05, -0.012)
    c.inset_glass(lambda f, p: p.z > belt + 0.06 and abs(f.normal.y) > 0.5 and -0.26 < p.x < 0.76, 0.04, -0.012)
    c.inset_glass(lambda f, p: p.z < belt - 0.08 and p.z > 0.46 and abs(f.normal.y) > 0.6 and -0.34 < p.x < 0.80, 0.014, -0.010, 'Paint')
    c.inset_glass(lambda f, p: p.z > 0.62 and f.normal.x < -0.8 and p.x < -2.35, 0.03, -0.012, 'Paint')       # tailgate panel
    # bumpers (the rear one is a step), grille, lamps, plates
    c.box(2.36, 2.58, -0.86, 0.86, 0.38, 0.56, 'Metal', bevel=0.03)
    c.box(-2.54, -2.36, -0.88, 0.88, 0.40, 0.56, 'Metal', bevel=0.03)
    for s in (-1, 1):
        c.box(2.34, 2.52, s * 0.58 - 0.14, s * 0.58 + 0.14, 0.68, 0.84, 'Chrome', bevel=0.012)
        c.box(2.40, 2.55, s * 0.58 - 0.115, s * 0.58 + 0.115, 0.70, 0.82, 'Light')
        c.box(2.37, 2.52, s * 0.80 - 0.04, s * 0.80 + 0.04, 0.70, 0.80, 'Amber')
        c.box(-2.50, -2.43, s * 0.74 - 0.05, s * 0.74 + 0.05, 0.70, 0.90, 'TailRed')
        c.box(-2.49, -2.42, s * 0.65 - 0.035, s * 0.65 + 0.035, 0.88, 0.92, 'Amber')
    c.box(2.44, 2.50, -0.30, 0.30, 0.64, 0.80, 'Interior')
    for k in range(3):
        c.box(2.47, 2.52, -0.29, 0.29, 0.66 + k * 0.045, 0.68 + k * 0.045, 'Chrome')
    c.box(2.52, 2.58, -0.26, 0.26, 0.42, 0.50, 'Light')
    c.box(-2.58, -2.52, -0.26, 0.26, 0.44, 0.52, 'Light')
    # bed: rails, wheel humps, tailgate hinge line, tie-downs
    for s in (-1, 1):
        c.box(-2.43, -0.52, s * 0.795, s * 0.885, 0.985, 1.0, 'Metal')
        c.box(-1.45 - 0.45, -1.45 + 0.45, s * 0.76 - 0.24 * s, s * 0.76, 0.68, 0.94, 'Paint', bevel=0.03, seg=1)
        c.box(-0.52, -0.50, s * 0.2 - 0.001, s * 0.2 + 0.001, 0.0, 0.0, 'Metal') if False else None
        for x in (-2.0, -0.9):
            c.box(x - 0.025, x + 0.025, s * 0.755 - 0.01, s * 0.755 + 0.01, 0.9, 0.95, 'Metal')
    c.box(-2.43, -2.38, -0.8, 0.8, 0.98, 1.0, 'Metal')
    # doors, mirrors, wipers, fuel cap, exhaust
    for s in (-1, 1):
        for x in (0.60,):
            c.box(x - 0.07, x + 0.07, s * 0.875, s * 0.895, 0.88, 0.905, 'Chrome', bevel=0.004)
        c.box(0.78, 0.84, s * 0.89, s * 0.97, 1.02, 1.06, 'Metal')                                     # truck-style mirror arm + frame
        c.box(0.76, 0.86, s * 0.95, s * 0.99, 1.00, 1.24, 'Interior', bevel=0.015, seg=1)
    c.cyl('x', (-2.56, 0.58, 0.32), 0.035, 0.22, 'Metal', seg=8)
    # interior: bench seat, dashboard, wheel, headliner, bed liner floor
    c.box(-0.30, 0.55, -0.74, 0.74, 0.38, 0.42, 'Interior')
    c.box(0.60, 0.88, -0.70, 0.70, 0.90, 1.04, 'Interior', bevel=0.03, seg=1)
    c.box(-0.28, 0.18, -0.70, 0.70, 0.40, 0.58, 'Interior', bevel=0.04, seg=1)
    c.box(-0.30, -0.12, -0.70, 0.70, 0.55, 1.10, 'Interior', bevel=0.04, seg=1)
    c.box(-0.30, 0.52, -0.66, 0.66, 1.48, 1.52, 'Interior')
    c.cyl('x', (0.48, -0.36, 1.00), 0.19, 0.02, 'Interior', seg=14)
    for x in WX:
        for s in (-1, 1):
            wheel(c, x, s * 0.76, R, 0.23, s)
    c.finish([(-2.46, 2.58, -0.88, 0.88, 0.30, 1.0), (-0.46, 1.0, -0.76, 0.76, 1.0, 1.55)])


# ================================================================================================= minibus (dolmus)
def minibus(name='SM_P_Minibus', ambulance=False):
    """ambulance: the hospital's ambulance: white with a red stripe and cross, roof beacon bar, the rear doors swung open on a bare cargo bay (the spare fuse lies in it)."""
    c = Car(name)
    keys = [(-2.70, 0.40, 1.05, 2.15, 0.90, 0.80, 0.0), (-2.66, 0.32, 1.10, 2.30, 0.94, 0.86, 0.02), (-2.55, 0.30, 1.10, 2.34, 0.95, 0.88, 0.03),
            (1.30, 0.30, 1.10, 2.34, 0.95, 0.88, 0.03), (1.62, 0.30, 1.10, 2.16, 0.95, 0.90, 0.02), (1.92, 0.30, 1.10, 1.52, 0.95, 0.92, 0.01),
            (2.45, 0.30, 1.04, 1.34, 0.94, 0.90, 0.0), (2.62, 0.32, 0.96, 1.22, 0.90, 0.86, 0.0), (2.70, 0.38, 0.86, 1.02, 0.70, 0.66, 0.0)]
    xs = sorted(set([k[0] for k in keys] + [round(-2.4 + 0.3 * i, 3) for i in range(14)] + [-2.45, -2.1, 1.1, 1.5, 1.75, 2.15, 2.3]))
    c.adopt(c.loft(xs, lambda x: section(*interp(keys, x), rl=0.1, rt=0.14)))
    WX, R = (1.70, -1.55), 0.36
    cut = arch_cutters(WX, (0.82, -0.82), R, 0.5)
    if ambulance:
        box_cutter(-2.95, -1.95, -0.72, 0.72, 0.50, 2.05, 'Interior', cut)       # the cargo bay, dark inside
    c.cut(cut)
    # glass: windscreen (big), passenger band, cab door windows, rear door windows
    c.inset_glass(lambda f, p: p.z > 1.3 and f.normal.x > 0.3 and f.normal.z > 0.2 and 1.62 < p.x < 2.0, 0.05, -0.012)
    c.inset_glass(lambda f, p: 1.18 < p.z < 1.55 and abs(f.normal.y) > 0.6 and (-2.30 < p.x < -1.12 or -0.98 < p.x < -0.18 or 0.0 < p.x < 0.9), 0.04, -0.012)
    c.inset_glass(lambda f, p: 1.18 < p.z < 1.55 and abs(f.normal.y) > 0.6 and 1.12 < p.x < 1.72, 0.04, -0.012)
    c.inset_glass(lambda f, p: p.z > 1.3 and f.normal.x < -0.8 and p.x < -2.5 and abs(p.y) < 0.85, 0.07, -0.012)
    # door panels: sliding door, cab door, rear doors
    c.inset_glass(lambda f, p: 0.45 < p.z < 1.02 and abs(f.normal.y) > 0.6 and -0.06 < p.x < 1.0, 0.016, -0.012, 'Paint')
    c.inset_glass(lambda f, p: 0.45 < p.z < 1.02 and abs(f.normal.y) > 0.6 and 1.12 < p.x < 1.78, 0.016, -0.012, 'Paint')
    if not ambulance:
        c.inset_glass(lambda f, p: 0.5 < p.z < 2.0 and f.normal.x < -0.8 and p.x < -2.5 and abs(p.y) < 0.86, 0.02, -0.012, 'Paint')
        # rear doors: centre seam, two windows, handle
        c.box(-2.725, -2.69, -0.006, 0.006, 0.46, 2.14, 'Interior')
        for s in (-1, 1):
            c.box(-2.735, -2.69, s * 0.12 if s > 0 else s * 0.70, s * 0.70 if s > 0 else s * 0.12, 1.30, 1.95, 'Glass')
            c.box(-2.74, -2.70, s * 0.05 - 0.015, s * 0.05 + 0.015, 1.0, 1.2, 'Chrome', bevel=0.004)
    else:
        # the rear doors stand open: two leaves hinged at the outer rear corners, swung out about 100 degrees
        for s in (-1, 1):
            M_leaf = xf((-2.78, s * 0.87, 0.0), (0, 0, -s * 100))
            bmx = bmesh.new()
            bmesh.ops.create_cube(bmx, size=1.0)
            for v in bmx.verts:
                v.co = Vector((v.co.x * 0.05, -s * (v.co.y + 0.5) * 0.74, 0.5 + (v.co.z + 0.5) * 1.55))
            c.part(bmx, 'Paint', M_leaf)
            bmw = bmesh.new()
            bmesh.ops.create_cube(bmw, size=1.0)
            for v in bmw.verts:
                v.co = Vector((v.co.x * 0.07, -s * (0.12 + (v.co.y + 0.5) * 0.5), 1.35 + (v.co.z + 0.5) * 0.6))
            c.part(bmw, 'Glass', M_leaf)
        # stripe along the flanks, red cross on both sides, roof beacon bar, white-on-red lettering block
        for s in (-1, 1):
            c.box(-2.60, 2.50, s * 0.955, s * 0.975, 0.56, 0.64, 'TailRed')
            c.box(-1.60, -1.20, s * 0.955, s * 0.975, 0.80, 0.90, 'TailRed')        # the cross sits on the door panel below the windows
            c.box(-1.45, -1.35, s * 0.955, s * 0.975, 0.68, 1.02, 'TailRed')
        c.box(1.55, 1.85, -0.55, 0.55, 2.36, 2.46, 'Interior')
        for s in (-1, 1):
            c.box(1.58, 1.82, s * 0.30 - 0.12, s * 0.30 + 0.12, 2.46, 2.54, 'TailRed' if s > 0 else 'Amber')
        # the cargo bay inside: floor, a stretcher on its rails, a medical cabinet, the shelf the fuse sits on
        c.box(-2.9, -1.95, -0.70, 0.70, 0.50, 0.53, 'Interior')
        c.box(-2.75, -2.05, -0.30, 0.30, 0.66, 0.72, 'Metal')
        c.box(-2.75, -2.05, -0.28, 0.28, 0.72, 0.80, 'Interior', bevel=0.02, seg=1)
        for y in (-0.26, 0.26):
            c.box(-2.75, -2.05, y - 0.02, y + 0.02, 0.5, 0.66, 'Metal')
        c.box(-2.25, -2.0, 0.40, 0.70, 0.53, 1.05, 'Metal')
        c.box(-2.25, -2.0, 0.40, 0.70, 1.05, 1.07, 'Interior')
        c.box(-2.25, -2.0, -0.70, -0.40, 0.53, 0.60, 'TailRed')
    # bumpers, grille, lamps, plates
    c.box(2.58, 2.82, -0.98, 0.98, 0.34, 0.58, 'Rubber', bevel=0.04)
    c.box(-2.82, -2.58, -0.98, 0.98, 0.34, 0.56, 'Rubber', bevel=0.04)
    c.box(2.62, 2.74, -0.44, 0.44, 0.60, 0.88, 'Interior')
    for k in range(5):
        c.box(2.68, 2.75, -0.43, 0.43, 0.62 + k * 0.05, 0.645 + k * 0.05, 'Chrome')
    for s in (-1, 1):
        c.box(2.58, 2.72, s * 0.70 - 0.16, s * 0.70 + 0.16, 0.74, 0.96, 'Chrome', bevel=0.012)
        c.box(2.64, 2.75, s * 0.70 - 0.135, s * 0.70 + 0.135, 0.76, 0.94, 'Light')
        c.box(2.58, 2.72, s * 0.88 - 0.04, s * 0.88 + 0.04, 0.76, 0.92, 'Amber')
        c.box(-2.76, -2.69, s * 0.86 - 0.05, s * 0.86 + 0.05, 0.62, 1.18, 'TailRed')
        c.box(-2.76, -2.69, s * 0.86 - 0.05, s * 0.86 + 0.05, 1.18, 1.26, 'Amber')
    c.box(2.74, 2.82, -0.27, 0.27, 0.40, 0.50, 'Light')
    c.box(-2.84, -2.78, -0.27, 0.27, 0.40, 0.50, 'Light')
    # handles, big mirrors, side step, roof rack and vents, wipers
    for s in (-1, 1):
        c.box(0.80, 0.92, s * 0.955, s * 0.975, 0.88, 0.93, 'Chrome', bevel=0.004)
        c.box(1.70, 1.80, s * 0.955, s * 0.975, 0.88, 0.93, 'Chrome', bevel=0.004)
        c.box(2.04, 2.10, s * 0.96, s * 1.10, 1.34, 1.38, 'Metal')
        c.box(2.02, 2.12, s * 1.08, s * 1.13, 1.20, 1.52, 'Interior', bevel=0.02, seg=1)
        c.box(0.1, 0.9, s * 0.98, s * 1.04, 0.34, 0.38, 'Metal')                                        # sill step
        c.box(-2.4, 1.0, s * 0.78 - 0.015, s * 0.78 + 0.015, 2.36, 2.42, 'Metal')                     # roof rack rails
    for x in (-2.2, -1.5, -0.8, -0.1, 0.6):
        c.box(x - 0.02, x + 0.02, -0.80, 0.80, 2.36, 2.41, 'Metal')
    c.box(-0.5, 0.1, -0.25, 0.25, 2.36, 2.46, 'Paint', bevel=0.03, seg=1)                             # roof vent
    for s in (-0.35, 0.3):
        c.box(1.82, 2.12, s - 0.004, s + 0.004, 1.56, 1.575, 'Interior')
    c.cyl('x', (-2.86, 0.7, 0.30), 0.04, 0.2, 'Metal', seg=8)
    # interior: floor, three seat rows, cab seats, dashboard, wheel, headliner
    c.box(-2.4, 2.0, -0.85, 0.85, 0.40, 0.44, 'Interior')
    for x in (1.1, 0.0, -1.0, -2.0):
        c.box(x - 0.25, x + 0.25, -0.85, 0.85, 0.44, 0.62, 'Interior', bevel=0.03, seg=1) if x < 1 else None
        c.box(x - 0.30, x - 0.12, -0.85, 0.85, 0.6, 1.3, 'Interior', bevel=0.03, seg=1) if x < 1 else None
    for y in (-0.4, 0.4):
        c.box(0.95, 1.40, y - 0.25, y + 0.25, 0.45, 0.62, 'Interior', bevel=0.04, seg=1)
        c.box(0.88, 1.02, y - 0.25, y + 0.25, 0.60, 1.30, 'Interior', bevel=0.04, seg=1)
    c.box(1.82, 2.34, -0.86, 0.86, 1.0, 1.15, 'Interior', bevel=0.03, seg=1)
    c.cyl('x', (1.78, -0.4, 1.20), 0.2, 0.02, 'Interior', seg=14)
    c.box(-2.5, 1.2, -0.80, 0.80, 2.22, 2.26, 'Interior')
    for x in WX:
        for s in (-1, 1):
            wheel(c, x, s * 0.83, R, 0.22, s)
    if ambulance:
        # the cargo bay stays open and reachable: floor, flank walls, roof and the bulkhead behind the cab
        c.finish([(-2.84, 2.84, -0.98, 0.98, 0.32, 0.5), (-2.84, -1.9, 0.72, 0.98, 0.5, 2.34), (-2.84, -1.9, -0.98, -0.72, 0.5, 2.34),
                  (-2.84, -1.9, -0.98, 0.98, 2.05, 2.34), (-1.95, -1.8, -0.98, 0.98, 0.5, 2.34), (-1.8, 2.84, -0.98, 0.98, 0.5, 1.1),
                  (-1.8, 1.9, -0.94, 0.94, 1.1, 2.34), (1.9, 2.7, -0.9, 0.9, 1.1, 1.5)])
    else:
        c.finish([(-2.84, 2.84, -0.98, 0.98, 0.32, 1.1), (-2.7, 1.9, -0.94, 0.94, 1.1, 2.34), (1.9, 2.7, -0.9, 0.9, 1.1, 1.5)])


# ================================================================================================= tractor
def tractor(name='SM_P_Tractor', wheels=True):
    c = Car(name)
    # engine hood: a loft along X, narrow, tapering at the nose
    keys = [(0.05, 0.66, 0.90, 1.22, 0.34, 0.30, 0.03), (0.60, 0.66, 0.92, 1.20, 0.33, 0.29, 0.03), (1.35, 0.64, 0.90, 1.12, 0.31, 0.27, 0.02),
            (1.62, 0.62, 0.86, 1.04, 0.28, 0.24, 0.0), (1.70, 0.62, 0.80, 0.96, 0.24, 0.20, 0.0)]
    xs = sorted(set([k[0] for k in keys] + [0.3, 0.9, 1.15, 1.5]))
    hood = c.loft(xs, lambda x: section(*interp(keys, x), rl=0.04, rt=0.06))
    c.adopt(hood)
    c.box(1.62, 1.74, -0.22, 0.22, 0.60, 1.02, 'Metal', bevel=0.012)                                  # radiator grille frame
    for k in range(6):
        c.box(1.72, 1.77, -0.2 + k * 0.08, -0.17 + k * 0.08, 0.64, 1.0, 'Interior')
    c.box(1.55, 1.68, -0.36, 0.36, 0.40, 0.58, 'Metal', bevel=0.02)                                    # front weight carrier
    c.box(1.62, 1.84, -0.30, 0.30, 0.30, 0.50, 'Metal', bevel=0.02)                                    # front bumper bar
    c.box(0.0, 1.5, -0.24, 0.24, 0.34, 0.66, 'Metal', bevel=0.02)                                      # engine block / sump under the hood
    # gearbox and rear housing
    c.box(-1.55, 0.05, -0.50, 0.50, 0.50, 1.18, 'Paint', bevel=0.05, seg=2)
    c.box(-1.75, -1.5, -0.38, 0.38, 0.55, 0.9, 'Metal', bevel=0.02)                                    # rear PTO housing
    c.cyl('x', (-1.88, 0.0, 0.72), 0.045, 0.2, 'Metal', seg=8)
    # fenders over the rear wheels: half shells with a little thickness, open at both ends
    for sd in (-1, 1):
        c.lathe([(0.86, -0.27), (0.86, 0.27), (0.91, 0.27), (0.91, -0.27)], (-1.15, sd * 0.76, 0.80), 'y', 'Paint', seg=14, closed=True, arc=(-172, -8))
    # cab: glass box with pillars (insets), roof slab, door handles
    c.box(-1.45, -0.28, -0.56, 0.56, 1.18, 2.36, 'Paint', bevel=0.03, seg=1)
    c.inset_glass(lambda f, p: p.z > 1.3 and p.z < 2.3 and p.x > -1.5 and (abs(f.normal.y) > 0.8 or abs(f.normal.x) > 0.8), 0.07, -0.015)
    c.box(-1.62, -0.12, -0.68, 0.68, 2.36, 2.44, 'Paint', bevel=0.03, seg=1)
    for s in (-1, 1):
        c.box(-0.98, -0.80, s * 0.565, s * 0.585, 1.62, 1.68, 'Chrome', bevel=0.004)
        c.box(-0.36, -0.22, s * 0.58, s * 0.72, 1.95, 2.03, 'Metal')
        c.box(-0.40, -0.18, s * 0.70, s * 0.74, 1.75, 2.15, 'Interior', bevel=0.02, seg=1)
        for k in range(3):                                                                               # cab steps
            c.box(-0.82, -0.52, s * 0.58, s * 0.72, 0.66 + k * 0.17, 0.70 + k * 0.17, 'Metal')
    # seat, wheel and levers inside, exhaust stack, headlights, tank, hitch
    c.box(-1.15, -0.78, -0.18, 0.18, 1.22, 1.30, 'Interior', bevel=0.03, seg=1)
    c.box(-1.18, -1.1, -0.18, 0.18, 1.28, 1.7, 'Interior', bevel=0.03, seg=1)
    c.cyl('x', (-0.62, 0.0, 1.62), 0.17, 0.02, 'Interior', seg=14)
    c.cyl('z', (-0.62, 0.0, 1.44), 0.025, 0.4, 'Interior', seg=6)
    c.cyl('z', (1.15, 0.2, 1.52), 0.04, 0.62, 'Metal', seg=8)
    c.cyl('z', (1.15, 0.2, 1.84), 0.06, 0.02, 'Metal', seg=8, r2=0.05)
    for s in (-1, 1):
        c.cyl('x', (1.60, s * 0.24, 0.93), 0.07, 0.12, 'Chrome', seg=12, r2=0.075)
        c.cyl('x', (1.68, s * 0.24, 0.93), 0.055, 0.03, 'Light', seg=12)
    c.cyl('y', (0.8, 0.0, 1.30), 0.14, 0.5, 'Paint', seg=14, bevel=0.0)                              # fuel tank across the dash
    c.box(-2.05, -1.72, -0.36, 0.36, 0.42, 0.50, 'Metal', bevel=0.012)                                  # drawbar
    c.cyl('z', (-2.0, 0.0, 0.58), 0.025, 0.2, 'Metal', seg=8)
    # front axle with steering arm; wheels (small at the front, big lugged ones at the back)
    c.box(1.08, 1.22, -0.64, 0.64, 0.38, 0.52, 'Metal', bevel=0.02)
    for s in (-1, 1):
        c.box(1.0, 1.3, s * 0.52 - 0.05, s * 0.52 + 0.05, 0.4, 0.58, 'Metal', bevel=0.02)
        if wheels:
            wheel(c, TRACTOR_FRONT[0], s * TRACTOR_FRONT[1], *TRACTOR_FRONT[2:4], s, **TRACTOR_FRONT[4])
            wheel(c, TRACTOR_REAR[0], s * TRACTOR_REAR[1], *TRACTOR_REAR[2:4], s, **TRACTOR_REAR[4])
    c.finish([(-1.9, 1.8, -0.5, 0.5, 0.4, 1.2), (-1.5, -0.3, -0.56, 0.56, 1.2, 2.44)])


# (x, |y|, radius, width, options): shared by the tractor and its separate wheels
TRACTOR_FRONT = (1.15, 0.72, 0.45, 0.22, dict(tread=False, lugs=4, rim_r=0.26))
TRACTOR_REAR = (-1.15, 0.76, 0.80, 0.42, dict(tread=True, lugs=6, rim_r=0.48, seg=20))


def tractor_film():
    """The finale's tractor in parts (its wheels turn): SM_P_Tractor_Body without wheels, and one front and one rear wheel with the origin
    on the axle, outer face towards +Y here (-Y in Unreal; the wheels of the other side are turned 180 degrees)."""
    tractor('SM_P_Tractor_Body', wheels=False)
    for name, w in (('SM_P_Tractor_WheelFront', TRACTOR_FRONT), ('SM_P_Tractor_WheelRear', TRACTOR_REAR)):
        clear()
        c = Car(name)
        wheel(c, 0.0, 0.0, w[2], w[3], 1, **w[4])
        bmesh.ops.translate(c.bm, vec=Vector((0.0, 0.0, -w[2])), verts=c.bm.verts)
        c.finish([])


def sedan_open_trunk():
    sedan('SM_P_Car_Sedan_OpenTrunk', open_trunk=True)


def ambulance():
    minibus('SM_P_Ambulance', ambulance=True)


for fn_name in ('sedan', 'sedan_open_trunk', 'pickup', 'minibus', 'ambulance', 'tractor', 'tractor_film'):
    if (not WANT and fn_name != 'tractor_film') or fn_name.capitalize() in WANT or fn_name in WANT:
        clear()
        globals()[fn_name]()
