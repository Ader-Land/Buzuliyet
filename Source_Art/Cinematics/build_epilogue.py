"""Phase 8.F (editor, idempotent): the epilogue LS_Epilogue + DA_Cine_Epilogue (~85 s), played right after the final drive (its NextCinematic).
Six still frames of the town (Docs/Sinematik/Cekim-Plani.md section 3): the square, the market, Araz's house, the family house, the hospital and the
workshop. Each frame opens on the sunny town and turns frozen in the same frame (SunnyBlend 1 -> 0, the storm look rises), while the narrator
speaks Epilogue_1..9 (ST_UI, sourced in Docs/Kaynaklar.md); the final music keeps playing. Then the "Gercek ve kurgu" screen (bShowFactsOnFinish),
FinaleSeen, the main menu. Run with FRESH = True in a newly started editor to drop templates of earlier runs (see build_opening.py)."""
import math
import unreal

FPS = 30
CINE = '/Game/Buzuliyet/Cinematics'
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
V = unreal.Vector
LIN = unreal.MovieSceneKeyInterpolation.LINEAR
AUTO = unreal.MovieSceneKeyInterpolation.AUTO

for a in eas.get_all_level_actors():
    if str(a.get_folder_path()) in ('None', '') and a.get_actor_label().startswith('ECam_'):
        eas.destroy_actor(a)
actors = eas.get_all_level_actors()
terrain_only = [a for a in actors if a.get_actor_label() != 'Terrain']
weather = [a for a in actors if isinstance(a, unreal.BuzWeatherActor)][0]


def g(x, y):
    hit = unreal.SystemLibrary.line_trace_single(world, V(x, y, 20000), V(x, y, -20000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False,
                                                 terrain_only, unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple() if hit else None
    return t[4].z if t and t[0] else 0.0


def look(frm, to):
    d = to - frm
    return math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))), math.degrees(math.atan2(d.y, d.x))


def F(sec):
    return unreal.FrameNumber(int(round(sec * FPS)))


