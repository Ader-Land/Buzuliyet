"""Phase 8.D (editor, idempotent): builds the opening cinematic LS_Opening + DA_Cine_Opening from the shot plan (Docs/Sinematik/Cekim-Plani.md).
Every shot has its own spawned cine camera (camera cut track); figures (SK_Fig_*) are spawned only for their shots and walk with linear keys at
the walk cycle's speed (131 cm/s). The weather actor is possessed: SunnyBlend (1 sunny -> 0 frozen) and PresentationHour carry the sudden cold.
Lines, music and fades are cues of DA_Cine_Opening (the text stays in ST_UI). No face is ever framed: backs, shoulders, hands, far silhouettes.
Twist rule: the family is never seen at Araz's door; the film ends with Araz falling asleep. Re-run after moving buildings; then setup_director.py."""
import math
import unreal

FPS = 30
WALK = 131.3                      # cm/s of A_Fig_Walk (figures_anims.WALK_SPEED)
CINE = '/Game/Buzuliyet/Cinematics'
FIG = '/Game/Buzuliyet/Characters/Figures/'
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
V = unreal.Vector
LIN = unreal.MovieSceneKeyInterpolation.LINEAR
CONST = unreal.MovieSceneKeyInterpolation.CONSTANT

import re
# templates of a run that failed half way stay in the level (outside any folder): remove them first
TEMPLATE = re.compile(r'^(Cam_\d\d_|Araz_|ArazCoat_|Shopkeeper_A|Doctor_A|Mechanic_A|Minibus_A|Crowd_|Warm_|Mehmet_A|Ayse_A|AyseDoor_A|Moon_Bedroom)')
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()) in ('None', '') and TEMPLATE.match(a.get_actor_label()):
        eas.destroy_actor(a)
actors = eas.get_all_level_actors()
terrain = [a for a in actors if a.get_actor_label() == 'Terrain']
not_terrain = [a for a in actors if a.get_actor_label() != 'Terrain']
weather = [a for a in actors if isinstance(a, unreal.BuzWeatherActor)][0]


