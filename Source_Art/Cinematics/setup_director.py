"""Phase 8.A (editor, idempotent): places the one ABuzCinematicDirector in L_Town (folder Town/Cinematics) and hands it every DA_Cine_* under
/Game/Buzuliyet/Cinematics. With TEST = True it also builds a short test film in /Game/_Test (LS_CineTest + DA_Cine_Test, id "Test": one camera
dolly near the player start, two lines, a sound, a music cue and a flag) and gives it to the director; run with TEST = False to clean it up."""
import unreal

TEST = False
CINE_DIR = '/Game/Buzuliyet/Cinematics'
TEST_DIR = '/Game/_Test'
FOLDER = 'Town/Cinematics'
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')


def make_test():
    for n in ('LS_CineTest', 'DA_Cine_Test'):
        if lib.does_asset_exist('%s/%s' % (TEST_DIR, n)):
            lib.delete_asset('%s/%s' % (TEST_DIR, n))
    seq = tools.create_asset('LS_CineTest', TEST_DIR, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
    seq.set_display_rate(unreal.FrameRate(30, 1))
    seq.set_playback_start_seconds(0.0)
    seq.set_playback_end_seconds(8.0)
    start = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.PlayerStart)][0].get_actor_location()
    cam = seq.add_spawnable_from_class(unreal.CineCameraActor)
    tr = cam.add_track(unreal.MovieScene3DTransformTrack)
    sec = tr.add_section()
    sec.set_range_seconds(0.0, 8.0)
    ch = sec.get_all_channels()
    # a slow dolly sideways, looking down at the spawn point from 3 m up
    for frame, dx in ((0, -400.0), (240, 400.0)):
        ch[0].add_key(unreal.FrameNumber(frame), start.x - 600.0)
        ch[1].add_key(unreal.FrameNumber(frame), start.y + dx)
        ch[2].add_key(unreal.FrameNumber(frame), start.z + 300.0)
        ch[4].add_key(unreal.FrameNumber(frame), -15.0)  # pitch
        ch[5].add_key(unreal.FrameNumber(frame), 0.0)    # yaw (+X)
    cut = seq.add_track(unreal.MovieSceneCameraCutTrack)
    cs = cut.add_section()
    cs.set_range_seconds(0.0, 8.0)
    cs.set_camera_binding_id(seq.get_binding_id(cam))
    lib.save_asset(seq.get_path_name())

    da = tools.create_asset('DA_Cine_Test', TEST_DIR, unreal.BuzCinematicDefinition, unreal.DataAssetFactory())
    da.set_editor_property('id', 'Test')
    da.set_editor_property('sequence', seq)
    cues = []
    for t, ty, name, val in ((0.2, unreal.BuzCinematicCueType.FADE_IN, '', 1.0),
                             (0.5, unreal.BuzCinematicCueType.MUSIC, 'music_opening', 2.0),
                             (1.0, unreal.BuzCinematicCueType.LINE, 'Op_Father_1', 0.0),
                             (4.0, unreal.BuzCinematicCueType.LINE, 'Op_Mother_1', 0.0),
                             (5.0, unreal.BuzCinematicCueType.SOUND, 'door_open', 1.0),
                             (6.0, unreal.BuzCinematicCueType.STOP_MUSIC, '', 2.0),
                             (7.0, unreal.BuzCinematicCueType.FADE_OUT, '', 0.8)):
        c = unreal.BuzCinematicCue()
        c.set_editor_property('time', t)
        c.set_editor_property('type', ty)
        c.set_editor_property('name', name)
        c.set_editor_property('value', val)
        cues.append(c)
    da.set_editor_property('cues', cues)
    da.set_editor_property('flags_on_finish', ['TestCinematicSeen'])
    lib.save_asset(da.get_path_name())
    return da


defs = []
for path in lib.list_assets(CINE_DIR, recursive=True, include_folder=False):
    a = unreal.load_asset(path)
    if isinstance(a, unreal.BuzCinematicDefinition):
        defs.append(a)
if TEST:
    defs.append(make_test())
else:
    for n in ('LS_CineTest', 'DA_Cine_Test'):
        if lib.does_asset_exist('%s/%s' % (TEST_DIR, n)):
            lib.delete_asset('%s/%s' % (TEST_DIR, n))

director = None
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.BuzCinematicDirector):
        director = a
if director is None:
    director = eas.spawn_actor_from_class(unreal.BuzCinematicDirector, unreal.Vector(0, 0, 0))
    director.set_actor_label('CinematicDirector')
director.set_folder_path(FOLDER)
director.set_editor_property('cinematics', defs)
les.save_current_level()
print('director ready with', [str(d.get_editor_property('id')) for d in defs])
