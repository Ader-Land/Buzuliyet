"""Post-pass for make_icons.py (runs inside Blender, background is fine): forces every icon to pure white with the shape in alpha,
and replaces the badge-style arrows (filled discs) with plain chevrons drawn here. The eye badge is dropped."""
import bpy, numpy as np, os

DIR = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\UI\Icons\png"
S = 256


def save(name, a):
    img = bpy.data.images.new(name, S, S, alpha=True)
    px = np.ones((S, S, 4), np.float32)
    px[..., 3] = np.clip(a, 0, 1)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = os.path.join(DIR, name + '.png')
    img.file_format = 'PNG'
    img.save()


for f in sorted(os.listdir(DIR)):
    if not f.endswith('.png'):
        continue
    im = bpy.data.images.load(os.path.join(DIR, f))
    px = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)
    px[..., :3] = 1.0
    im.pixels.foreach_set(px.ravel())
    im.save()

# chevrons (image rows go bottom-up in Blender)
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
u, v = (xx - S / 2) / (S / 2), (yy - S / 2) / (S / 2)
def chevron(up):
    vv = v if up else -v
    d_left = np.abs((vv - 0.25) + u * 0.9)       # two thick strokes meeting at the tip
    d_right = np.abs((vv - 0.25) - u * 0.9)
    stroke = np.minimum(np.where(u <= 0, d_left, 9), np.where(u >= 0, d_right, 9))
    inside = (np.abs(u) < 0.72) & (vv < 0.32) & (vv > -0.45)
    return np.where(inside, np.clip((0.16 - stroke) * 40, 0, 1), 0)
save('T_Icon_ArrowUp', chevron(True))
save('T_Icon_ArrowDown', chevron(False))
eye = os.path.join(DIR, 'T_Icon_Eye.png')
if os.path.exists(eye):
    os.remove(eye)
print('icons fixed')
