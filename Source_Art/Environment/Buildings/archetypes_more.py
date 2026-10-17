# Further building archetypes. Executed inside build_buildings.py (uses its helpers).

def walls_all(m, r, z0, z1, ops, ground, rng, wall_mat='Plaster', plinth=True, shutters=True, frame_mat='Trim'):
    for side in ('front', 'back', 'left', 'right'):
        build_wall(m, side, r, z0, z1, ops.get(side, []), ground, wall_mat=wall_mat, plinth=plinth, rng=rng,
                   shutters=shutters, frame_mat=frame_mat)


def house2f(name, W=8.0, D=7.0, seed=1, roof='RoofTile', ang=32.0, overhang=0.55, bay=True):
    """Two-storey town house: stone ground floor, jettied half-timbered upper floor, optional bay window (cumba)."""
    rng = random.Random(seed)
    m = MB(name)
    r1 = (-W / 2, W / 2, -D / 2, D / 2)
    r2 = (-W / 2 - 0.0, W / 2, -D / 2 - overhang, D / 2)
    du = W * rng.choice((0.3, 0.5, 0.7))
    g_front = [O('door', du)] + [O('window', u) for u in (W * 0.17, W * 0.83, W * 0.5) if abs(u - du) > 1.7][:2]
    g_back = [O('window', W * 0.25), O('window', W * 0.5), O('window', W * 0.75)]
    g_left = [O('window', D * 0.5)]
    g_right = [O('window', D * 0.35), O('window', D * 0.7)]
    foundation(m, r1)
    walls_all(m, r1, 0.0, H1, dict(front=g_front, back=g_back, left=g_left, right=g_right), True, rng)
    floor_slab(m, r1, 0.0)
    # jetty: joists and brackets under the overhang
    m.box(r2[0], r2[1], r2[2], r1[2], H1 - 0.28, H1, 'WoodDark', True)
    for xx in [r1[0] + 0.4 + i * 1.4 for i in range(int((W - 0.8) / 1.4) + 1)]:
        m.prism_x(xx, xx + 0.12, [(r1[2], H1 - 1.0), (r1[2], H1 - 0.28), (r2[2], H1 - 0.28)], 'WoodDark')
    # upper floor
    hole = (r1[1] - T - 1.35, r1[1] - T - 0.15, r1[2] + T + 0.2, r1[2] + T + 0.2 + 14 * 0.27)
    floor_slab(m, r2, H1, hole=hole)
    z1 = H1 * 2
    u_front = [O('window', W * 0.2, h=1.3, sill=0.9), O('window', W * 0.8, h=1.3, sill=0.9)]
    if not bay:
        u_front.append(O('window', W * 0.5, h=1.3, sill=0.9))
    u_back = [O('window', W * 0.25, h=1.3, sill=0.9), O('window', W * 0.75, h=1.3, sill=0.9)]
    u_left = [O('window', (D + overhang) * 0.5, h=1.3, sill=0.9)]
    u_right = [O('window', (D + overhang) * 0.3, h=1.3, sill=0.9), O('window', (D + overhang) * 0.7, h=1.3, sill=0.9)]
    walls_all(m, r2, H1, z1, dict(front=u_front, back=u_back, left=u_left, right=u_right), False, rng, plinth=False)
    for side, rr, (a, b) in (('front', r2, (0.2, W - 0.2)),):
        timber_frame(m, side, rr, H1 + 0.1, z1 - 0.12, a, b, 1.4)
    if bay:
        bw = 2.4
        bx0, bx1 = W * 0.5 - bw / 2 - W / 2, W * 0.5 + bw / 2 - W / 2
        br = (bx0, bx1, r2[2] - 0.75, r2[2] + 0.02)
        m.box(bx0 - 0.05, bx1 + 0.05, br[2], br[3], H1 - 0.3, H1 + 0.02, 'WoodDark', True)
        for side, op in (('front', [O('window', bw / 2, w=1.5, h=1.3, sill=0.9)]),):
            build_wall(m, side, br, H1, z1 - 0.2, op, False, wall_mat='WoodDark', plinth=False, rng=rng, shutters=False)
        build_wall(m, 'left', br, H1, z1 - 0.2, [], False, wall_mat='WoodDark', plinth=False, rng=rng)
        build_wall(m, 'right', br, H1, z1 - 0.2, [], False, wall_mat='WoodDark', plinth=False, rng=rng)
        m.rbox(bx0 - 0.1, bx1 + 0.1, -0.1, 0.9 / math.cos(math.radians(20)), 0.0, 0.07, br[2], z1 - 0.2, 20, +1, 'Roof')
    zr = gable_roof(m, r2, z1, ang=ang, mat=roof, over_front=0.5, over_side=0.4)
    # chimney on the ridge, stovepipe
    chimney(m, r1[1] - 1.2, 0.0, z1 + 0.15, zr + 1.0)
    stairs(m, hole[0], hole[2], +1, 1.2, H1, 14)
    porch(m, r1, 'front', du, width=1.8, roof=False)
    door_x = -W / 2 + du
    px = -W * 0.1
    if abs(px - door_x) < 2.4:
        px = door_x + 2.6 if door_x + 2.6 < W / 2 - 2.6 else door_x - 2.6
    partition(m, 'x', px, r1, 0.0, H1, [(-0.4, 0.5)])
    partition(m, 'x', px, r2, H1, z1, [(-0.4, 0.5)])
    m.finish(OUT)
    META[name] = dict(W=W, D=D, door_u=du, front='-Y', floors=2, part_x=px, stair_x0=hole[0], stair_x1=hole[1], stair_y0=hole[2], stair_y1=hole[3])


