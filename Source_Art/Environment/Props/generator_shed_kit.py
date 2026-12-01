"""The hospital's generator shed (Phase 6.B): SM_P_GeneratorShed (runs in Blender; reuses the P helper of props_kit.py without rebuilding the other props).
Run: blender.exe -b --factory-startup --python generator_shed_kit.py
Footprint 3.4 x 3.0 m, open front along +X, origin at the base centre. Concrete-block walls, a mono-pitch corrugated roof, a generator set against the
back wall (the actor ABuzGenerator stands in front of it), an electrical panel with a fuse box on the left wall, a shelf with tins on the right wall.
Slots (props_kit): Paint, Glass, Metal, Rubber, Wood, Stone, Concrete, Light, Plaster."""
import os
HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Props"
src = open(os.path.join(HERE, 'props_kit.py'), encoding='utf-8').read()
exec(src.split('\nclear()\nfence(')[0])          # the P class, mat(), clear(); not the prop calls


def generator_shed(name):
    p = P(name)
    W, D, H = 3.4, 3.0, 2.4
    x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2
    t = 0.2
    p.box(x0 - 0.1, x1 + 0.1, y0 - 0.1, y1 + 0.1, 0.0, 0.12, 'Concrete')                         # slab
    p.box(x0, x0 + t, y0, y1, 0.12, H, 'Concrete', True)                                         # back wall
    p.box(x0 + t, x1, y0, y0 + t, 0.12, H, 'Concrete', True)                                     # side walls
    p.box(x0 + t, x1, y1 - t, y1, 0.12, H, 'Concrete', True)
    # mono-pitch roof, high at the back, overhanging the open front
    p.prism_y(y0 - 0.25, y1 + 0.25, [(x0 - 0.2, H), (x1 + 0.55, H - 0.3), (x1 + 0.55, H - 0.2), (x0 - 0.2, H + 0.1)], 'Metal', True)
    # the generator set: engine block, alternator drum, base frame, tank on top, exhaust pipe through the roof
    p.box(x0 + 0.35, x0 + 1.55, -0.55, 0.45, 0.12, 0.2, 'Metal', True)
    p.box(x0 + 0.45, x0 + 1.35, -0.45, 0.35, 0.2, 0.95, 'Paint', True)
    p.cyl_y(x0 + 1.0, 0.55, -0.1, 0.5, 0.26, 'Metal', 16)
    p.box(x0 + 0.5, x0 + 1.3, -0.4, 0.3, 0.95, 1.12, 'Metal')
    p.cyl_z(x0 + 0.65, 0.25, 0.95, H + 0.4, 0.045, 'Metal', 10)
    p.cyl_z(x0 + 1.05, -0.25, 0.95, 1.15, 0.06, 'Rubber', 8)                                   # fuel cap
    # electrical panel with fuse box on the back wall (right of the generator when facing it), seen from the open front
    p.box(x0 + t, x0 + t + 0.1, y0 + t + 0.15, y0 + t + 1.05, 1.0, 1.95, 'Metal')              # panel board
    p.box(x0 + t + 0.1, x0 + t + 0.16, y0 + t + 0.25, y0 + t + 0.65, 1.55, 1.85, 'Plaster')      # meter face
    p.box(x0 + t + 0.1, x0 + t + 0.18, y0 + t + 0.72, y0 + t + 0.92, 1.1, 1.5, 'Metal')         # fuse box housing (the actor shows the fuse)
    p.box(x0 + t + 0.1, x0 + t + 0.16, y0 + t + 0.25, y0 + t + 0.35, 1.1, 1.4, 'Light')         # indicator
    p.box(x0 + t + 0.1, x0 + t + 0.2, y0 + t + 0.4, y0 + t + 0.6, 1.1, 1.3, 'Paint')            # the main switch plate
    for k in range(3):                                                                           # conduit runs
        p.cyl_z(x0 + t + 0.05, y0 + t + 0.3 + k * 0.28, 1.95, H, 0.018, 'Metal', 6)
    # shelf on the right wall (y +D/2 side) with a few tins and a coil of cable
    for z in (0.75, 1.35):
        p.box(x0 + 0.4, x0 + 2.0, y1 - t - 0.4, y1 - t, z, z + 0.04, 'Wood')
    for x in (x0 + 0.45, x0 + 2.0 - 0.05):
        p.box(x - 0.025, x + 0.025, y1 - t - 0.4, y1 - t, 0.12, 1.4, 'Wood')
    for k in range(4):
        p.cyl_z(x0 + 0.65 + k * 0.28, y1 - t - 0.2, 1.39, 1.57, 0.06, 'Paint', 8)
    p.cyl_z(x0 + 1.2, y1 - t - 0.2, 0.79, 0.95, 0.13, 'Rubber', 10)
    # a work stool by the entrance for the maintenance man
    p.cyl_z(x1 - 0.7, y1 - 0.75, 0.0, 0.45, 0.17, 'Wood', 8, True)
    p.finish()


clear()
generator_shed('SM_P_GeneratorShed')
print('generator shed done')
