"""Procedural, seamlessly tiling PBR texture sets for the town (run inside Blender; numpy only).

Every set is written as T_<Name>_D.png (sRGB albedo), T_<Name>_N.png (tangent normal, DirectX green) and
T_<Name>_ORM.png (R = ambient occlusion, G = roughness, B = metallic). One tile = 1 m of surface unless the
set says otherwise; materials pick the real-world tile size.
"""
import bpy, numpy as np, os

OUT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Textures\Output"
os.makedirs(OUT, exist_ok=True)


# ------------------------------------------------------------------ noise helpers (all periodic)
def rng(seed):
    return np.random.default_rng(seed)


def fbm_fft(n, beta, seed, stretch=(1.0, 1.0)):
    """Periodic fractal noise in 0..1 from a 1/f^beta spectrum. stretch > 1 makes features longer along that axis."""
    r = rng(seed)
    f = np.fft.fft2(r.standard_normal((n, n)))
    fy = np.fft.fftfreq(n)[:, None] * n / stretch[0]
    fx = np.fft.fftfreq(n)[None, :] * n / stretch[1]
    k = np.sqrt(fx * fx + fy * fy)
    k[0, 0] = 1.0
    a = np.real(np.fft.ifft2(f / k ** beta))
    a -= a.min()
    a /= max(a.max(), 1e-9)
    return a


def voronoi(n, cells, seed, cells_y=None):
    """Periodic Worley noise: returns (F1 distance in cell units, F2, random value per nearest cell)."""
    r = rng(seed)
    cells_y = cells_y or cells
    pts = r.random((cells_y, cells, 2))
    val = r.random((cells_y, cells))
    ys, xs = np.mgrid[0:n, 0:n].astype(np.float32)
    ys = ys / n * cells_y
    xs = xs / n * cells
    cy = np.floor(ys).astype(int)
    cx = np.floor(xs).astype(int)
    f1 = np.full((n, n), 9.0, np.float32)
    f2 = np.full((n, n), 9.0, np.float32)
    v = np.zeros((n, n), np.float32)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            iy = (cy + dy) % cells_y
            ix = (cx + dx) % cells
            py = cy + dy + pts[iy, ix, 0]
            px = cx + dx + pts[iy, ix, 1]
            d = np.sqrt((ys - py) ** 2 + (xs - px) ** 2)
            closer = d < f1
            f2 = np.where(closer, f1, np.minimum(f2, d))
            v = np.where(closer, val[iy, ix], v)
            f1 = np.where(closer, d, f1)
    return f1, f2, v


