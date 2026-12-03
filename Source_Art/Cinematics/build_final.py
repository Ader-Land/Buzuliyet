"""Phase 8.E (editor, idempotent): the finale LS_FinalDrive + DA_Cine_FinalDrive (~68 s), started by ABuzVehicleRepair once the player has cranked
the engine. The tractor (body + ice-breaker blade, Araz in his coat at the wheel) leaves the workshop, drives the exit road, rams the ice wall
(IceWall_Exit is hidden at the impact, 24 ice chunks fly and settle), the pass opens (cue: flag ExitOpen -> broadcast 6 and the final music by the
existing hooks), the camera rises over the rim: snow-covered ranges to the horizon and one warm light on the pass ahead (decision 2026-12-03:
mountain ranges, no plain), Araz from behind looking at it, his last line, black. The workshop tractor is hidden for the whole film.
Run with FRESH = True in a newly started editor to drop templates of earlier runs (see build_opening.py), then setup_director.py."""
import math, random, re
import unreal

FPS = 30
CINE = '/Game/Buzuliyet/Cinematics'
FIG = '/Game/Buzuliyet/Characters/Figures/'
TRACTOR = '/Game/Buzuliyet/Environment/Props/SM_P_Tractor_Body'   # the film's tractor: body and wheels apart, so the wheels turn
WHEEL_F = '/Game/Buzuliyet/Environment/Props/SM_P_Tractor_WheelFront'
WHEEL_R = '/Game/Buzuliyet/Environment/Props/SM_P_Tractor_WheelRear'
# (mesh, x, |y|, radius) in the tractor's frame, cm (vehicles_kit.py TRACTOR_FRONT / TRACTOR_REAR)
WHEELS = [(WHEEL_F, 115.0, 72.0, 45.0), (WHEEL_R, -115.0, 76.0, 80.0)]
BLADE = '/Game/Buzuliyet/Environment/Items/SM_Item_IceBlade'
CUBE = '/Engine/BasicShapes/Cube'
SPHERE = '/Engine/BasicShapes/Sphere'
ICE = '/Game/Buzuliyet/Environment/M_Ice'
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
V = unreal.Vector
LIN = unreal.MovieSceneKeyInterpolation.LINEAR
AUTO = unreal.MovieSceneKeyInterpolation.AUTO
R = random.Random(8)

TEMPLATE = re.compile(r'^(FCam_|FTractor_|FBlade_|FDriver_|FChunk_|FLight_|FBeacon|FDoor_|FWheel_)')
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()) in ('None', '') and TEMPLATE.match(a.get_actor_label()):
        eas.destroy_actor(a)
actors = eas.get_all_level_actors()
terrain_only = [a for a in actors if a.get_actor_label() != 'Terrain']
weather = [a for a in actors if isinstance(a, unreal.BuzWeatherActor)][0]
wall = [a for a in actors if a.get_actor_label() == 'IceWall_Exit'][0]
workshop_tractor = [a for a in actors if a.get_actor_label() == 'Workshop_Tractor'][0]


def ground(x, y):
    hit = unreal.SystemLibrary.line_trace_single(world, V(x, y, 20000), V(x, y, -20000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False,
                                                 terrain_only, unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple()
    return t[4].z if t[0] else 0.0


def look(frm, to):
    d = to - frm
    return math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))), math.degrees(math.atan2(d.y, d.x))


def F(sec):
    return unreal.FrameNumber(int(round(sec * FPS)))


