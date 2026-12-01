"""Headless preview of exported FBX models (3/4 view, workbench shading with the preview colours of each material slot).
Run: blender.exe -b --factory-startup --python preview_fbx.py -- out.png yaw_deg elevation_deg SM_P_Car_Sedan [more names...]
Models are laid out in a row along Y, each looking along +X (front of the vehicle at +X)."""
import bpy, sys, math, os
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
out, yaw, elev, names = args[0], float(args[1]), float(args[2]), args[3:]
FBX = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Props\FBX"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'MATERIAL'
sc.display.shading.show_cavity = False
sc.render.resolution_x, sc.render.resolution_y = 1500, 750
sc.world = bpy.data.worlds.new('w')
sc.world.color = (0.55, 0.6, 0.66)
# the ground
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
gp = bpy.context.object
gm = bpy.data.materials.new('g')
gm.diffuse_color = (0.8, 0.82, 0.85, 1)
gp.data.materials.append(gm)
y = 0.0
extent = 0.0
for n in names:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=(os.path.join(os.path.dirname(FBX), '..', 'Items', 'FBX', n[6:] + '.fbx') if n.startswith('items/') else os.path.join(FBX, n + '.fbx')))
    new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH' and not o.name.startswith('UCX')]
    for o in bpy.data.objects:
        if o.name.startswith('UCX'):
            o.hide_render = True
            o.hide_viewport = True
    for o in new:
        o.location.y += y
        for m in o.data.materials:
            if m and m.use_nodes:
                b = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
                if b:
                    m.diffuse_color = b.inputs['Base Color'].default_value
    from mathutils import Vector as _V
    minz = min((o.matrix_world @ _V(c)).z for o in new for c in o.bound_box)
    for o in new:
        o.location.z -= minz
    dim = max(max(o.dimensions) for o in new)
    tall = max(tall, max(o.dimensions.z for o in new)) if 'tall' in globals() else max(o.dimensions.z for o in new)
    y += dim * 1.0
    extent = max(extent, dim)
cx, cy = 0.0, (y - extent) / 2
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 50
d = max(extent * 2.2, (y) * 1.15, 1.0)
a, e = math.radians(yaw), math.radians(elev)
zt = max(0.3, tall * 0.5)
cam.location = Vector((cx + math.cos(a) * math.cos(e) * d, cy + math.sin(a) * math.cos(e) * d, math.sin(e) * d + zt))
cam.rotation_euler = (Vector((cx, cy, zt)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('rendered', out)