def apartment(name, W=14.0, D=10.0, floors=3, seed=1):
    rng = random.Random(seed)
    m = MB(name)
    r = (-W / 2, W / 2, -D / 2, D / 2)
    foundation(m, r)
    FH = 2.9
    cols = 5
    du = W / 2
    hole = (r[0] + T + 0.2, r[0] + T + 1.4, r[2] + T + 0.2, r[2] + T + 0.2 + 15 * 0.27)
    for s in range(floors):
        z0, z1 = s * FH, (s + 1) * FH
        us = [W * (i + 0.5) / cols for i in range(cols)]
        front = [O('window', u, h=1.4, sill=0.9) for u in us if not (s == 0 and abs(u - du) < 1.6)]
        if s == 0:
            front.append(O('doubledoor', du, w=1.6, h=2.2))
        back = [O('window', u, h=1.4, sill=0.9) for u in us]
        side = [O('window', D * 0.3, h=1.4, sill=0.9), O('window', D * 0.7, h=1.4, sill=0.9)]
        walls_all(m, r, z0, z1, dict(front=front, back=back, left=side, right=side), s == 0, rng, wall_mat='Concrete' if rng.random() < 0.5 else 'Plaster', plinth=(s == 0), shutters=False)
        floor_slab(m, r, z0, hole=hole if s > 0 else None, mat='Floor')
        stairs(m, hole[0], hole[2], +1, 1.2, FH, 15, z_base=z0, mat='Concrete') if s < floors - 1 else None
        if s >= 1:
            for ub in (W * 0.3 - 1.2, W * 0.7 - 1.2):
                balcony(m, r, 'front', ub, ub + 2.4, z0 + 0.0)
    ztop = floors * FH
    zr = flat_roof(m, r, ztop)
    water_tank(m, r[0] + 3.0, 1.0, zr)
    water_tank(m, r[0] + 5.0, 1.0, zr)
    for i in range(4):
        dish(m, r[1] - 1.0 - i * 1.6, r[2] + 1.0, zr + 0.6)
    m.box(r[0] + 0.6, r[0] + 3.0, r[3] - 2.4, r[3] - 0.6, zr, zr + 2.2, 'Concrete', True)       # stair head
    m.finish(OUT)
    META[name] = dict(W=W, D=D, door_u=du, front='-Y', floors=floors)


