"""Renders sign lettering to transparent PNGs (run inside Blender). The strings come from signs.json, which is
exported from ST_UI by the Unreal side (key -> Turkish text), so ST_UI stays the single source of truth.
Default editor fonts lack Turkish glyphs (G-breve, dotted I), hence a real TTF is rasterised here."""
import bpy, json, os, math

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Signs"
# an OFL font shipped with the project: Arial's licence does not clearly cover lettering baked into game textures (Phase 9.E)
FONT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\UI\Fonts\_candidates\barlow\Barlow-SemiBold.ttf"
data = json.load(open(os.path.join(HERE, 'signs.json'), encoding='utf-8'))

scene = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
font = bpy.data.fonts.load(FONT)

cam_data = bpy.data.cameras.new('SignCam')
cam_data.type = 'ORTHO'
cam = bpy.data.objects.new('SignCam', cam_data)
scene.collection.objects.link(cam)
cam.location = (0, 0, 5)
cam.rotation_euler = (0, 0, 0)
scene.camera = cam

try:
    scene.render.engine = 'BLENDER_WORKBENCH'
except TypeError as e:
    print('engine error', e)
scene.render.film_transparent = True
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.display.shading.light = 'FLAT'
scene.display.shading.color_type = 'SINGLE'
scene.display.shading.single_color = (0.05, 0.045, 0.04)
try:
    scene.view_settings.view_transform = 'Standard'
except Exception as e:
    print('view transform', e)

W, H = 2048, 256
scene.render.resolution_x, scene.render.resolution_y = W, H
scene.render.resolution_percentage = 100
cam_data.ortho_scale = 8.0   # canvas is 8 m wide, 1 m high

for key, text in data.items():
    for o in list(bpy.data.objects):
        if o.type == 'FONT':
            bpy.data.objects.remove(o, do_unlink=True)
    cu = bpy.data.curves.new('t', 'FONT')
    cu.body = text
    cu.font = font
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.size = 0.8
    cu.extrude = 0.0
    ob = bpy.data.objects.new('t', cu)
    scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    # fit: scale so the text fills at most 92 percent of the width and 70 percent of the height
    bb = ob.dimensions
    s = min(0.92 * 8.0 / max(bb.x, 1e-6), 0.70 * 1.0 / max(bb.y, 1e-6), 3.0)
    ob.scale = (s, s, 1)
    scene.render.filepath = os.path.join(HERE, 'T_SignText_%s.png' % key)
    bpy.ops.render.render(write_still=True)
    print('rendered', key, text, 'scale', round(s, 2))
