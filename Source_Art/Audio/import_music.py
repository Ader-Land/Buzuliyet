"""Phase 7.G (editor, idempotent): imports the three CC0 music pieces (Downloaded/Freesound/Music, made by convert_music.py) into
/Game/Buzuliyet/Audio/Music and adds their cues (category Music, flat, not looping) to DA_AudioSettings."""
import unreal, os, glob

ROOT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Audio\Downloaded\Freesound\Music"
DST = '/Game/Buzuliyet/Audio/Music'
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary

files = sorted(glob.glob(os.path.join(ROOT, '*.wav')))
tasks = []
for f in files:
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', f)
    t.set_editor_property('destination_path', DST)
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', False)
    tasks.append(t)
tools.import_asset_tasks(tasks)
for f in files:
    name = os.path.splitext(os.path.basename(f))[0]
    w = unreal.load_asset('%s/%s' % (DST, name))
    w.set_editor_property('looping', False)
    # a non-looping sound that starts silent (the fade-in) was stopped by virtualisation after a few seconds; music must survive being quiet
    w.set_editor_property('virtualization_mode', unreal.VirtualizationMode.PLAY_WHEN_SILENT)
    w.set_editor_property('priority', 4.0)
    lib.save_asset('%s/%s' % (DST, name))

CUES = {'music_opening': 'Music_Opening', 'music_empty_house': 'Music_EmptyHouse', 'music_final': 'Music_Final'}
da = unreal.load_asset('/Game/Buzuliyet/Audio/DA_AudioSettings')
cues = {str(k): v for k, v in da.get_editor_property('cues').items()}  # keys come back as FName; plain strings would add duplicates
for name, asset in CUES.items():
    cue = unreal.BuzSoundCue()
    cue.set_editor_property('sound', unreal.load_asset('%s/%s' % (DST, asset)))
    cue.set_editor_property('category', unreal.BuzAudioCategory.MUSIC)
    cue.set_editor_property('volume', 0.8)
    cue.set_editor_property('pitch_min', 1.0)
    cue.set_editor_property('pitch_max', 1.0)
    cue.set_editor_property('spatial', False)
    cue.set_editor_property('muffled_by_storm', False)
    cue.set_editor_property('muffled_indoors', False)
    cues[name] = cue
da.set_editor_property('cues', cues)
lib.save_asset('/Game/Buzuliyet/Audio/DA_AudioSettings')
print('music imported:', len(files), 'files; cues now', len(cues))
