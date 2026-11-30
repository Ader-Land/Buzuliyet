"""Preview renders of the first-person arms from the game camera (runs inside Blender after fp_arms.py).
PREVIEW_DIR, PITCH (degrees down) and COMBOS can be overridden in the exec globals; FRAME picks an animation frame."""
import bpy, math, os

sc = bpy.data.scenes['BuzFPArms']
OUTDIR = globals().get('PREVIEW_DIR', r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Characters\Arms\Preview")
os.makedirs(OUTDIR, exist_ok=True)
PITCH = globals().get('PITCH', 32.0)
COMBOS = globals().get('COMBOS', (('sweater_bare', ('SK_FPArms_Sweater', 'SK_FPHands_Bare')),
                                  ('coat_glove', ('SK_FPArms_Coat', 'SK_FPHands_Glove'))))
TAG = globals().get('TAG', '')
FRAME = globals().get('FRAME', None)

cam_data = bpy.data.cameras.get('FPCam') or bpy.data.cameras.new('FPCam')
cam_data.angle = math.radians(90)          # the game camera's horizontal FOV
cam_data.clip_start, cam_data.clip_end = 1.0, 5000.0
cam = sc.objects.get('FPCam') or bpy.data.objects.new('FPCam', cam_data)
if cam.name not in sc.collection.objects:
    sc.collection.objects.link(cam)
cam.location = (0, 0, 0)
cam.rotation_euler = (math.radians(90 - PITCH), 0, math.radians(-90))   # looks along +X, pitched down
sc.camera = cam
sun = sc.objects.get('FPSun') or bpy.data.objects.new('FPSun', bpy.data.lights.get('FPSun') or bpy.data.lights.new('FPSun', 'SUN'))
if sun.name not in sc.collection.objects:
    sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(40), math.radians(20), math.radians(30))
if sc.world is None:
    sc.world = bpy.data.worlds.new('FPWorld')
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (0.35, 0.4, 0.45, 1)
engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in engines else engines[0]
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1600, 900, 60
if FRAME is not None:
    sc.frame_set(FRAME)
ALL = ('SK_FPArms_Sweater', 'SK_FPHands_Bare', 'SK_FPArms_Coat', 'SK_FPHands_Glove')
for tag, show in COMBOS:
    for n in ALL:
        o = sc.objects.get(n)
        if o:
            o.hide_render = n not in show
    sc.render.filepath = os.path.join(OUTDIR, 'fp_%s%s.png' % (tag, TAG))
    bpy.ops.render.render(write_still=True, scene=sc.name)
print('preview written to', OUTDIR)