def shop(name, W=12.0, D=9.0, seed=1):
    rng = random.Random(seed)
    m = MB(name)
    r = (-W / 2, W / 2, -D / 2, D / 2)
    SH = 3.3
    foundation(m, r)
    front = [O('shopfront', 2.0, w=2.6), O('doubledoor', 4.6, w=1.9, h=2.4), O('shopfront', 7.2, w=2.6), O('window', 10.4, h=1.3, sill=1.0)]
    back = [O('window', 3.0, h=1.0, sill=1.5), O('window', 6.5, h=1.0, sill=1.5), O('window', 9.5, h=1.0, sill=1.5)]
    side = [O('window', D * 0.5, h=1.0, sill=1.6)]
    walls_all(m, r, 0.0, SH, dict(front=front, back=back, left=side, right=side), True, rng, plinth=False, shutters=False)
    floor_slab(m, r, 0.0)
    zr = flat_roof(m, r, SH)
    sign_band(m, r, 'front', 0.6, W - 0.6, SH - 0.2, h=0.9)
    awning(m, r, 'front', 0.6, 3.5, 2.7, 1.4, 0.45)
    awning(m, r, 'front', 6.0, 8.9, 2.7, 1.4, 0.45)
    porch(m, r, 'front', 4.6, width=2.4, depth=1.2, roof=False)
    partition(m, 'y', r[3] - 2.4, r, 0.0, SH, [(-1.0, 0.0)])
    for i in range(3):
        dish(m, r[0] + 1.5 + i * 1.5, r[3] - 1.0, zr + 0.6)
    m.finish(OUT)
    META[name] = dict(W=W, D=D, door_u=4.6, front='-Y', floors=1)


def hospital(name, W=20.0, D=12.0, seed=1):
    rng = random.Random(seed)
    m = MB(name)
    r = (-W / 2, W / 2, -D / 2, D / 2)
    foundation(m, r)
    FH = 3.3
    du = W / 2
    hole = (r[0] + T + 0.3, r[0] + T + 1.5, r[2] + T + 0.3, r[2] + T + 0.3 + 15 * 0.27)
    for s in range(2):
        z0, z1 = s * FH, (s + 1) * FH
        front = [O('strip', u, w=2.6, h=1.3, sill=1.0) for u in (2.4, 5.8, 14.2, 17.6) if True]
        if s == 0:
            front.append(O('doubledoor', du, w=2.0, h=2.4))
        else:
            front.append(O('strip', du, w=2.6, h=1.3, sill=1.0))
        back = [O('strip', u, w=2.4, h=1.3, sill=1.0) for u in (3, 7, 11, 15, 18.5)][:5]
        side = [O('strip', D * 0.5, w=2.4, h=1.3, sill=1.0)]
        walls_all(m, r, z0, z1, dict(front=front, back=back, left=side, right=side), s == 0, rng, plinth=False, shutters=False)
        floor_slab(m, r, z0, hole=hole if s else None)
    stairs(m, hole[0], hole[2], +1, 1.2, FH, 15)
    zr = flat_roof(m, r, 2 * FH, parapet=0.8)
    # entrance canopy on two columns and a ramp
    m.box(du - 3.2, du + 3.2, r[2] - 3.0, r[2], 3.0, 3.25, 'Concrete', True)
    for cx in (du - 2.8, du + 2.8):
        m.box(cx - 0.18, cx + 0.18, r[2] - 2.8 - 0.18, r[2] - 2.8 + 0.18, 0.0, 3.0, 'Concrete', True)
    m.box(du - 3.2, du + 3.2, r[2] - 3.2, r[2], -0.05, 0.12, 'Stone', True)
    m.box(du - 1.0, du + 1.0, r[2] - 3.4, r[2] - 3.2, -0.05, 0.1, 'Stone', True)
    sign_band(m, r, 'front', du - 1.5, du + 1.5, 3.4, h=0.7)
    m.box(du + 4.4, du + 4.8, r[2] - 0.2, r[2], 3.4, 4.6, 'Metal')                   # red-cross post stand-in
    m.box(r[1] - 3.0, r[1] - 0.8, r[3] - 2.6, r[3] - 0.8, zr, zr + 2.4, 'Concrete', True)
    for i in range(3):
        m.cyl(r[0] + 3.0 + i * 2.2, 0.0, zr, zr + 0.9, 0.2, 'Metal', 10)
    partition(m, 'y', 0.5, r, 0.0, FH, [(-6.0, -4.9), (-0.4, 0.7), (5.0, 6.1)], 'Plaster')
    m.finish(OUT)
    META[name] = dict(W=W, D=D, door_u=du, front='-Y', floors=2)