# ---- the warm light material (unlit, glowing)
MAT = '%s/M_FarLight' % CINE
if not lib.does_asset_exist(MAT):
    m = tools.create_asset('M_FarLight', CINE, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property('constant', unreal.LinearColor(1.0, 0.62, 0.3, 1.0))
    k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    k.set_editor_property('r', 60.0)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 50)
    mel.connect_material_expressions(c, '', mul, 'A')
    mel.connect_material_expressions(k, '', mul, 'B')
    mel.connect_material_property(mul, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    lib.save_asset(MAT)

# ---- sequence (emptied on re-runs; FRESH deletes it first, see build_opening.py)
SEQ_PATH = '%s/LS_FinalDrive' % CINE
DA_PATH = '%s/DA_Cine_FinalDrive' % CINE
if globals().get('FRESH') and lib.does_asset_exist(SEQ_PATH):
    if lib.does_asset_exist(DA_PATH):
        d0 = unreal.load_asset(DA_PATH)
        d0.set_editor_property('sequence', None)
        lib.save_asset(DA_PATH)
    unreal.SystemLibrary.collect_garbage()
    print('fresh delete', lib.delete_asset(SEQ_PATH))
if lib.does_asset_exist(SEQ_PATH):
    seq = unreal.load_asset(SEQ_PATH)
    for b in list(seq.get_bindings()):
        b.remove()
    for t in list(seq.get_tracks()):
        seq.remove_track(t)
else:
    seq = tools.create_asset('LS_FinalDrive', CINE, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
seq.set_display_rate(unreal.FrameRate(FPS, 1))
T = 68.0
seq.set_playback_start_seconds(0.0)
seq.set_playback_end_seconds(T)
cut_track = seq.add_track(unreal.MovieSceneCameraCutTrack)
temp = []


def spawned(tmp, name, start, end):
    b = seq.add_spawnable_from_instance(tmp)
    b.set_display_name(name)
    temp.append(tmp)
    for tr in b.find_tracks_by_type(unreal.MovieSceneSpawnTrack):
        for s in tr.get_sections():
            s.set_range_seconds(0, T)
            ch = s.get_all_channels()[0]
            ch.add_key(F(0), False)
            ch.add_key(F(start), True)
            ch.add_key(F(end), False)
    return b


def keys_track(b, keys, interp=LIN, scale=(1.0, 1.0, 1.0)):
    """keys: [(sec, (x, y, z), (roll, pitch, yaw))] or with a 4th element: per-key scale."""
    tr = b.add_track(unreal.MovieScene3DTransformTrack)
    s = tr.add_section()
    s.set_range_seconds(0, T)
    ch = s.get_all_channels()
    for k in keys:
        t, p, r = k[0], k[1], k[2]
        sc = k[3] if len(k) > 3 else scale
        for i, v in enumerate((p[0], p[1], p[2], r[0], r[1], r[2], sc[0], sc[1], sc[2])):
            ch[i].add_key(F(t), v, interpolation=interp)


def camera(name, start, end, path, focal=35.0, interp=LIN):
    tmp = eas.spawn_actor_from_class(unreal.CineCameraActor, V(0, 0, 0))
    cc = tmp.get_cine_camera_component()
    cc.set_editor_property('current_focal_length', focal)
    fs = cc.get_editor_property('focus_settings')
    fs.set_editor_property('focus_method', unreal.CameraFocusMethod.DISABLE)
    cc.set_editor_property('focus_settings', fs)
    tmp.set_actor_label(name)
    b = spawned(tmp, name, start, end)
    keys = []
    for t, frm, to in path:
        pitch, yaw = look(frm, to)
        keys.append((t, (frm.x, frm.y, frm.z), (0.0, pitch, yaw)))
    keys_track(b, keys, interp)
    s = cut_track.add_section()
    s.set_range_seconds(start, end)
    s.set_camera_binding_id(seq.get_binding_id(b))


def mesh_actor(name, mesh, start, end, keys, mat=None, interp=LIN, scale=(1.0, 1.0, 1.0), shadow=True):
    tmp = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(0, 0, 0))
    smc = tmp.static_mesh_component
    smc.set_static_mesh(unreal.load_asset(mesh))
    smc.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
    smc.set_editor_property('cast_shadow', shadow)
    if mat:
        smc.set_material(0, unreal.load_asset(mat))
    tmp.set_actor_label(name)
    b = spawned(tmp, name, start, end)
    keys_track(b, keys, interp, scale)
    return b


def tractor(tag, start, end, path, driver=True):
    """path: [(sec, x, y, yaw)] on the ground. The blade and the driver follow the body with their offsets in the tractor's frame."""
    body, blade, drv = [], [], []
    for t, x, y, yaw in path:
        z = ground(x, y)
        c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        body.append((t, (x, y, z), (0.0, 0.0, yaw)))
        bx, by = x + c * 215.0, y + s_ * 215.0
        blade.append((t, (bx, by, z + 38.0), (0.0, -78.0, yaw + 180.0)))
        dx, dy = x - c * 70.0, y - s_ * 70.0
        drv.append((t, (dx, dy, z + 62.0), (0.0, 0.0, yaw)))
    mesh_actor('FTractor_' + tag, TRACTOR, start, end, body)
    mesh_actor('FBlade_' + tag, BLADE, start, end, blade)
    # the wheels roll with the distance driven: angle = distance / radius. The wheel mesh's outer face is the tractor's left (-Y);
    # the right wheels are the same mesh turned 180 degrees, so their spin has the opposite sign
    dist = [0.0]
    for (t0, x0, y0, _), (t1, x1, y1, _) in zip(path[:-1], path[1:]):
        dist.append(dist[-1] + math.hypot(x1 - x0, y1 - y0))
    for mesh, wx, wy, r in WHEELS:
        for side in (-1, 1):
            keys = []
            for (t, x, y, yaw), d in zip(path, dist):
                c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
                ly = side * wy
                spin = math.degrees(d / r)
                keys.append((t, (x + c * wx - s_ * ly, y + s_ * wx + c * ly, ground(x, y) + r),
                             (0.0, -spin if side < 0 else spin, yaw if side < 0 else yaw + 180.0)))
            mesh_actor('FWheel_%s_%s%s' % (tag, 'F' if mesh == WHEEL_F else 'R', 'L' if side < 0 else 'R'), mesh, start, end, keys)
    if driver:
        tmp = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, V(0, 0, 0))
        tmp.skeletal_mesh_component.set_skeletal_mesh_asset(unreal.load_asset(FIG + 'SK_Fig_ArazWinter'))
        tmp.set_actor_label('FDriver_' + tag)
        b = spawned(tmp, 'FDriver_' + tag, start, end)
        keys_track(b, drv)
        at = b.add_track(unreal.MovieSceneSkeletalAnimationTrack)
        sec = at.add_section()
        sec.set_range_seconds(start, end)
        prm = sec.get_editor_property('params')
        prm.set_editor_property('animation', unreal.load_asset(FIG + 'A_Fig_Sit'))
        sec.set_editor_property('params', prm)


