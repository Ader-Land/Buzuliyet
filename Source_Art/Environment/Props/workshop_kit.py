"""The workshop's props for the climbing problem (Phase 6.D; runs in Blender, reuses the P helper of props_kit.py).
Run: blender.exe -b --factory-startup --python workshop_kit.py
SM_P_GarageDoor  sectional garage door 3.76 x 3.18 m, panels with a row of small windows; origin at the bottom centre, outside face towards +X
SM_P_GarageIce   the frozen crust that welds the door to the ground and along its seams (same frame; every slot becomes the door ice material)
SM_P_Ladder      5.6 m wooden ladder, standing upright (the actor leans it); rungs every 30 cm; the +X side is the climbing side
SM_P_RoofHatch   roof window: 1.1 x 1.1 m frame with a glass pane, to be tilted to the roof pitch; origin at the frame's centre
SM_P_Chain       the hand chain of the garage door: 2.5 m of links hanging down from the origin with a T handle at the bottom (collision around the handle)"""
import os, math
HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Props"
src = open(os.path.join(HERE, 'props_kit.py'), encoding='utf-8').read()
exec(src.split('\nclear()\nfence(')[0])          # the P class, mat(), clear()
import random


def garage_door(name):
    p = P(name)
    W, H = 3.76, 3.18
    n = 8
    ph = H / n
    for k in range(n):
        z0 = k * ph
        p.box(-0.03, 0.03, -W / 2, W / 2, z0 + 0.01, z0 + ph - 0.01, 'Paint')
        p.box(0.03, 0.045, -W / 2 + 0.05, W / 2 - 0.05, z0 + 0.05, z0 + ph - 0.05, 'Paint')        # the pressed panel
    p.cols.append((-0.04, 0.05, -W / 2, W / 2, 0.0, H))
    for k in range(7):                                                                                # seams
        p.box(0.03, 0.05, -W / 2, W / 2, (k + 1) * ph - 0.012, (k + 1) * ph + 0.012, 'Metal')
    for j in range(5):                                                                                # the window row in the 6th panel
        y0 = -W / 2 + 0.2 + j * (W - 0.4) / 5
        p.box(0.045, 0.06, y0 + 0.05, y0 + (W - 0.4) / 5 - 0.05, 5 * ph + 0.08, 6 * ph - 0.08, 'Glass')
    for sy in (-1, 1):                                                                                # side rails
        p.box(-0.05, 0.08, sy * (W / 2 + 0.03) - 0.03, sy * (W / 2 + 0.03) + 0.03, 0.0, H + 0.1, 'Metal')
    p.box(-0.07, 0.1, -W / 2 - 0.06, W / 2 + 0.06, H, H + 0.14, 'Metal')                            # the head box
    p.finish()


def garage_ice(name):
    p = P(name)
    rng = random.Random(17)
    W, H = 3.76, 3.18
    x = -W / 2 + 0.1
    while x < W / 2 - 0.2:
        wid = 0.25 + 0.2 * rng.random()
        ht = 0.14 + 0.2 * rng.random()
        p.box(0.0, 0.13 + 0.05 * rng.random(), x, x + wid, 0.0, ht, 'Light')                          # the lumps along the bottom edge
        x += wid * 0.7
    for sy in (-1, 1):                                                                                # ice running up both side rails
        h = 1.2 + 0.6 * rng.random()
        p.box(0.0, 0.1, sy * (W / 2 - 0.12) - 0.08, sy * (W / 2 - 0.12) + 0.08, 0.0, h, 'Light')
    for j in range(16):                                                                               # icicles from the seams
        y = -W / 2 + 0.2 + rng.random() * (W - 0.4)
        z = (1 + int(rng.random() * 6)) * (H / 8)
        ln = 0.1 + 0.22 * rng.random()
        p.cyl_z(0.05, y, z - ln, z, 0.016, 'Light', 6)
    p.finish()


def ladder(name):
    p = P(name)
    Hh, Wd = 5.6, 0.5
    for sy in (-1, 1):
        p.box(-0.03, 0.03, sy * Wd / 2 - 0.025, sy * Wd / 2 + 0.025, 0.0, Hh, 'Wood', True)
    for k in range(int(Hh / 0.3)):
        z = 0.25 + k * 0.3
        p.cyl_y(0.0, z, -Wd / 2, Wd / 2, 0.02, 'Wood', 8)
    for k in (0.7, 2.8):                                                                              # a couple of cross braces
        p.box(-0.04, -0.02, -Wd / 2, Wd / 2, k, k + 0.05, 'Wood')
    p.cols = [(-0.05, 0.12, -Wd / 2 - 0.03, Wd / 2 + 0.03, 0.0, Hh)]
    p.finish()


def roof_hatch(name):
    p = P(name)
    S = 1.1
    for sx in (-1, 1):
        p.box(sx * (S / 2 - 0.06) - 0.06, sx * (S / 2 - 0.06) + 0.06, -S / 2, S / 2, 0.0, 0.14, 'Wood', True)
        p.box(-S / 2, S / 2, sx * (S / 2 - 0.06) - 0.06, sx * (S / 2 - 0.06) + 0.06, 0.0, 0.14, 'Wood', True)
    p.box(-S / 2 + 0.12, S / 2 - 0.12, -S / 2 + 0.12, S / 2 - 0.12, 0.05, 0.09, 'Glass')
    p.box(-0.03, 0.03, -S / 2 + 0.12, S / 2 - 0.12, 0.09, 0.11, 'Metal')                              # the glazing bars
    p.box(-S / 2 + 0.12, S / 2 - 0.12, -0.03, 0.03, 0.09, 0.11, 'Metal')
    p.box(S / 2 - 0.2, S / 2 - 0.05, -0.1, 0.1, 0.14, 0.2, 'Metal')                                   # the latch
    p.finish()


def chain(name):
    p = P(name)
    L = 2.5
    p.cyl_z(0.0, 0.0, -0.04, 0.0, 0.05, 'Metal', 8)                                                    # the wall hook
    n = int(L / 0.07)
    for k in range(n):
        z = -0.05 - k * 0.07
        if k % 2 == 0:
            p.box(-0.006, 0.006, -0.016, 0.016, z - 0.07, z, 'Metal')
        else:
            p.box(-0.016, 0.016, -0.006, 0.006, z - 0.07, z, 'Metal')
    p.box(-0.02, 0.02, -0.15, 0.15, -L - 0.07, -L - 0.03, 'Metal')                                    # the T handle
    p.box(-0.012, 0.012, -0.012, 0.012, -L - 0.03, -L, 'Metal')
    p.cols = [(-0.15, 0.15, -0.3, 0.3, -L - 0.35, -L + 0.2)]
    p.finish()


clear()
garage_door('SM_P_GarageDoor')
garage_ice('SM_P_GarageIce')
ladder('SM_P_Ladder')
roof_hatch('SM_P_RoofHatch')
chain('SM_P_Chain')
print('workshop kit done')
