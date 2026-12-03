"""Phase 8.D (editor, idempotent): the wake-up LS_WakeUp + DA_Cine_WakeUp (~11.5 s), played right after the opening (its NextCinematic).
Araz's own eyes: lying on his back looking at the ceiling while the radio crackles awake (broadcast 1 and "Herkes nerede?" are the normal
wake-up lines, they start as the opening releases them), the head turns to the radio on the dresser, he sits up on the edge of the bed and
stands beside it. The last key is exactly the player's first view (eye of the pawn at the PlayerStart in the bedroom, END_EYE and END_YAW below;
FOV 90), and the camera has no letterbox and the game's field of view, so play takes over without a jump.
Run with FRESH = True in a newly started editor to drop templates of earlier runs (see build_opening.py)."""
import unreal

FPS = 30
CINE = '/Game/Buzuliyet/Cinematics'
END_EYE = (-21450.0, 185.0, 222.8)       # pawn camera at the PlayerStart in the bedroom, beside the bed (re-measure if it moves)
END_YAW = -35.0                          # the PlayerStart faces the dresser with the radio and the clothes
GAME_FOV = 90.0
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
V = unreal.Vector
AUTO = unreal.MovieSceneKeyInterpolation.AUTO


def F(sec):
    return unreal.FrameNumber(int(round(sec * FPS)))


SEQ_PATH = '%s/LS_WakeUp' % CINE
DA_PATH = '%s/DA_Cine_WakeUp' % CINE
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
    seq = tools.create_asset('LS_WakeUp', CINE, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
seq.set_display_rate(unreal.FrameRate(FPS, 1))
T = 11.5
seq.set_playback_start_seconds(0.0)
seq.set_playback_end_seconds(T)

# the eye: a cine camera with the game's field of view and no letterbox
tmp = eas.spawn_actor_from_class(unreal.CineCameraActor, V(0, 0, 0))
cc = tmp.get_cine_camera_component()
fb = cc.get_editor_property('filmback')
fb.set_editor_property('sensor_width', 23.76)
fb.set_editor_property('sensor_height', 13.365)
cc.set_editor_property('filmback', fb)
# horizontal FOV 90 on a 23.76 mm sensor: f = w / (2 tan 45)
cc.set_editor_property('current_focal_length', 23.76 / 2.0)
cc.set_editor_property('constrain_aspect_ratio', False)
fs = cc.get_editor_property('focus_settings')
fs.set_editor_property('focus_method', unreal.CameraFocusMethod.DISABLE)
cc.set_editor_property('focus_settings', fs)
tmp.set_actor_label('Cam_Wake_Eye')
cam = seq.add_spawnable_from_instance(tmp)
cam.set_display_name('Cam_Wake_Eye')
eas.destroy_actor(tmp)

# (time, eye position, (roll, pitch, yaw)): bed head end near y 70, the dresser with the radio to the east (+X)
KEYS = [
    (0.0, (-21578, 82, 152), (0.0, 72.0, 90.0)),     # on his back, the ceiling; screen-up towards the head
    (3.2, (-21578, 82, 152), (0.0, 70.0, 88.0)),     # stays a moment while the radio speaks
    (5.2, (-21575, 88, 156), (-14.0, 8.0, -2.0)),    # the head rolls towards the radio on top of the dresser
    (7.4, (-21552, 150, 196), (0.0, -12.0, 18.0)),   # sits up on the edge of the bed
    (8.8, (-21540, 175, 200), (0.0, -28.0, 10.0)),   # looks down at the floor, feet down
    (10.6, (-21470, 182, 218), (0.0, -5.0, -25.0)),  # stands up beside the bed
    (T, END_EYE, (0.0, 0.0, END_YAW)),               # exactly the player's first view
]
tr = cam.add_track(unreal.MovieScene3DTransformTrack)
s = tr.add_section()
s.set_range_seconds(0, T)
ch = s.get_all_channels()
for t, p, r in KEYS:
    for i, v in enumerate((p[0], p[1], p[2], r[0], r[1], r[2])):
        ch[i].add_key(F(t), v, interpolation=AUTO)
    for i in (6, 7, 8):
        ch[i].add_key(F(t), 1.0, interpolation=AUTO)
cut = seq.add_track(unreal.MovieSceneCameraCutTrack)
cs = cut.add_section()
cs.set_range_seconds(0, T)
cs.set_camera_binding_id(seq.get_binding_id(cam))
lib.save_asset(SEQ_PATH)

da = unreal.load_asset(DA_PATH) if lib.does_asset_exist(DA_PATH) else \
    tools.create_asset('DA_Cine_WakeUp', CINE, unreal.BuzCinematicDefinition, unreal.DataAssetFactory())
da.set_editor_property('id', 'WakeUp')
da.set_editor_property('sequence', seq)
da.set_editor_property('cues', [])
da.set_editor_property('flags_on_finish', [])
da.set_editor_property('save_on_finish', False)
da.set_editor_property('holds_wake_up', False)
lib.save_asset(DA_PATH)

# the opening runs straight into it
op = '%s/DA_Cine_Opening' % CINE
if lib.does_asset_exist(op):
    o = unreal.load_asset(op)
    o.set_editor_property('next_cinematic', 'WakeUp')
    lib.save_asset(op)
print('wake-up built: %.1f s' % T)