def workshop(name, W=18.0, D=12.0, seed=1):
    rng = random.Random(seed)
    m = MB(name)
    r = (-W / 2, W / 2, -D / 2, D / 2)
    WH = 4.8
    foundation(m, r)
    front = [O('garage', 4.0, w=3.8, h=3.2), O('garage', 8.8, w=3.8, h=3.2), O('door', 12.5, w=1.0, h=2.2), O('window', 15.5, w=1.4, h=1.0, sill=1.6)]
    back = [O('window', u, w=1.4, h=1.0, sill=1.8) for u in (3, 6.5, 10, 13.5)]
    side = [O('window', D * 0.5, w=1.4, h=1.0, sill=1.8)]
    walls_all(m, r, 0.0, WH, dict(front=front, back=back, left=side, right=side), True, rng, wall_mat='Concrete', plinth=True, shutters=False)
    floor_slab(m, r, 0.0, mat='Concrete')
    zr = gable_roof(m, r, WH, ang=16.0, mat='Roof', over_front=0.5, over_side=0.3)
    chimney(m, r[1] - 2.0, r[3] - 1.0, WH + 0.15, zr + 0.5, w=0.45)
    stovepipe(m, r[0] + 3.0, r[3] - 1.2, WH + 0.15, zr + 0.7)
    partition(m, 'y', r[3] - 3.0, r, 0.0, WH, [(r[0] + 1.0, r[0] + 2.2)], 'Concrete')
    # a lean-to for stored parts on the right gable
    m.box(r[1] + 0.05, r[1] + 3.2, r[2] + 1.0, r[2] + 6.5, -0.2, 0.0, 'Concrete', True)
    for (x, y) in ((r[1] + 3.1, r[2] + 1.1), (r[1] + 3.1, r[2] + 6.4)):
        m.box(x - 0.07, x + 0.07, y - 0.07, y + 0.07, 0.0, 2.9, 'WoodDark', True)
    m.rbox(r[1] + 0.0, r[1] + 3.4, -0.1, 5.8, 0.0, 0.08, r[2] + 1.0, 3.0, 8, +1, 'Roof') if False else None
    m.finish(OUT)
    META[name] = dict(W=W, D=D, door_u=4.0, front='-Y', floors=1)


def teahouse(name, W=7.5, D=6.0, seed=1):
    rng = random.Random(seed)
    m = MB(name)
    r = (-W / 2, W / 2, -D / 2, D / 2)
    foundation(m, r)
    front = [O('door', W * 0.3, w=1.0), O('shopfront', W * 0.7, w=2.2, h=1.6, sill=0.7)]
    walls_all(m, r, 0.0, H1, dict(front=front, back=[O('window', W * 0.3), O('window', W * 0.7)], left=[O('window', D * 0.5)], right=[O('window', D * 0.5)]), True, rng)
    floor_slab(m, r, 0.0)
    zr = gable_roof(m, r, H1, ang=26.0, mat='RoofTile', over_front=2.2, over_side=0.4)
    # veranda posts and a low stone terrace with benches
    for i in range(4):
        xx = r[0] + 0.3 + i * (W - 0.6) / 3
        m.box(xx - 0.08, xx + 0.08, r[2] - 2.0, r[2] - 1.84, 0.1, H1 - 0.05, 'WoodDark', True)
    m.box(r[0], r[1], r[2] - 2.2, r[2] - 0.03, -0.1, 0.1, 'Stone', True)
    chimney(m, r[1] - 0.9, 0.5, H1 + 0.15, zr + 0.9)
    m.finish(OUT)
    META[name] = dict(W=W, D=D, door_u=W * 0.3, front='-Y', floors=1)