def light(name, start, end, pos, intensity, rgb, radius):
    tmp = eas.spawn_actor_from_class(unreal.PointLight, V(*pos))
    lc = tmp.point_light_component
    lc.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
    lc.set_editor_property('intensity', intensity)
    lc.set_editor_property('light_color', unreal.Color(r=int(rgb[0] * 255), g=int(rgb[1] * 255), b=int(rgb[2] * 255), a=255))
    lc.set_editor_property('attenuation_radius', radius)
    lc.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
    tmp.set_actor_label(name)
    b = spawned(tmp, name, start, end)
    keys_track(b, [(0, pos, (0, 0, 0))])


def hide_track(actor, keys):
    """keys: [(sec, hidden)] on a level actor (bHiddenInGame)."""
    b = seq.add_possessable(actor)
    tr = b.add_track(unreal.MovieSceneVisibilityTrack)
    tr.set_property_name_and_path('bHiddenInGame', 'bHiddenInGame')
    s = tr.add_section()
    s.set_range_seconds(0, T)
    ch = s.get_all_channels()[0]
    # the visibility track keys "visible", the inverse of the property it drives
    for t, hidden in keys:
        ch.add_key(F(t), not hidden)


def road_point(y_target):
    """x on the exit road (layout to_exit, metres x 100) at a given y, by linear interpolation of its polyline."""
    pts = [(294, 172), (296, 210), (288, 252), (277, 290), (267, 330), (258, 370), (253, 410), (250, 453), (250, 620)]
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        if y0 * 100 <= y_target <= y1 * 100:
            a = (y_target - y0 * 100) / ((y1 - y0) * 100)
            return (x0 + (x1 - x0) * a) * 100
    return pts[-1][0] * 100