def smooth(a, lo, hi):
    t = np.clip((a - lo) / max(hi - lo, 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


def normal_map(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    n = np.dstack([-dx * strength, -dy * strength, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * 0.5 + 0.5


def to_linear(srgb):
    return np.power(np.clip(srgb, 0, 1), 2.2)


def save(name, albedo, height, rough, ao, metal, nstrength, srgb=True):
    n = height.shape[0]
    d = albedo  # Blender stores float pixels as given when writing 8-bit PNG, so the sRGB values go in directly
    nm = normal_map(height, nstrength)
    orm = np.dstack([ao, rough, metal])
    for suffix, data, space in (('D', d, 'sRGB'), ('N', nm, 'Non-Color'), ('ORM', orm, 'Non-Color')):
        rgba = np.dstack([np.clip(data, 0, 1), np.ones((n, n))]).astype(np.float32)
        img = bpy.data.images.new('tmp_' + suffix, n, n, alpha=False, float_buffer=True)
        img.colorspace_settings.name = space
        img.pixels.foreach_set(np.flipud(rgba).ravel())
        img.filepath_raw = os.path.join(OUT, 'T_%s_%s.png' % (name, suffix))
        img.file_format = 'PNG'
        img.save()
        bpy.data.images.remove(img)
    print('wrote', name, n)


def lerp3(a, b, t):
    a = a[None, None, :] if a.ndim == 1 else a
    b = b[None, None, :] if b.ndim == 1 else b
    return a * (1 - t[..., None]) + b * t[..., None]


def col(r, g, b):
    return np.array([r, g, b], np.float32)


# ------------------------------------------------------------------ stone wall (rough-cut fieldstone courses)
def stone(n=2048, seed=11):
    """Rubble masonry: irregular polygonal fieldstones in rough courses, the classic Anatolian mountain-house wall."""
    f1, f2, v = voronoi(n, 10, seed, cells_y=6)
    edge = f2 - f1                       # distance towards the nearest stone border
    warp = fbm_fft(n, 2.4, seed + 1)
    edge = edge + 0.05 * (warp - 0.5)
    mortar = 1 - smooth(edge, 0.012, 0.035)
    dome = smooth(edge, 0.012, 0.35) ** 0.5
    stone_cols = [col(0.50, 0.47, 0.43), col(0.56, 0.52, 0.45), col(0.43, 0.42, 0.41), col(0.60, 0.54, 0.43), col(0.47, 0.44, 0.40), col(0.38, 0.37, 0.36)]
    pick = (v * len(stone_cols)).astype(int) % len(stone_cols)
    palette = np.array(stone_cols)[pick]
    mott = fbm_fft(n, 2.0, seed + 2)
    fine = fbm_fft(n, 1.0, seed + 3)
    grain = fbm_fft(n, 0.7, seed + 4)
    shade = 0.62 + 0.55 * (0.5 * mott + 0.5 * dome)
    albedo = palette * (shade * (0.8 + 0.4 * fine))[..., None] * (0.82 + 0.36 * v[..., None])
    albedo = albedo * (0.86 + 0.28 * grain[..., None])
    albedo = lerp3(albedo, col(0.30, 0.28, 0.26), np.clip(mortar * 0.85, 0, 1))
    lichen = smooth(fbm_fft(n, 2.6, seed + 5), 0.64, 0.82)[..., None] * 0.22
    albedo = albedo * (1 - lichen) + col(0.36, 0.40, 0.27)[None, None, :] * lichen
    h = dome * 0.75 + 0.2 * fine + 0.12 * mott + 0.05 * grain - 0.35 * mortar
    ao = np.clip(0.55 + 0.45 * smooth(dome, 0.0, 0.7), 0, 1)
    rough = np.clip(0.85 + 0.12 * fine - 0.05 * dome, 0.55, 1.0)
    save('Stone', albedo, h, rough, ao, np.zeros_like(h), 4.0)


# ------------------------------------------------------------------ rendered plaster (stucco) with cracks and stains
def plaster(n=2048, seed=21):
    low = fbm_fft(n, 2.4, seed)
    mid = fbm_fft(n, 1.6, seed + 1)
    fine = fbm_fft(n, 0.9, seed + 2)
    f1, f2, v = voronoi(n, 9, seed + 3)
    crack = smooth(f2 - f1, 0.0, 0.02)
    crack = (1 - crack) * smooth(fbm_fft(n, 2.0, seed + 4), 0.66, 0.74) * 0.9
    # long vertical water stains
    stain = smooth(fbm_fft(n, 2.6, seed + 5, stretch=(10.0, 1.0)), 0.55, 0.95) * 0.7
    base = col(0.80, 0.77, 0.70)
    albedo = base[None, None, :] * (0.9 + 0.12 * mid[..., None] - 0.1 * fine[..., None])
    albedo = albedo * (1 - 0.28 * stain[..., None]) * (1 - 0.5 * crack[..., None])
    albedo = albedo * (1 - 0.08 * smooth(low, 0.7, 1.0)[..., None])
    h = 0.5 * fine + 0.3 * mid - 0.9 * crack
    ao = np.clip(0.8 + 0.2 * fine - 0.5 * crack, 0, 1)
    rough = np.clip(0.82 + 0.12 * fine - 0.1 * stain, 0.5, 1.0)
    save('Plaster', albedo, h, rough, ao, np.zeros_like(h), 3.0)


# ------------------------------------------------------------------ weathered wooden planks (vertical boards)
def wood(n=2048, seed=31):
    r = rng(seed)
    boards = 8
    xs = np.arange(n)[None, :] / n * boards
    bid = np.floor(xs).astype(int) % boards
    bx = xs - np.floor(xs)
    shade = r.uniform(0.7, 1.15, boards)[bid]
    grain = fbm_fft(n, 1.0, seed + 1, stretch=(24.0, 1.0))
    ring = np.sin((bx * 7 + grain * 6) * np.pi * 2) * 0.5 + 0.5
    fine = fbm_fft(n, 1.2, seed + 2, stretch=(12.0, 1.0))
    gap = smooth(np.abs(bx - 0.5), 0.46, 0.495)  # dark seam between boards
    ys = np.arange(n)[:, None] / n
    # board ends: each board has a butt joint at its own height
    joint = r.random(boards)[bid]
    jd = np.abs(((ys - joint + 0.5) % 1.0) - 0.5)
    gap = np.maximum(gap, smooth(0.006 - jd, 0.0, 0.006))
    knots = np.zeros((n, n), np.float32)
    f1, f2, v = voronoi(n, 5, seed + 3)
    knots = smooth(0.12 - f1 * 0.5, 0.0, 0.1) * (v > 0.6)
    weather = fbm_fft(n, 2.0, seed + 4)
    base = col(0.42, 0.30, 0.20)
    gray = col(0.50, 0.46, 0.42)
    c = lerp3(base, gray, smooth(weather, 0.35, 0.8))
    albedo = c * (0.55 + 0.45 * grain[..., None]) * shade[..., None] * (0.9 + 0.2 * ring[..., None])
    albedo = albedo * (1 - 0.65 * gap[..., None]) * (1 - 0.6 * knots[..., None])
    h = 0.6 * grain + 0.25 * ring + 0.1 * fine - 0.9 * gap - 0.3 * knots
    ao = np.clip(1 - 0.85 * gap, 0, 1)
    rough = np.clip(0.75 + 0.15 * fine, 0.5, 1.0)
    save('Wood', albedo, h, rough, ao, np.zeros_like(h), 4.0)


# ------------------------------------------------------------------ corrugated sheet metal roof (painted, rusting)
def roof_metal(n=2048, seed=41):
    xs = np.arange(n)[None, :] / n
    ridges = 13.0
    prof = np.sin(xs * ridges * np.pi * 2) * np.ones((n, 1))
    h = prof * 0.5 + 0.5
    ys = np.arange(n)[:, None] / n
    seam = smooth(0.008 - np.abs(((xs * 1.0 + 0.5) % 1.0) - 0.5), 0.0, 0.008) * np.ones((n, 1))
    rust_mask = smooth(fbm_fft(n, 2.6, seed), 0.6, 0.9) * 0.7
    rust2 = smooth(fbm_fft(n, 1.2, seed + 1), 0.55, 0.85) * rust_mask
    streak = smooth(fbm_fft(n, 2.4, seed + 2, stretch=(10.0, 1.0)), 0.55, 0.9)
    paint = col(0.30, 0.34, 0.33)
    rust = col(0.42, 0.20, 0.10)
    albedo = lerp3(paint[None, None, :] * (0.85 + 0.25 * h[..., None]), rust, np.clip(rust_mask * 0.5 + rust2 * 0.5 + streak * 0.12, 0, 1))
    albedo = albedo * (1 - 0.3 * seam[..., None])
    ao = np.clip(0.75 + 0.25 * h - 0.4 * seam, 0, 1)
    rough = np.clip(0.38 + 0.5 * rust_mask + 0.15 * streak, 0.25, 1.0)
    metal = np.clip(0.9 - 0.9 * np.clip(rust_mask * 1.2, 0, 1), 0, 1)
    save('RoofMetal', albedo, h + 0.2 * seam, rough, ao, metal, 7.0)


# ------------------------------------------------------------------ clay roof tiles
def roof_tile(n=2048, seed=51):
    r = rng(seed)
    rows, per = 6, 6
    ys, xs = np.mgrid[0:n, 0:n].astype(np.float32) / n
    ry = ys * rows
    row = np.floor(ry).astype(int)
    fy = ry - np.floor(ry)
    off = (row % 2) * 0.5 / per
    rx = ((xs + off) * per)
    col_id = np.floor(rx).astype(int)
    fx = rx - np.floor(rx)
    tile_rand = r.random((rows, per + 1))
    tv = tile_rand[row % rows, col_id % per]
    curve = np.sin(fx * np.pi)
    ramp = fy ** 0.8
    h = curve * 0.5 + ramp * 0.5
    groove = smooth(np.abs(fx - 0.5), 0.44, 0.5)
    shadow = smooth(fy, 0.0, 0.15)
    base = col(0.44, 0.19, 0.12)
    alt = col(0.32, 0.15, 0.11)
    albedo = lerp3(base[None, None, :] + 0 * h[..., None], alt, tv)
    mott = fbm_fft(n, 1.8, seed + 1)
    lichen = smooth(fbm_fft(n, 2.4, seed + 2), 0.6, 0.78)[..., None] * 0.35
    albedo = albedo * (0.8 + 0.4 * mott[..., None]) * (0.55 + 0.45 * shadow[..., None]) * (1 - 0.3 * groove[..., None])
    albedo = albedo * (1 - lichen) + col(0.38, 0.42, 0.30)[None, None, :] * lichen
    ao = np.clip(0.4 + 0.6 * shadow - 0.3 * groove, 0, 1)
    rough = np.clip(0.75 + 0.2 * mott, 0.5, 1.0)
    save('RoofTile', albedo, h, rough, ao, np.zeros_like(h), 6.0)


# ------------------------------------------------------------------ snow (fine grain; the sparkle is the roughness)
def snow(n=1024, seed=61):
    big = fbm_fft(n, 2.6, seed)
    mid = fbm_fft(n, 1.7, seed + 1)
    fine = fbm_fft(n, 0.8, seed + 2)
    h = big * 0.5 + mid * 0.35 + fine * 0.15
    albedo = col(0.93, 0.95, 0.98)[None, None, :] * (0.94 + 0.08 * mid[..., None]) + col(-0.02, 0.0, 0.03)[None, None, :] * big[..., None]
    sparkle = smooth(fbm_fft(n, 0.2, seed + 3), 0.8, 0.93)
    rough = np.clip(0.62 - 0.35 * sparkle + 0.08 * mid, 0.2, 1.0)
    ao = np.clip(0.85 + 0.15 * h, 0, 1)
    save('Snow', albedo, h, rough, ao, np.zeros_like(h), 2.2)


# ------------------------------------------------------------------ rock face
def rock(n=2048, seed=71):
    a = fbm_fft(n, 2.0, seed)
    b = fbm_fft(n, 1.2, seed + 1)
    ridged = 1 - np.abs(a * 2 - 1)
    f1, f2, v = voronoi(n, 7, seed + 2)
    crack = 1 - smooth(f2 - f1, 0.0, 0.05)
    h = ridged ** 1.5 * 0.7 + b * 0.25 - crack * 0.5
    albedo = lerp3(col(0.27, 0.27, 0.28) + 0 * h[..., None], col(0.42, 0.40, 0.37), smooth(b, 0.3, 0.8))
    albedo = albedo * (0.8 + 0.4 * ridged[..., None]) * (1 - 0.55 * crack[..., None])
    ao = np.clip(0.3 + 0.7 * smooth(h, -0.2, 0.7), 0, 1)
    rough = np.clip(0.85 + 0.12 * b, 0.6, 1.0)
    save('Rock', albedo, h, rough, ao, np.zeros_like(h), 6.0)


# ------------------------------------------------------------------ frozen dirt and gravel (ground under thin snow)
def ground(n=1024, seed=81):
    f1, f2, v = voronoi(n, 40, seed)
    peb = smooth(0.5 - f1, 0.0, 0.5)
    a = fbm_fft(n, 2.0, seed + 1)
    b = fbm_fft(n, 1.0, seed + 2)
    h = peb * 0.5 + a * 0.4 + b * 0.1
    albedo = lerp3(col(0.30, 0.26, 0.22) + 0 * h[..., None], col(0.46, 0.42, 0.37), v)
    albedo = albedo * (0.7 + 0.5 * a[..., None]) * (0.6 + 0.4 * peb[..., None])
    ao = np.clip(0.4 + 0.6 * peb, 0, 1)
    rough = np.clip(0.8 + 0.15 * b, 0.5, 1.0)
    save('Ground', albedo, h, rough, ao, np.zeros_like(h), 4.0)


# ------------------------------------------------------------------ road: packed dirty snow with ruts
def road(n=1024, seed=91, dry=False):
    """Village gravel road under thin, dirty snow: dark gritty ground with ruts and patchy slush. dry=True: the same road in summer
    (T_RoadDry, Phase 8 sunny town): no slush, a little dustier, same ruts so the shared normal map still fits."""
    a = fbm_fft(n, 2.2, seed)
    b = fbm_fft(n, 1.0, seed + 1)
    f1, f2, v = voronoi(n, 70, seed + 2)
    grit = smooth(0.35 - f1, 0.0, 0.35)
    xs = np.arange(n)[None, :] / n
    rut = smooth(np.abs(np.sin(xs * np.pi * 2 * 2)), 0.45, 0.95) * np.ones((n, 1))
    h = 0.45 * a + 0.1 * b + 0.35 * grit - 0.25 * rut
    snow = smooth(fbm_fft(n, 2.4, seed + 3), 0.52, 0.72) * (1.0 - 0.7 * rut)   # slush clings to the ridge between the ruts
    base = lerp3(col(0.27, 0.24, 0.21) + 0 * h[..., None], col(0.40, 0.37, 0.33), v)
    base = base * (0.7 + 0.5 * a[..., None]) * (0.75 + 0.35 * grit[..., None])
    if dry:
        dust = smooth(fbm_fft(n, 2.4, seed + 3), 0.45, 0.8) * (1.0 - 0.6 * rut)
        albedo = lerp3(base * 1.12, col(0.52, 0.47, 0.40) + 0 * h[..., None], np.clip(dust * 0.45, 0, 1))
        ao = np.clip(0.55 + 0.45 * a, 0, 1)
        rough = np.clip(0.85 - 0.1 * rut + 0.1 * b, 0.5, 1.0)
        save('RoadDry', albedo, h, rough, ao, np.zeros_like(h), 3.5)
        return
    albedo = lerp3(base, col(0.82, 0.84, 0.88) + 0 * h[..., None], np.clip(snow * 0.8, 0, 1))
    ao = np.clip(0.55 + 0.45 * a, 0, 1)
    rough = np.clip(0.8 - 0.25 * rut + 0.1 * b - 0.2 * snow, 0.35, 1.0)
    save('Road', albedo, h, rough, ao, np.zeros_like(h), 3.5)


# ------------------------------------------------------------------ summer grass with bare patches (Phase 8 sunny town; same 1 m tile as ground)
def grass(n=1024, seed=111):
    a = fbm_fft(n, 2.3, seed)
    b = fbm_fft(n, 1.1, seed + 1)
    blades = smooth(fbm_fft(n, 0.15, seed + 2, stretch=(1.0, 4.0)), 0.2, 0.8)
    patch = smooth(fbm_fft(n, 2.0, seed + 3), 0.74, 0.86)          # worn, bare earth here and there
    green = lerp3(col(0.10, 0.17, 0.05) + 0 * a[..., None], col(0.24, 0.31, 0.09), smooth(a, 0.25, 0.85))
    green = lerp3(green, col(0.33, 0.33, 0.14) + 0 * a[..., None], smooth(b, 0.6, 0.95) * 0.6)   # dry yellowish tufts
    green = green * (0.6 + 0.65 * blades[..., None])
    earth = col(0.30, 0.25, 0.19)[None, None, :] * (0.8 + 0.3 * b[..., None])
    albedo = lerp3(green, earth, patch)
    h = 0.5 * blades + 0.3 * a - 0.2 * patch
    ao = np.clip(0.55 + 0.45 * blades, 0, 1)
    rough = np.clip(0.75 + 0.2 * b, 0.5, 1.0)
    save('Grass', albedo, h, rough, ao, np.zeros_like(h), 3.0)


# ------------------------------------------------------------------ concrete
def concrete(n=1024, seed=101):
    a = fbm_fft(n, 2.0, seed)
    b = fbm_fft(n, 1.0, seed + 1)
    f1, f2, v = voronoi(n, 70, seed + 2)
    pore = smooth(0.08 - f1, 0.0, 0.08) * (v > 0.7)
    stain = smooth(fbm_fft(n, 2.6, seed + 3, stretch=(8.0, 1.0)), 0.5, 0.9)
    albedo = col(0.55, 0.55, 0.53)[None, None, :] * (0.85 + 0.2 * a[..., None]) * (1 - 0.25 * stain[..., None]) * (1 - 0.5 * pore[..., None])
    h = 0.4 * a + 0.2 * b - 0.5 * pore
    ao = np.clip(0.85 + 0.15 * a - 0.4 * pore, 0, 1)
    rough = np.clip(0.88 + 0.1 * b, 0.5, 1.0)
    save('Concrete', albedo, h, rough, ao, np.zeros_like(h), 3.0)


import sys
ALL = {'stone': stone, 'plaster': plaster, 'wood': wood, 'roof_metal': roof_metal, 'roof_tile': roof_tile, 'snow': snow, 'rock': rock,
       'ground': ground, 'road': road, 'road_dry': lambda: road(dry=True), 'grass': grass, 'concrete': concrete}
# blender.exe -b --factory-startup --python gen_textures.py -- grass road_dry   (only these sets; nothing after -- builds all)
ONLY = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(ALL)
for key in ONLY:
    ALL[key]()
print('textures done')
