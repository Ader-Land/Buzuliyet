"""Builds /Game/Buzuliyet/Maps/L_Town from layout_final.json (run inside the Unreal editor via Monolith run_python).
Idempotent: clears the level first. UE frame: cm, +X east, +Y south."""
import unreal, json, math, os, struct, array

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))
HM = json.load(open(os.path.join(HERE, 'Terrain', 'height_meta.json')))
HEIGHT = array.array('f')
with open(os.path.join(HERE, 'Terrain', 'height.bin'), 'rb') as f:
    HEIGHT.frombytes(f.read())


def terrain_z(x, y):
    """Bilinear terrain height in metres at UE metre coordinates."""
    fx = (x - HM['x0']) / HM['cell']
    fy = (y - HM['y0']) / HM['cell']
    ix = max(0, min(int(math.floor(fx)), HM['nx'] - 2))
    iy = max(0, min(int(math.floor(fy)), HM['ny'] - 2))
    tx, ty = fx - ix, fy - iy
    n = HM['nx']
    a, b = HEIGHT[iy * n + ix], HEIGHT[iy * n + ix + 1]
    c, d = HEIGHT[(iy + 1) * n + ix], HEIGHT[(iy + 1) * n + ix + 1]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty


les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MAP = '/Game/Buzuliyet/Maps/L_Town'
if unreal.EditorAssetLibrary.does_asset_exist(MAP):
    les.load_level(MAP)
else:
    les.new_level(MAP)
for a in list(eas.get_all_level_actors()):
    eas.destroy_actor(a)

V = unreal.Vector
M = 100.0
MD = '/Game/Buzuliyet/Environment/Materials/'
BP = '/Game/Buzuliyet/Environment/Buildings/'
_mi = {}


def mi(name):
    if name not in _mi:
        _mi[name] = unreal.load_asset(MD + name)
    return _mi[name]


def spawn_mesh(asset, x, y, z, yaw=0.0, folder=None, label=None, scale=None):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    a.static_mesh_component.set_static_mesh(asset)
    if scale:
        a.set_actor_scale3d(V(*scale))
    if folder:
        a.set_folder_path(folder)
    if label:
        a.set_actor_label(label)
    return a


# ------------------------------------------------------------------ terrain and creek ice
ter = spawn_mesh(unreal.load_asset('/Game/Buzuliyet/Environment/Terrain/SM_Terrain_Town'), 0, 0, 0, folder='Town/Terrain', label='Terrain')
ice = spawn_mesh(unreal.load_asset('/Game/Buzuliyet/Environment/Terrain/SM_Creek_Ice'), 0, 0, 0, folder='Town/Terrain', label='CreekIce')
far = spawn_mesh(unreal.load_asset('/Game/Buzuliyet/Environment/Terrain/SM_Terrain_Far'), 0, 0, 0, folder='Town/Terrain', label='TerrainFar')
far.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)

# ------------------------------------------------------------------ buildings
indoor_cls = unreal.load_class(None, '/Script/Buzuliyet.BuzIndoorVolume')
count = {}
for b in L['buildings']:
    name = b['type']
    asset = unreal.load_asset(BP + name)
    tag = b['tag'] if b['hero'] else name.replace('SM_B_', '')
    count[tag] = count.get(tag, 0) + 1
    label = tag if b['hero'] else '%s_%02d' % (tag, count[tag])
    folder = 'Town/' + (b['tag'] if b['hero'] else 'Houses')
    a = spawn_mesh(asset, b['x'] * M, b['y'] * M, b['z'] * M, b['yaw'], folder, label)
    comp = a.static_mesh_component
    for i, s in enumerate(list(asset.static_materials)):
        sn = str(s.material_slot_name)
        if sn == 'Plaster' and not name.startswith('SM_B_Hospital'):
            comp.set_material(i, mi('MI_S_Plaster' + b['tint']))
        elif sn == 'Roof':
            comp.set_material(i, mi('MI_S_RoofMetal' + b['roof']))
    meta = META[name]
    if 'Shed' not in name:
        floors = meta.get('floors', 1)
        h = floors * 3.1
        v = eas.spawn_actor_from_class(indoor_cls, V(b['x'] * M, b['y'] * M, (b['z'] + h / 2) * M), unreal.Rotator(roll=0, pitch=0, yaw=b['yaw']))
        v.get_component_by_class(unreal.BoxComponent).set_editor_property('box_extent', V((meta['W'] / 2 - 0.4) * M, (meta['D'] / 2 - 0.4) * M, h / 2 * M))
        v.set_actor_label(label + '_Indoor')
        v.set_folder_path(folder)