def road_path(t0, t1, y0, y1, n=6, dx=0.0):
    """dx moves the line off the road centre: abandoned cars stand on the road (Props_* instances), the tractor passes them."""
    out = []
    for i in range(n + 1):
        a = i / n
        y = y0 + (y1 - y0) * a
        x = road_point(y) + dx
        yn = y + 50
        yaw = math.degrees(math.atan2(yn - y, road_point(yn) + dx - x))
        out.append((t0 + (t1 - t0) * a, x, y, yaw))
    return out


# ================================================================== shots
FLOOR = -519.74
# 1. out of the workshop (0-8): the nose comes through the open garage door, headed west
# the garage door rolls up first (a film copy of its panel; the level's door is hidden through the film, open or shut), then the tractor drives out
door = [a for a in actors if a.get_actor_label() == 'Workshop_GarageDoor_Main'][0]
dl = door.get_actor_location()
DOOR_UP = 330.0  # ABuzGarageDoor.LiftHeight
mesh_actor('FDoor_Garage', '/Game/Buzuliyet/Environment/Props/SM_P_GarageDoor', 0, 8.2,
           [(0.0, (dl.x, dl.y, dl.z), (0, 0, 180)), (0.6, (dl.x, dl.y, dl.z), (0, 0, 180)), (3.8, (dl.x, dl.y, dl.z + DOOR_UP), (0, 0, 180)),
            (8.2, (dl.x, dl.y, dl.z + DOOR_UP), (0, 0, 180))])
hide_track(door, [(0, True), (T, True)])
tractor('1', 0, 8.2, [(0, 30790, 18060, 180), (4.0, 30790, 18060, 180), (8.2, 29500, 18060, 180)])
camera('FCam_1_Garage', 0, 8, [(0, V(29150, 17600, FLOOR + 175), V(30215, 18050, FLOOR + 130)), (8, V(29200, 17640, FLOOR + 170), V(29750, 18060, FLOOR + 110))], 28)

# 2. down the exit road (8-16), seen from the side
p2 = road_path(7.8, 16.2, 20500, 24500, dx=120)
tractor('2', 7.8, 16.2, p2)
z2 = ground(road_point(22500), 22500)
camera('FCam_2_Road', 8, 16, [(8, V(road_point(20700) - 750, 20700, z2 + 150), V(road_point(20700), 20900, z2 + 110)),
                              (16, V(road_point(24300) - 750, 24300, z2 + 130), V(road_point(24300), 24700, z2 + 100))], 30)

# 3. the wall ahead (16-24), from behind the tractor
# the convoy of abandoned cars fills the road from y 39500 to 46900 (x 24700-25400): the tractor passes east of it at x 25650
EAST = 25650
p3 = [(15.8, EAST, 41000, 90), (24.2, EAST, 45300, 90)]
tractor('3', 15.8, 24.2, p3)
z3 = ground(25000, 43000)
camera('FCam_3_Approach', 16, 24, [(16, V(EAST + 60, 39700, z3 + 380), V(25000, 49700, -900)),
                                   (24, V(EAST + 60, 44000, z3 + 330), V(25000, 49700, -950))], 32)

# 4. the impact (24-34): past the convoy it swings to the middle of the wall; the blade reaches the wall face (y 49100) at 27.0
tractor('4', 23.8, T, [(23.8, EAST, 45400, 90), (25.2, EAST, 47050, 92), (26.2, 25300, 48000, 112), (27.0, 25030, 48840, 96),
                          (29.0, 25000, 49650, 90), (34.2, 25000, 50300, 90)])