SEQ_PATH = '%s/LS_Epilogue' % CINE
DA_PATH = '%s/DA_Cine_Epilogue' % CINE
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
    seq = tools.create_asset('LS_Epilogue', CINE, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
seq.set_display_rate(unreal.FrameRate(FPS, 1))
T = 85.0
seq.set_playback_start_seconds(0.0)
seq.set_playback_end_seconds(T)
cut_track = seq.add_track(unreal.MovieSceneCameraCutTrack)


def camera(name, start, end, frm0, frm1, to, focal):
    tmp = eas.spawn_actor_from_class(unreal.CineCameraActor, V(0, 0, 0))
    cc = tmp.get_cine_camera_component()
    cc.set_editor_property('current_focal_length', focal)
    fs = cc.get_editor_property('focus_settings')
    fs.set_editor_property('focus_method', unreal.CameraFocusMethod.DISABLE)
    cc.set_editor_property('focus_settings', fs)
    tmp.set_actor_label(name)
    b = seq.add_spawnable_from_instance(tmp)
    b.set_display_name(name)
    eas.destroy_actor(tmp)
    for tr in b.find_tracks_by_type(unreal.MovieSceneSpawnTrack):
        for s in tr.get_sections():
            s.set_range_seconds(0, T)
            ch = s.get_all_channels()[0]
            ch.add_key(F(0), False)
            ch.add_key(F(start), True)
            ch.add_key(F(end), False)
    tr = b.add_track(unreal.MovieScene3DTransformTrack)
    s = tr.add_section()
    s.set_range_seconds(0, T)
    ch = s.get_all_channels()
    # a slow, even push-in: the frame stays the same place while it changes
    for t, frm in ((start, frm0), (end, frm1)):
        pitch, yaw = look(frm, to)
        for i, v in enumerate((frm.x, frm.y, frm.z, 0.0, pitch, yaw, 1.0, 1.0, 1.0)):
            ch[i].add_key(F(t), v, interpolation=LIN)
    s = cut_track.add_section()
    s.set_range_seconds(start, end)
    s.set_camera_binding_id(seq.get_binding_id(b))


def toward(frm, to, cm):
    d = to - frm
    n = d * (1.0 / max(d.length(), 1.0))
    return frm + n * cm


# ================================================================== the six frames (start, end, from, to, focal, lines)
z0 = g(0, 0)
zs = g(30, -4780)
za = g(-20800, 560)
zf = g(24000, 300)
zh = g(-120, 9740)
zm = g(29960, 18230)
POINTS = [
    ('Square', 0.0, 14.0, V(-3000, 5200, z0 + 2600), V(0, -400, z0), 24, ['Epilogue_1', 'Epilogue_2']),
    ('Market', 14.0, 27.5, V(-520, -3300, zs + 300), V(30, -4720, zs + 160), 26, ['Epilogue_3']),
    ('ArazHouse', 27.5, 36.0, V(-19400, 1000, za + 380), V(-21350, 450, za + 200), 24, ['Epilogue_4']),
    ('FamilyHouse', 36.0, 49.5, V(23620, -260, zf + 200), V(25650, 480, zf + 230), 30, ['Epilogue_5']),
    ('Hospital', 49.5, 67.5, V(150, 7500, zh + 380), V(-236, 10000, zh + 300), 24, ['Epilogue_6', 'Epilogue_7']),
    ('Workshop', 67.5, T, V(28700, 16900, zm + 420), V(30215, 18050, zm + 220), 26, ['Epilogue_8', 'Epilogue_9']),
]
sunny, storm = [], []
for name, t0, t1, frm, to, focal, lines in POINTS:
    camera('ECam_%s' % name, t0, t1, frm, toward(frm, to, 180.0), to, focal)
    dur = t1 - t0
    # sunny for the first third, then the cold spreads over the same frame; each cut jumps back to the sunny town
    a, b = t0 + dur * 0.32, t0 + dur * 0.78
    sunny += [(t0, 1.0), (a, 1.0), (b, 0.0), (t1 - 0.02, 0.0)]
    storm += [(t0, 0.0), (a, 0.0), (b, 0.38), (t1 - 0.02, 0.4)]

wb = seq.add_possessable(weather)
for prop, kk in (('SunnyBlend', sunny), ('PresentationStorm', storm), ('PresentationHour', [(0, 11.5), (T, 11.5)])):
    tr = wb.add_track(unreal.MovieSceneFloatTrack)
    tr.set_property_name_and_path(prop, prop)
    s = tr.add_section()
    s.set_range_seconds(0, T)
    ch = s.get_all_channels()[0]
    for t, v in kk:
        ch.add_key(F(t), v, interpolation=LIN)
lib.save_asset(SEQ_PATH)

# ---- cues and the definition: the narrator's lines queue one after another (DT_VoiceLines durations), one point's lines at its first frame
da = unreal.load_asset(DA_PATH) if lib.does_asset_exist(DA_PATH) else \
    tools.create_asset('DA_Cine_Epilogue', CINE, unreal.BuzCinematicDefinition, unreal.DataAssetFactory())
C = unreal.BuzCinematicCueType
CUES = [(0.0, C.FADE_IN, '', 2.0)]
for name, t0, t1, frm, to, focal, lines in POINTS:
    for i, line in enumerate(lines):
        CUES.append((t0 + 0.8 + i * 0.01, C.LINE, line, 0))
CUES.append((T - 4.5, C.FADE_OUT, '', 4.0))
cues = []
for t, ty, name, val in CUES:
    c = unreal.BuzCinematicCue()
    c.set_editor_property('time', t)
    c.set_editor_property('type', ty)
    c.set_editor_property('name', name)
    c.set_editor_property('value', val)
    cues.append(c)
da.set_editor_property('id', 'Epilogue')
da.set_editor_property('sequence', seq)
da.set_editor_property('cues', cues)
da.set_editor_property('flags_on_finish', ['FinaleSeen'])
da.set_editor_property('save_on_finish', False)
da.set_editor_property('holds_wake_up', False)
da.set_editor_property('next_cinematic', 'None')
da.set_editor_property('return_to_main_menu', True)
da.set_editor_property('show_facts_on_finish', True)
lib.save_asset(DA_PATH)

# the final drive runs into it (build_final.py sets the same when it is rebuilt)
fd = '%s/DA_Cine_FinalDrive' % CINE
if lib.does_asset_exist(fd):
    d = unreal.load_asset(fd)
    d.set_editor_property('next_cinematic', 'Epilogue')
    d.set_editor_property('return_to_main_menu', False)
    lib.save_asset(fd)
print('epilogue built: %.0f s, %d cues' % (T, len(cues)))
