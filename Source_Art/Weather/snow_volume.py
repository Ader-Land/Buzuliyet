"""SM_SnowVolume (runs inside Blender): 12 000 tiny cards scattered through a 1 m cube centred on the origin.
The mesh is only a seed list for M_Snowfall: the material reads each card's position as a seed, scales it to the
snow box, moves it (fall + drift), wraps it around the camera and turns it to face the camera. UV0 holds the card
corner (0-1), UV1 two random numbers per card (size / density cut-off and sway phase).
Cards are 1 cm (not zero) so the importer does not throw them away as degenerate."""
import bpy, bmesh, os, random

OUT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Weather\FBX"
os.makedirs(OUT, exist_ok=True)
N = 12000
H = 0.005
R = random.Random(11)

sc = bpy.data.scenes.get('BuzSnow') or bpy.data.scenes.new('BuzSnow')
if bpy.context.window:          # live Blender; headless (-b) runs have no window
    bpy.context.window.scene = sc
else:
    sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'
sc.unit_settings.scale_length = 1.0
for o in list(sc.collection.objects):
    bpy.data.objects.remove(o, do_unlink=True)

bm = bmesh.new()
uv0 = bm.loops.layers.uv.new('UVMap')
uv1 = bm.loops.layers.uv.new('UVRand')
corners = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
for _ in range(N):
    cx, cy, cz = R.uniform(-0.5, 0.5), R.uniform(-0.5, 0.5), R.uniform(-0.5, 0.5)
    vs = [bm.verts.new((cx + (u - 0.5) * 2 * H, cy, cz + (v - 0.5) * 2 * H)) for (u, v) in corners]
    f = bm.faces.new(vs)
    a, b = R.random(), R.random()
    for loop, (u, v) in zip(f.loops, corners):
        loop[uv0].uv = (u, v)
        loop[uv1].uv = (a, b)
me = bpy.data.meshes.new('SM_SnowVolume')
bm.to_mesh(me)
bm.free()
ob = bpy.data.objects.new('SM_SnowVolume', me)
sc.collection.objects.link(ob)
bpy.ops.object.select_all(action='DESELECT')
ob.select_set(True)
bpy.context.view_layer.objects.active = ob
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, 'SM_SnowVolume.fbx'), use_selection=True, apply_scale_options='FBX_SCALE_ALL',
                         object_types={'MESH'}, mesh_smooth_type='FACE', add_leaf_bones=False)
print('snow volume', len(me.polygons), 'cards', [round(d, 3) for d in ob.dimensions])