hide_track(wall, [(0, False), (26.98, False), (27.0, True), (T, True)])
zw = ground(25000, 49700)
n = 0
for ix in range(4):
    for iy in range(2):
        for iz in range(3):
            cx = 24250 + ix * 500 + R.uniform(-60, 60)
            cy = 49400 + iy * 600
            cz = zw + 230 + iz * 466
            # thrown forward through the opening (cliff rocks hide the wall's sides, blocks flung sideways vanish in them), fanning out a little
            side = -1.0 if (cx < 25000 or (abs(cx - 25000) < 300 and R.random() < 0.5)) else 1.0
            dx = side * R.uniform(0.1, 0.45)
            dy = R.uniform(1.0, 1.8) + (0.4 if iy else 0.0)
            spd = R.uniform(600, 950)
            # the blocks start as one wall (they fill its volume) and crumble while they fly
            full = (5.2, 6.2, 4.8)
            mid = tuple(v * R.uniform(0.6, 0.75) for v in full)
            rest = tuple(v * R.uniform(0.35, 0.5) for v in full)
            # they come to rest beyond the tractor's stop (y 50300)
            ex, ey = cx + dx * spd * 1.6, max(cy + dy * spd * 1.6, 51000 + R.uniform(0, 600))
            rest_z = ground(ex, ey) + rest[2] * 50 * 0.6
            rr = (R.uniform(-120, 120), R.uniform(-90, 90), R.uniform(-60, 60))
            keys = [(26.99, (cx, cy, cz), (0, 0, 0), full), (27.0, (cx, cy, cz), (0, 0, 0), full),
                    (27.6, (cx + (ex - cx) * 0.38, cy + (ey - cy) * 0.38, cz + 120), (rr[0] * 0.3, rr[1] * 0.3, rr[2] * 0.3), mid),
                    (28.6, (cx + (ex - cx) * 0.88, cy + (ey - cy) * 0.88, max(rest_z, cz - 500)), (rr[0] * 0.8, rr[1] * 0.8, rr[2] * 0.8), rest),
                    (30.0, (ex, ey, rest_z), rr, rest), (T, (ex, ey, rest_z), rr, rest)]
            mesh_actor('FChunk_%02d' % n, CUBE, 26.9, T, keys, mat=ICE, interp=AUTO)
            n += 1
# inside the corridor, west of the line (the cliff walls are collision-free rocks from x ~24000 and ~26400 near the wall)
camera('FCam_4_Impact', 24, 34, [(24, V(24250, 47300, zw + 300), V(25300, 49300, zw + 380)), (34, V(24280, 47450, zw + 290), V(25100, 49900, zw + 330))], 20)

# 5. the pass is open (34-40): low behind the tractor, looking down the corridor
camera('FCam_5_Open', 34, 40, [(34, V(25060, 49500, zw + 420), V(25000, 62000, zw - 250)), (40, V(25050, 49700, zw + 430), V(25000, 62000, zw - 230))], 26)

# the light ahead: on the crest of the pass, where the rescuers will come from (one warm point, glowing)
crest = ground(25000, 74800)
BEACON = (25000, 74800, crest + 500)
mesh_actor('FBeacon', SPHERE, 33.9, T, [(33.9, BEACON, (0, 0, 0), (2.2, 2.2, 2.2))], mat=MAT, shadow=False)
light('FLight_Beacon', 33.9, T, BEACON, 40000.0, (1.0, 0.62, 0.3), 9000.0)

# 6. the camera rises over the rim (40-54): snow ranges to the horizon, the light on the pass
camera('FCam_6_Rise', 40, 54, [(40, V(25000, 51800, zw + 250), V(25000, 62000, zw)), (47, V(25000, 57000, 3200), V(25000, 76000, crest)),
                               (54, V(25000, 61000, 9500), V(25000, 200000, -12000))], 24, interp=AUTO)