def ground(x, y):
    hit = unreal.SystemLibrary.line_trace_single(world, V(x, y, 20000), V(x, y, -20000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False,
                                                 not_terrain, unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple()
    return t[4].z if t[0] else 0.0


def look(frm, to):
    d = to - frm
    yaw = math.degrees(math.atan2(d.y, d.x))
    pitch = math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
    return pitch, yaw


def F(sec):
    return unreal.FrameNumber(int(round(sec * FPS)))


# ------------------------------------------------------------------ sequence
# re-runs empty the existing sequence instead of deleting it: deleting a loaded sequence hit an editor ensure and left an
# "Overwrite Existing Object" dialog blocking the game thread
SEQ_PATH = '%s/LS_Opening' % CINE
# FRESH = True (in a newly started editor, before anything loads the sequence) deletes and recreates it: templates of removed bindings
# otherwise pile up inside the asset, and Python has no call to drop them
if globals().get('FRESH') and lib.does_asset_exist(SEQ_PATH):
    DA0 = '%s/DA_Cine_Opening' % CINE
    if lib.does_asset_exist(DA0):
        d0 = unreal.load_asset(DA0)
        d0.set_editor_property('sequence', None)
        lib.save_asset(DA0)
    unreal.SystemLibrary.collect_garbage()
    print('fresh delete', lib.delete_asset(SEQ_PATH))
if lib.does_asset_exist(SEQ_PATH):
    seq = unreal.load_asset(SEQ_PATH)
    for b in list(seq.get_bindings()):
        b.remove()
    for t in list(seq.get_tracks()):
        seq.remove_track(t)
else:
    seq = tools.create_asset('LS_Opening', CINE, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
seq.set_display_rate(unreal.FrameRate(FPS, 1))
cut_track = seq.add_track(unreal.MovieSceneCameraCutTrack)
temp = []


def spawn_range(binding, start, end, total):
    """Spawned only inside [start, end) so a figure of one shot never wanders into another."""
    for tr in binding.find_tracks_by_type(unreal.MovieSceneSpawnTrack):
        for s in tr.get_sections():
            s.set_range_seconds(0, total)
            ch = s.get_all_channels()[0]
            ch.add_key(F(0), False)
            ch.add_key(F(start), True)
            ch.add_key(F(end), False)


def transform_keys(binding, keys, interp=LIN, total=None):
    """keys: [(sec, (x, y, z), (roll, pitch, yaw))]."""
    tr = binding.add_track(unreal.MovieScene3DTransformTrack)
    s = tr.add_section()
    s.set_range_seconds(0, total)
    ch = s.get_all_channels()
    for t, p, r in keys:
        for i, v in enumerate((p[0], p[1], p[2], r[0], r[1], r[2])):
            ch[i].add_key(F(t), v, interpolation=interp)
        for i in (6, 7, 8):
            ch[i].add_key(F(t), 1.0, interpolation=interp)


def camera(name, start, end, path, focal=35.0, total=None):
    """path: [(sec, from, to)] camera position and the point it looks at."""
    tmp = eas.spawn_actor_from_class(unreal.CineCameraActor, V(0, 0, 0))
    cc = tmp.get_cine_camera_component()
    cc.set_editor_property('current_focal_length', focal)
    fs = cc.get_editor_property('focus_settings')
    fs.set_editor_property('focus_method', unreal.CameraFocusMethod.DISABLE)
    cc.set_editor_property('focus_settings', fs)
    tmp.set_actor_label(name)
    b = seq.add_spawnable_from_instance(tmp)
    b.set_display_name(name)
    temp.append(tmp)
    keys = []
    for t, frm, to in path:
        pitch, yaw = look(frm, to)
        keys.append((t, (frm.x, frm.y, frm.z), (0.0, pitch, yaw)))
    transform_keys(b, keys, LIN, total)
    spawn_range(b, start, end, total)
    s = cut_track.add_section()
    s.set_range_seconds(start, end)
    s.set_camera_binding_id(seq.get_binding_id(b))
    return b


def figure(name, mesh, start, end, keys, anims, total, scale=1.0, interp=LIN):
    """keys: [(sec, (x, y, z), yaw) or (sec, (x,y,z), (roll, pitch, yaw))]; anims: [(start, end, anim, rate, offset_sec)]."""
    tmp = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, V(0, 0, 0))
    c = tmp.skeletal_mesh_component
    c.set_skeletal_mesh_asset(unreal.load_asset(FIG + 'SK_Fig_' + mesh))
    c.set_editor_property('cast_shadow', True)
    tmp.set_actor_label(name)
    tmp.set_actor_scale3d(V(scale, scale, scale))
    b = seq.add_spawnable_from_instance(tmp)
    b.set_display_name(name)
    temp.append(tmp)
    tr = b.add_track(unreal.MovieScene3DTransformTrack)
    s = tr.add_section()
    s.set_range_seconds(0, total)
    ch = s.get_all_channels()
    for t, p, r in keys:
        rot = (0.0, 0.0, r) if not isinstance(r, tuple) else r
        for i, v in enumerate((p[0], p[1], p[2], rot[0], rot[1], rot[2])):
            ch[i].add_key(F(t), v, interpolation=interp)
        for i in (6, 7, 8):
            ch[i].add_key(F(t), scale, interpolation=interp)
    at = b.add_track(unreal.MovieSceneSkeletalAnimationTrack)
    for a0, a1, anim, rate, offset in anims:
        sec = at.add_section()
        sec.set_range_seconds(a0, a1)
        prm = sec.get_editor_property('params')
        prm.set_editor_property('animation', unreal.load_asset(FIG + 'A_Fig_' + anim))
        # 5.7: the play rate is a time-warp variant, not a float
        pr = prm.get_editor_property('play_rate')
        pr.set_fixed_play_rate(rate)
        prm.set_editor_property('play_rate', pr)
        if offset:
            prm.set_editor_property('first_loop_start_frame_offset', unreal.FrameNumber(int(offset * 24000)))
        sec.set_editor_property('params', prm)
    spawn_range(b, start, end, total)
    return b


def static_prop(name, mesh, start, end, keys, total):
    tmp = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(0, 0, 0))
    tmp.static_mesh_component.set_static_mesh(unreal.load_asset(mesh))
    tmp.set_actor_label(name)
    b = seq.add_spawnable_from_instance(tmp)
    b.set_display_name(name)
    temp.append(tmp)
    transform_keys(b, [(t, p, (0.0, 0.0, yaw)) for t, p, yaw in keys], LIN, total)
    spawn_range(b, start, end, total)
    return b


def light(name, start, end, pos, intensity, color, radius, total):
    tmp = eas.spawn_actor_from_class(unreal.PointLight, V(*pos))
    lc = tmp.point_light_component
    lc.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
    lc.set_editor_property('intensity', intensity)
    # FColor, keyword arguments (its positional order is b, g, r, a)
    lc.set_editor_property('light_color', unreal.Color(r=int(color.r * 255), g=int(color.g * 255), b=int(color.b * 255), a=255))
    lc.set_editor_property('attenuation_radius', radius)
    lc.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
    tmp.set_actor_label(name)
    b = seq.add_spawnable_from_instance(tmp)
    b.set_display_name(name)
    temp.append(tmp)
    transform_keys(b, [(0, pos, (0, 0, 0))], LIN, total)
    spawn_range(b, start, end, total)


def walk_keys(t0, p0, yaw, seconds, z_of):
    """A straight walk from p0 along yaw for 'seconds' at the cycle speed, ground followed every second."""
    out = []
    dx, dy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    n = max(1, int(math.ceil(seconds)))
    for i in range(n + 1):
        t = min(seconds, i * seconds / n)
        x, y = p0[0] + dx * WALK * t, p0[1] + dy * WALK * t
        out.append((t0 + t, (x, y, z_of(x, y)), yaw))
    return out


# ================================================================== the shot plan
T = 182.0
seq.set_playback_start_seconds(0.0)
seq.set_playback_end_seconds(T)
g = ground

# ---- act 1: the sunny town (morning, "Hayirli sabahlar")
z0 = g(0, 0)
camera('Cam_01_Aerial', 0, 10, [(0, V(-4500, 6500, z0 + 3400), V(0, -600, z0)), (10, V(-2300, 3700, z0 + 1300), V(0, -800, z0 + 100))], 24, T)

ax, ay = 260, -2900
k = walk_keys(9.5, (ax, ay), -90, 8.0, g)
figure('Araz_A1', 'Araz', 9.5, 17.5, k, [(9.5, 17.5, 'Walk', 1.0, 0)], T)
camera('Cam_02_Follow', 10, 17, [(10, V(ax + 150, ay - WALK * 0.5 + 520, g(ax, ay) + 230), V(ax, ay - WALK * 0.5 - 600, g(ax, ay) + 110)),
                                 (17, V(ax + 150, ay - WALK * 7.5 + 520, g(ax, ay - 900) + 230), V(ax, ay - WALK * 7.5 - 600, g(ax, ay - 900) + 110))], 32, T)

sx, sy = 30, -4780
zs = g(sx, sy)
figure('Shopkeeper_A1', 'Shopkeeper', 16.5, 25.5, [(16.5, (sx, sy, zs), -90)],
       [(16.5, 17.8, 'LiftShutter', 1.0, 0), (17.8, 25.5, 'LiftShutter', 0.002, 1.3)], T, scale=0.97)
k = walk_keys(16.5, (-120, -3850), -118, 6.5, g)
figure('Araz_A1b', 'Araz', 16.5, 25.5, k + [(25.5, k[-1][1], -118)], [(16.5, 23.0, 'Walk', 1.0, 0.3), (23.0, 25.5, 'Idle', 1.0, 0)], T)
camera('Cam_03_Market', 17, 25, [(17, V(-260, -3650, zs + 240), V(20, -4720, zs + 110)), (25, V(-180, -3700, zs + 230), V(60, -4720, zs + 115))], 30, T)

hx, hy = -120, 9740
zh = g(hx, hy)
figure('Doctor_A1', 'Doctor', 24.5, 33.5, [(24.5, (hx, hy, zh), 90)], [(24.5, 33.5, 'Phone', 1.0, 0)], T, scale=0.95)
camera('Cam_04_Hospital', 25, 33, [(25, V(-700, 8900, zh + 190), V(hx, hy, zh + 130)), (33, V(-640, 8960, zh + 185), V(hx, hy, zh + 130))], 40, T)

mx, my = 29960, 18230
zm = g(mx, my)
figure('Mechanic_A1', 'Mechanic', 32.5, 42.5, [(32.5, (mx, my, zm), 180)], [(32.5, 42.5, 'Wave', 1.0, 0)], T, scale=0.98)
k = walk_keys(32.5, (29300, 16900), 90, 10.0, g)
figure('Araz_A1c', 'Araz', 32.5, 42.5, k, [(32.5, 42.5, 'Walk', 1.0, 0.6)], T)
camera('Cam_05_Workshop', 33, 42, [(33, V(29200, 16900 + WALK * 0.5 - 420, g(29300, 16900) + 185), V(mx, my, zm + 120)),
                                   (42, V(29200, 16900 + WALK * 9.5 - 420, g(29300, 17900) + 185), V(mx, my, zm + 120))], 32, T)

fx0, fy0 = 24150, 140
k = walk_keys(41.5, (fx0, fy0), 6, 7.5, g)
end = k[-1]
figure('Araz_A1d', 'Araz', 41.5, 52.5, k + [(52.5, end[1], 6)], [(41.5, 49.0, 'Walk', 1.0, 0.2), (49.0, 52.5, 'Idle', 1.0, 0)], T)
zf = g(24000, 300)
camera('Cam_06_FamilyHouse', 42, 52, [(42, V(23620, -260, zf + 200), V(25650, 480, zf + 230)), (52, V(23820, -220, zf + 190), V(25650, 480, zf + 220))], 35, T)

# ---- act 2: the sudden cold (52 - 98)
camera('Cam_07_Aerial', 52, 60, [(52, V(-3000, 5200, z0 + 2600), V(0, -400, z0)), (60, V(-2500, 4400, z0 + 2000), V(0, -500, z0))], 24, T)
tz = 128 + 330
camera('Cam_08_Eave', 60, 68, [(60, V(2700, -350, tz - 60), V(3600, -1050, tz + 40)), (68, V(2760, -380, tz - 70), V(3600, -1050, tz + 30))], 30, T)
camera('Cam_09_Street', 68, 76, [(68, V(900, 1300, z0 + 35), V(-200, -300, z0 + 60)), (76, V(820, 1200, z0 + 30), V(-200, -300, z0 + 60))], 24, T)

static_prop('Minibus_A2', '/Game/Buzuliyet/Environment/Props/SM_P_Minibus', 75.5, 90.5,
            [(75.5, (-2600, 250, g(-2600, 250)), 0), (83.0, (-350, 250, g(-350, 250)), 0), (90.5, (-350, 250, g(-350, 250)), 0)], T)
crowd = [('TownsfolkA', -650, 1900, 1.0, 0.0), ('TownsfolkB', -420, 2150, 1.02, 0.4), ('TownsfolkC', -150, 1800, 0.96, 0.7),
         ('TownsfolkA', 80, 2050, 0.93, 0.2), ('TownsfolkB', -880, 2250, 1.05, 0.9), ('TownsfolkC', 250, 2300, 1.0, 0.5)]
for i, (mesh, cx, cy, sc, off) in enumerate(crowd):
    k = walk_keys(75.5, (cx, cy), -90 + (i - 2.5) * 2, 9.0, g)
    figure('Crowd_%d' % i, mesh, 75.5, 90.5, k + [(90.5, k[-1][1], k[-1][2])], [(75.5, 84.5, 'Walk', 1.05, off), (84.5, 90.5, 'Idle', 1.0, off)],
           T, scale=sc)
camera('Cam_10_Evacuation', 76, 90, [(76, V(-250, 3050, z0 + 230), V(-450, 300, z0 + 120)), (90, V(-300, 2700, z0 + 215), V(-450, 250, z0 + 110))], 30, T)
camera('Cam_11_Window', 90, 98, [(90, V(24700, 1000, zf + 165), V(25342, 480, 15)), (98, V(24760, 960, zf + 160), V(25342, 480, 15))], 40, T)

# ---- act 3: the family house at night (98 - 156): Mehmet on the west chair, Ayse on the east chair, Araz standing by her
FLOOR = -89.0
light('Warm_Table', 97.5, 156.5, (25660, 306, FLOOR + 200), 60.0, unreal.LinearColor(1.0, 0.62, 0.32, 1.0), 700.0, T)
light('Warm_Stove', 97.5, 156.5, (25450, 600, FLOOR + 60), 25.0, unreal.LinearColor(1.0, 0.45, 0.18, 1.0), 500.0, T)
figure('Mehmet_A3', 'Mehmet', 97.5, 156.5, [(97.5, (25590, 306, FLOOR), 0)],
       [(97.5, 100.0, 'SitTable', 1.0, 0), (100.0, 102.5, 'SitReach', 1.0, 0), (102.5, 141.0, 'SitTable', 1.0, 0),
        (141.0, 143.5, 'SitReach', 1.0, 0), (143.5, 156.5, 'SitTable', 1.0, 0)], T, scale=1.0)
figure('Ayse_A3', 'Ayse', 97.5, 147.5, [(97.5, (25730, 306, FLOOR), 180)], [(97.5, 147.5, 'SitTable', 1.0, 1.0)], T, scale=0.95)
figure('Araz_A3', 'Araz', 97.5, 147.5, [(97.5, (25728, 205, FLOOR), 92)],
       [(97.5, 113.5, 'Gesture', 1.0, 0), (113.5, 115.0, 'Reach', 1.0, 0), (115.0, 147.5, 'Reach', 0.002, 1.4)], T)
camera('Cam_12_Radio', 98, 106, [(98, V(25520, 470, FLOOR + 125), V(25660, 348, FLOOR + 78)), (106, V(25530, 465, FLOOR + 122), V(25660, 348, FLOOR + 78))], 50, T)
camera('Cam_13_MotherHands', 106, 113, [(106, V(25830, 380, FLOOR + 150), V(25690, 300, FLOOR + 78)), (113, V(25825, 385, FLOOR + 148), V(25690, 300, FLOOR + 78))], 45, T)
camera('Cam_14_ArazBack', 113, 121, [(113, V(25770, 105, FLOOR + 160), V(25728, 300, FLOOR + 115)), (121, V(25765, 115, FLOOR + 158), V(25728, 300, FLOOR + 115))], 30, T)
camera('Cam_15_TableTop', 121, 131, [(121, V(25655, 290, FLOOR + 236), V(25660, 312, FLOOR + 70)), (131, V(25655, 295, FLOOR + 228), V(25660, 312, FLOOR + 70))], 22, T)
camera('Cam_16_TwoBacks', 131, 140, [(131, V(25840, 120, FLOOR + 165), V(25640, 330, FLOOR + 110)), (140, V(25835, 130, FLOOR + 162), V(25640, 330, FLOOR + 110))], 30, T)
camera('Cam_17_FatherHand', 140, 148, [(140, V(25520, 470, FLOOR + 125), V(25660, 348, FLOOR + 78)), (148, V(25525, 465, FLOOR + 120), V(25660, 348, FLOOR + 78))], 55, T)
# the threshold: Araz in his coat at the door, his mother behind him straightening his scarf (both backs to the camera)
figure('ArazCoat_A3', 'ArazWinter', 147.5, 156.5, [(147.5, (25385, 252, FLOOR), 180)], [(147.5, 156.5, 'Idle', 1.0, 0)], T)
figure('AyseDoor_A3', 'Ayse', 147.5, 156.5, [(147.5, (25470, 262, FLOOR), 180)], [(147.5, 149.0, 'Reach', 1.0, 0), (149.0, 156.5, 'Reach', 0.002, 1.4)],
       T, scale=0.95)
camera('Cam_18_Threshold', 148, 156, [(148, V(25640, 330, FLOOR + 165), V(25380, 252, FLOOR + 120)), (156, V(25630, 325, FLOOR + 163), V(25380, 252, FLOOR + 120))], 35, T)

# ---- the walk home and the bed (156 - 182)
k = walk_keys(155.5, (25150, 240), 182, 10.5, g)
figure('ArazCoat_Home', 'ArazWinter', 155.5, 166.5, k, [(155.5, 166.5, 'Walk', 0.95, 0.4)], T)
zh2 = g(25150, 240)
camera('Cam_19_WalkHome', 156, 166, [(156, V(25560, 270, zh2 + 190), V(24500, 200, zh2 + 120)), (166, V(24260, 255, g(24300, 240) + 190), V(23200, 200, zh2 + 100))], 30, T)
# Araz lies on his back on the bed (pitch 90 lays the figure down, head towards -Y along the bed)
BED = (-21570, 155)
light('Moon_Bedroom', 165.5, 182.0, (-21420, 260, 69 + 230), 6.0, unreal.LinearColor(0.55, 0.65, 1.0, 1.0), 500.0, T)
figure('Araz_Bed', 'Araz', 165.5, 182.0, [(165.5, (BED[0], 248, 145), (0.0, 90.0, 90.0))], [(165.5, 182.0, 'Lie', 1.0, 0)], T)
camera('Cam_20_Bed', 166, 182, [(166, V(-21640, 30, 69 + 165), V(-21570, 170, 140)), (182, V(-21615, 75, 69 + 150), V(-21565, 185, 138))], 30, T)

# ---- the weather: sunny morning -> the cold spreads -> evening and night
wb = seq.add_possessable(weather)
for prop, keys in (('SunnyBlend', [(0, 1.0), (52, 1.0), (60, 0.75), (67.97, 0.45), (68, 0.34), (76, 0.15), (84, 0.0), (T, 0.0)]),
                   ('PresentationStorm', [(0, 0.0), (52, 0.0), (64, 0.15), (76, 0.4), (84, 0.6), (97.9, 0.6), (98, 0.25), (155.9, 0.25), (156, 0.15), (T, 0.15)]),
                   ('PresentationHour', [(0, 9.5), (52, 9.5), (90, 18.5), (98, 19.6), (155.9, 19.6), (156, 21.4), (165.9, 21.6), (166, 23.0), (T, 23.0)])):
    tr = wb.add_track(unreal.MovieSceneFloatTrack)
    tr.set_property_name_and_path(prop, prop)
    s = tr.add_section()
    s.set_range_seconds(0, T)
    ch = s.get_all_channels()[0]
    for t, v in keys:
        ch.add_key(F(t), v, interpolation=LIN)

for a in temp:
    eas.destroy_actor(a)
lib.save_asset(seq.get_path_name())

# ------------------------------------------------------------------ cues (lines, music, fades) and the definition
DA_PATH = '%s/DA_Cine_Opening' % CINE
da = unreal.load_asset(DA_PATH) if lib.does_asset_exist(DA_PATH) else \
    tools.create_asset('DA_Cine_Opening', CINE, unreal.BuzCinematicDefinition, unreal.DataAssetFactory())
C = unreal.BuzCinematicCueType
CUES = [
    (0.0, C.FADE_IN, '', 2.5), (0.5, C.MUSIC, 'music_opening', 3.0),
    (18.5, C.LINE, 'Op_Shop_1', 0), (26.0, C.LINE, 'Op_Doctor_1', 0), (34.0, C.LINE, 'Op_Mechanic_1', 0), (38.6, C.LINE, 'Op_Araz_1', 0),
    (78.0, C.LINE, 'Op_Radio_1', 0), (84.0, C.LINE, 'Op_Radio_2', 0), (92.0, C.STOP_MUSIC, '', 8.0),
    (99.5, C.LINE, 'Op_Father_1', 0), (107.0, C.LINE, 'Op_Mother_1', 0), (114.0, C.LINE, 'Op_Araz_2', 0), (122.0, C.LINE, 'Op_Father_2', 0),
    (126.5, C.LINE, 'Op_Araz_3', 0), (132.5, C.LINE, 'Op_Mother_2', 0), (135.5, C.LINE, 'Op_Araz_4', 0), (141.5, C.LINE, 'Op_Father_3', 0),
    (149.5, C.LINE, 'Op_Mother_3', 0), (171.0, C.LINE, 'Op_Araz_Sleep', 0), (177.0, C.FADE_OUT, '', 4.5),
]
cues = []
for t, ty, name, val in CUES:
    c = unreal.BuzCinematicCue()
    c.set_editor_property('time', t)
    c.set_editor_property('type', ty)
    c.set_editor_property('name', name)
    c.set_editor_property('value', val)
    cues.append(c)
da.set_editor_property('id', 'Opening')
da.set_editor_property('sequence', seq)
da.set_editor_property('cues', cues)
da.set_editor_property('flags_on_finish', ['OpeningSeen'])
da.set_editor_property('save_on_finish', True)
da.set_editor_property('holds_wake_up', True)
# the opening runs straight into the wake-up film (build_wakeup.py), which ends on the player's own first view
da.set_editor_property('next_cinematic', 'WakeUp')
lib.save_asset(da.get_path_name())
print('opening built: %.0f s, %d bindings' % (T, len(seq.get_spawnables()) + len(seq.get_possessables())))
