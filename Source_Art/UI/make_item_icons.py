"""Renders inventory icons straight from our own item models: white flat silhouette on transparent, 256 px (runs in headless Blender).
Writes Icons/png/T_Icon_<Name>.png (same place and format as make_icons.py; import_icons.py brings them into Unreal). No third-party art.
Run: blender.exe -b --factory-startup --python make_item_icons.py -- Crowbar:35 Jack:0   (Name:tilt[:xrot] in degrees; tilt about the view axis, xrot about X before it)"""
import bpy, sys, os, math
from mathutils import Vector

ROOT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art"
FBX = os.path.join(ROOT, 'Environment', 'Items', 'FBX')
OUT = os.path.join(ROOT, 'UI', 'Icons', 'png')
os.makedirs(OUT, exist_ok=True)
SIZE = 256
args = sys.argv[sys.argv.index('--') + 1:]

for spec in args:
    name, _, rest = spec.partition(':')
    tilt_s, _, xrot_s = rest.partition(':')
    tilt, xrot = float(tilt_s or 0), float(xrot_s or 0)      # xrot: turn the model about X first (to show a flat top, e.g. the pickaxe head)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    ids = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
    sc.render.engine = 'BLENDER_WORKBENCH' if 'BLENDER_WORKBENCH' in ids else ids[0]
    sc.render.resolution_x = sc.render.resolution_y = SIZE
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.view_settings.view_transform = 'Standard'
    sh = sc.display.shading
    sh.light = 'FLAT'
    sh.color_type = 'SINGLE'
    sh.single_color = (1, 1, 1)
    sc.display.render_aa = '16'
    bpy.ops.import_scene.fbx(filepath=os.path.join(FBX, 'SM_Item_%s.fbx' % name))
    objs = [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('UCX')]
    for o in bpy.data.objects:
        if o.name.startswith('UCX'):
            bpy.data.objects.remove(o, do_unlink=True)
    # view from -Y (the X-Z plane faces the camera), tilted about Y so long items fill the square
    for o in objs:
        o.rotation_euler = (math.radians(xrot), math.radians(-tilt), 0)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    xs, zs = [p.x for p in pts], [p.z for p in pts]
    cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2
    span = max(max(xs) - min(xs), max(zs) - min(zs)) * 1.22
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = span
    cam.location = (cx, -5.0, cz)
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.render.filepath = os.path.join(OUT, 'T_Icon_%s.png' % name)
    bpy.ops.render.render(write_still=True)
    print('icon', name)