# 7. Araz from behind, at the wheel, facing the light (54-63)
# (the tractor of shot 4 stays where it stopped, beyond the broken wall, to the end)
# behind the tractor, just above its roof: Araz's back under the canopy low in the frame, the light high on the crest
z7 = ground(25000, 50300)
camera('FCam_7_Araz', 54, 68, [(54, V(24990, 49250, z7 + 300), V(25000, 74800, crest - 1000)), (68, V(24995, 49450, z7 + 295), V(25000, 74800, crest - 950))], 24)

# ---- weather: a grey morning clearing as the pass opens
wb = seq.add_possessable(weather)
for prop, kk in (('SunnyBlend', [(0, 0.0), (T, 0.0)]),
                 ('PresentationHour', [(0, 9.0), (T, 10.0)]),
                 ('PresentationStorm', [(0, 0.35), (27, 0.3), (40, 0.12), (54, 0.05), (T, 0.05)])):
    tr = wb.add_track(unreal.MovieSceneFloatTrack)
    tr.set_property_name_and_path(prop, prop)
    s = tr.add_section()
    s.set_range_seconds(0, T)
    ch = s.get_all_channels()[0]
    for t, v in kk:
        ch.add_key(F(t), v, interpolation=LIN)
hide_track(workshop_tractor, [(0, True), (T, True)])

for a in temp:
    eas.destroy_actor(a)
lib.save_asset(SEQ_PATH)

# ---- cues and the definition
da = unreal.load_asset(DA_PATH) if lib.does_asset_exist(DA_PATH) else \
    tools.create_asset('DA_Cine_FinalDrive', CINE, unreal.BuzCinematicDefinition, unreal.DataAssetFactory())
C = unreal.BuzCinematicCueType
CUES = [(0.0, C.FADE_IN, '', 1.2), (0.7, C.SOUND, 'metal_clunk', 0.7), (1.7, C.SOUND, 'metal_clunk', 0.6), (2.7, C.SOUND, 'metal_clunk', 0.6),
        (3.8, C.SOUND, 'metal_heavy', 0.8), (4.2, C.SOUND, 'metal_heavy', 0.6),
        (27.0, C.SOUND, 'ice_smash', 1.0), (27.05, C.SOUND, 'metal_heavy', 1.0), (27.4, C.SOUND, 'ice_smash', 0.9), (28.1, C.SOUND, 'ice_smash', 0.7),
        (28.8, C.SOUND, 'ice_creak', 0.8),
        (35.0, C.FLAG, 'ExitOpen', 0), (56.0, C.LINE, 'Final_Last', 0), (63.5, C.FADE_OUT, '', 4.0)]
cues = []
for t, ty, name, val in CUES:
    c = unreal.BuzCinematicCue()
    c.set_editor_property('time', t)
    c.set_editor_property('type', ty)
    c.set_editor_property('name', name)
    c.set_editor_property('value', val)
    cues.append(c)
da.set_editor_property('id', 'FinalDrive')
da.set_editor_property('sequence', seq)
da.set_editor_property('cues', cues)
da.set_editor_property('flags_on_finish', ['ExitOpen'])
da.set_editor_property('save_on_finish', False)
da.set_editor_property('holds_wake_up', False)
# the epilogue follows (8.F); until it exists the film ends in the main menu
has_epilogue = lib.does_asset_exist('%s/DA_Cine_Epilogue' % CINE)
da.set_editor_property('next_cinematic', 'Epilogue' if has_epilogue else 'None')
da.set_editor_property('return_to_main_menu', not has_epilogue)
lib.save_asset(DA_PATH)

# the interaction label of the crank
st = unreal.load_asset('/Game/Buzuliyet/UI/ST_UI')
unreal.BuzTextTools.set_string_table_entry(st, 'Interact_StartEngine', 'Çalıştır')
lib.save_loaded_asset(st)
print('final built: %.0f s, %d bindings, %d chunks' % (T, len(seq.get_bindings()), n))
