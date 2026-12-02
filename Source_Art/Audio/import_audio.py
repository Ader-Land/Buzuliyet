"""Phase 7.B (editor, idempotent): imports the WAV files of Ambience/ (synth_ambience.py) as SoundWaves into /Game/Buzuliyet/Audio/Ambience and fills the
cue table of DA_AudioSettings with the ambience cues (existing cues of other groups are left alone). Voice files of real recordings come in through
import_voice.py later."""
import unreal, os, glob

ROOT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Audio"
DST = '/Game/Buzuliyet/Audio/Ambience'
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary
LOOPS = ('Wind_', 'Snowfall', 'RoomTone', 'Breath_', 'Shiver')

tasks = []
for f in sorted(glob.glob(os.path.join(ROOT, 'Ambience', '*.wav'))):
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', f)
    t.set_editor_property('destination_path', DST)
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', False)
    tasks.append(t)
tools.import_asset_tasks(tasks)
for f in sorted(glob.glob(os.path.join(ROOT, 'Ambience', '*.wav'))):
    name = os.path.splitext(os.path.basename(f))[0]
    w = unreal.load_asset('%s/%s' % (DST, name))
    w.set_editor_property('looping', name.startswith(LOOPS))
    lib.save_asset('%s/%s' % (DST, name))

S = lambda n: unreal.load_asset('%s/%s' % (DST, n))
C = unreal.BuzAudioCategory
CUES = {
    # name: (sound or variations, category, volume, pitch min, max, spatial, muffled by storm, muffled indoors)
    'wind_calm': ('Wind_Calm', C.AMBIENCE, 0.6, 1.0, 1.0, False, False, True),
    'wind_storm': ('Wind_Storm', C.AMBIENCE, 0.9, 1.0, 1.0, False, False, True),
    'snowfall': ('Snowfall', C.AMBIENCE, 0.5, 1.0, 1.0, False, False, True),
    'room_tone': ('RoomTone_Indoor', C.AMBIENCE, 0.6, 1.0, 1.0, False, False, False),
    'breath_calm': ('Breath_Calm', C.AMBIENCE, 0.5, 1.0, 1.0, False, False, False),
    'breath_heavy': ('Breath_Heavy', C.AMBIENCE, 0.6, 1.0, 1.0, False, False, False),
    'shiver': ('Shiver', C.AMBIENCE, 0.55, 1.0, 1.0, False, False, False),
    'ice_creak': (['IceCreak_01', 'IceCreak_02', 'IceCreak_03', 'IceCreak_04'], C.AMBIENCE, 0.7, 0.9, 1.1, True, False, True),
    'step_snow': (['Step_Snow_%02d' % i for i in range(1, 6)], C.AMBIENCE, 0.6, 0.92, 1.08, False, True, False),
    'step_wood': (['Step_Wood_%02d' % i for i in range(1, 5)], C.AMBIENCE, 0.55, 0.92, 1.08, False, True, False),
    'step_concrete': (['Step_Concrete_%02d' % i for i in range(1, 5)], C.AMBIENCE, 0.55, 0.92, 1.08, False, True, False),
    'step_ladder': (['Step_Ladder_%02d' % i for i in range(1, 4)], C.AMBIENCE, 0.6, 0.95, 1.05, False, True, False),
}
da = unreal.load_asset('/Game/Buzuliyet/Audio/DA_AudioSettings')
cues = {str(k): v for k, v in da.get_editor_property('cues').items()}  # keys come back as FName; plain strings would add duplicates
for name, (snd, cat, vol, p0, p1, spatial, storm, indoors) in CUES.items():
    cue = unreal.BuzSoundCue()
    if isinstance(snd, list):
        cue.set_editor_property('variations', [S(x) for x in snd])
        cue.set_editor_property('sound', S(snd[0]))
    else:
        cue.set_editor_property('sound', S(snd))
    cue.set_editor_property('category', cat)
    cue.set_editor_property('volume', vol)
    cue.set_editor_property('pitch_min', p0)
    cue.set_editor_property('pitch_max', p1)
    cue.set_editor_property('spatial', spatial)
    cue.set_editor_property('muffled_by_storm', storm)
    cue.set_editor_property('muffled_indoors', indoors)
    cues[name] = cue
da.set_editor_property('cues', cues)
lib.save_asset('/Game/Buzuliyet/Audio/DA_AudioSettings')
print('ambience imported:', len(tasks), 'files; cues:', len(cues))