def shed(name, W=6.0, D=4.5, seed=1):
    rng = random.Random(seed)
    m = MB(name)
    r = (-W / 2, W / 2, -D / 2, D / 2)
    foundation(m, r)
    front = [O('plainhole', W * 0.35, w=1.8, h=2.0)]
    walls_all(m, r, 0.0, 2.5, dict(front=front, back=[O('smallwindow', W * 0.5)], left=[], right=[O('smallwindow', D * 0.5)]), True, rng, wall_mat='Stone', plinth=False, shutters=False)
    floor_slab(m, r, 0.0, mat='Floor')
    mono_roof(m, r, 2.5, 14.0, 'Roof', over=0.45)
    # hay bales and a stack of logs in the open bay
    for i in range(3):
        m.box(r[1] - 2.0 + (i % 2) * 0.55, r[1] - 1.45 + (i % 2) * 0.55, r[3] - 1.2, r[3] - 0.2, 0.0 + (i // 2) * 0.4, 0.4 + (i // 2) * 0.4, 'Floor', True)
    m.finish(OUT)
    META[name] = dict(W=W, D=D, door_u=W * 0.35, front='-Y', floors=1)


def mosque(name, seed=1):
    rng = random.Random(seed)
    m = MB(name)
    W = D = 13.0
    r = (-W / 2, W / 2, -D / 2, D / 2)
    foundation(m, r)
    WH = 6.5
    front = [O('doubledoor', W / 2, w=2.2, h=3.0)] + [O('window', u, w=1.1, h=2.2, sill=1.5) for u in (2.6, 10.4)]
    side = [O('window', u, w=1.1, h=2.2, sill=1.5) for u in (3.0, 6.5, 10.0)]
    walls_all(m, r, 0.0, WH, dict(front=front, back=side, left=side, right=side), True, rng, plinth=True, shutters=False)
    floor_slab(m, r, 0.0, mat='Floor')
    m.box(r[0] - 0.05, r[1] + 0.05, r[2] - 0.05, r[3] + 0.05, WH, WH + 0.3, 'Stone', True)
    m.box(r[0] + T, r[1] - T, r[2] + T, r[3] - T, WH - 0.05, WH + 0.1, 'Plaster', True)
    dome(m, 0.0, 0.0, WH + 0.3, 5.6, 'Metal')
    cone(m, 0.0, 0.0, WH + 0.3 + 5.0, WH + 0.3 + 6.6, 0.5, 0.05, 'Metal', 10)
    # four small corner domes and a porch
    for (cx, cy) in ((r[0] + 1.2, r[2] + 1.2), (r[1] - 1.2, r[2] + 1.2), (r[0] + 1.2, r[3] - 1.2), (r[1] - 1.2, r[3] - 1.2)):
        dome(m, cx, cy, WH + 0.3, 1.2, 'Metal', 12)
    porch(m, r, 'front', W / 2, width=4.0, depth=2.0, roof=False)
    # minaret in the north-east corner
    mx, my = r[1] + 2.4, r[2] + 1.0
    m.box(mx - 1.0, mx + 1.0, my - 1.0, my + 1.0, -SKIRT, 0.0, 'Stone', True)
    cone(m, mx, my, 0.0, 3.0, 0.95, 0.95, 'Stone', 12, True)
    cone(m, mx, my, 3.0, 15.0, 0.85, 0.7, 'Plaster', 16, True)
    cone(m, mx, my, 15.0, 15.4, 1.25, 1.25, 'Stone', 16)
    cone(m, mx, my, 15.4, 16.6, 1.05, 1.05, 'Metal', 16)
    cone(m, mx, my, 16.6, 22.5, 0.65, 0.65, 'Plaster', 14)
    cone(m, mx, my, 22.5, 22.9, 0.95, 0.95, 'Stone', 14)
    cone(m, mx, my, 22.9, 27.5, 0.78, 0.0, 'Metal', 14)
    m.finish(OUT)
    META[name] = dict(W=W, D=D, door_u=W / 2, front='-Y', floors=1)