# player start inside Araz's house
araz = next(b for b in L['buildings'] if b['tag'] == 'ArazHouse')
fx, fy = -math.sin(math.radians(araz['yaw'])), math.cos(math.radians(araz['yaw']))
ps = eas.spawn_actor_from_class(unreal.PlayerStart, V((araz['x'] - fx * 0.5) * M, (araz['y'] - fy * 0.5) * M, (araz['z'] + 1.0) * M),
                                unreal.Rotator(roll=0, pitch=0, yaw=araz['yaw'] + 90))
ps.set_folder_path('Town/ArazHouse')

# ------------------------------------------------------------------ light, sky, weather (Phase 2 presentation)
sun = eas.spawn_actor_from_class(unreal.DirectionalLight, V(0, 0, 80000))
sun.set_actor_label('Sun')
sc = sun.get_component_by_class(unreal.DirectionalLightComponent)
sc.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
sc.set_editor_property('atmosphere_sun_light', True)
sc.set_editor_property('atmosphere_sun_light_index', 0)
moon = eas.spawn_actor_from_class(unreal.DirectionalLight, V(0, 0, 85000))
moon.set_actor_label('Moon')
mc = moon.get_component_by_class(unreal.DirectionalLightComponent)
mc.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
mc.set_editor_property('atmosphere_sun_light', True)
mc.set_editor_property('atmosphere_sun_light_index', 1)
sky = eas.spawn_actor_from_class(unreal.SkyLight, V(0, 0, 90000))
sky.set_actor_label('SkyLight')
kc = sky.get_component_by_class(unreal.SkyLightComponent)
kc.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
kc.set_editor_property('real_time_capture', True)
eas.spawn_actor_from_class(unreal.SkyAtmosphere, V(0, 0, 0)).set_actor_label('SkyAtmosphere')
cloud = eas.spawn_actor_from_class(unreal.VolumetricCloud, V(0, 0, 0))
cloud.set_actor_label('VolumetricCloud')
cloud.get_component_by_class(unreal.VolumetricCloudComponent).set_editor_property('material', unreal.load_asset('/Engine/EngineSky/VolumetricClouds/m_SimpleVolumetricCloud_Inst'))
fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, V(0, 0, 0))
fog.set_actor_label('HeightFog')
wa = eas.spawn_actor_from_class(unreal.load_class(None, '/Script/Buzuliyet.BuzWeatherActor'), V(0, 0, 0))
wa.set_actor_label('WeatherActor')
wa.set_editor_property('sun_light', sun)
wa.set_editor_property('moon_light', moon)
wa.set_editor_property('sky_light', sky)
wa.set_editor_property('height_fog', fog)
wa.set_editor_property('clouds', cloud)
# snow volume (Source_Art/Weather/snow_volume.py + make_snow_material.py); the old NS_Snow emitter is gone
wa.set_editor_property('snow_mesh', unreal.load_asset('/Game/Buzuliyet/Weather/SM_SnowVolume'))
wa.set_editor_property('snow_material', unreal.load_asset('/Game/Buzuliyet/Weather/M_Snowfall'))
for a in (sun, moon, sky, cloud, fog, wa):
    a.set_folder_path('Town/Weather')
ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, V(0, 0, 0))
ppv.set_actor_label('PostProcess')
ppv.set_editor_property('unbound', True)
s = ppv.get_editor_property('settings')
for flag, prop, val in (('override_auto_exposure_min_brightness', 'auto_exposure_min_brightness', 0.7),
                        ('override_auto_exposure_max_brightness', 'auto_exposure_max_brightness', 3.0),
                        ('override_auto_exposure_bias', 'auto_exposure_bias', -0.2)):
    s.set_editor_property(flag, True)
    s.set_editor_property(prop, val)
ppv.set_editor_property('settings', s)
ppv.set_folder_path('Town/Weather')

# ------------------------------------------------------------------ ice barriers
barrier_cls = unreal.load_class(None, '/Script/Buzuliyet.BuzIceBarrier')
bx, by = 239.0, 25.0
bz = terrain_z(bx, by)
bar = eas.spawn_actor_from_class(barrier_cls, V(bx * M, by * M, (bz + 1.5) * M), unreal.Rotator(roll=0, pitch=0, yaw=0))
bar.set_actor_scale3d(V(9, 3, 3))
bar.set_actor_label('IceBarrier_WorkshopRoad')
bar.set_folder_path('Town/Barriers')
cube = unreal.load_asset('/Engine/BasicShapes/Cube')
wz = terrain_z(250.0, 497.0)
wall = spawn_mesh(cube, 250 * M, 497 * M, (wz + 8) * M, 0, 'Town/Barriers', 'IceWall_Exit', scale=(90, 6, 16))

les.save_current_level()
print('town placed:', len(eas.get_all_level_actors()), 'actors; buildings', len(L['buildings']))
