import bpy, numpy as np, json, math, os
HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout.json')))
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))
X0, X1, Y0, Y1, S = -250.0, 340.0, -130.0, 520.0, 1.6
W, H = int((X1 - X0) * S), int((Y1 - Y0) * S)
img = np.ones((H, W, 3), np.float32) * np.array([0.92, 0.94, 0.97])
ys, xs = np.mgrid[0:H, 0:W]
wx = X0 + xs / S
wy = Y0 + ys / S


def stamp_line(pts, width, color):
    for a, b in zip(pts[:-1], pts[1:]):
        ax, ay = a
        bx, by = b
        x0, x1 = int((min(ax, bx) - width - X0) * S), int((max(ax, bx) + width - X0) * S)
        y0, y1 = int((min(ay, by) - width - Y0) * S), int((max(ay, by) + width - Y0) * S)
        x0, y0 = max(x0, 0), max(y0, 0)
        x1, y1 = min(x1, W), min(y1, H)
        if x1 <= x0 or y1 <= y0:
            continue
        px, py = wx[y0:y1, x0:x1], wy[y0:y1, x0:x1]
        dx, dy = bx - ax, by - ay
        t = np.clip(((px - ax) * dx + (py - ay) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
        d = np.hypot(px - (ax + t * dx), py - (ay + t * dy))
        m = d < width / 2
        img[y0:y1, x0:x1][m] = color


stamp_line(L['creek']['pts'], L['creek']['w'], np.array([0.45, 0.65, 0.9]))
for r in L['roads'].values():
    stamp_line(r['pts'], r['w'], np.array([0.55, 0.55, 0.55]))
m = np.hypot(wx, wy) < L['square_r']
img[m] = np.array([0.7, 0.7, 0.65])
cols = {'Cottage': (0.8, 0.5, 0.3), 'House2F': (0.85, 0.35, 0.3), 'Apartment': (0.5, 0.4, 0.7), 'Shed': (0.6, 0.55, 0.4)}
for b in L['buildings']:
    mt = META[b['type']]
    hw, hd = mt['W'] / 2, mt['D'] / 2
    a = math.radians(b['yaw'])
    c, s = math.cos(a), math.sin(a)
    rx = (wx - b['x']) * c + (wy - b['y']) * s
    ry = -(wx - b['x']) * s + (wy - b['y']) * c
    mask = (np.abs(rx) < hw) & (np.abs(ry) < hd)
    col = (0.1, 0.5, 0.2) if b['hero'] else next((v for k, v in cols.items() if k in b['type']), (0.9, 0.2, 0.2))
    img[mask] = col
    # mark the front
    front = (np.abs(rx) < hw) & (ry > hd - 0.8) & (ry < hd)
    img[front] = (0, 0, 0)
out = np.dstack([img, np.ones((H, W))]).astype(np.float32)
im = bpy.data.images.new('layout_plot', W, H, alpha=False)
im.colorspace_settings.name = 'Non-Color'
im.pixels.foreach_set(np.flipud(out).ravel())
im.filepath_raw = os.path.join(HERE, 'layout_plot.png')
im.file_format = 'PNG'
im.save()
print('plotted', W, H)
