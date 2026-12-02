"""Phase 7 (editor, idempotent): imports the CC0 Freesound WAVs (Downloaded/Freesound/Wav, made by convert_freesound.py) into /Game/Buzuliyet/Audio/Ambience
(same names as the synthesized stand-ins, so those are replaced) and adds the fire, generator and tractor loop cues. Breath_Calm stays synthesized."""
import unreal, os, glob

ROOT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Audio\Downloaded\Freesound\Wav"
DST = '/Game/Buzuliyet/Audio/Ambience'
LOOPS = ('Wind_', 'Snowfall', 'RoomTone', 'Breath_', 'Shiver', 'Fire_Loop', 'Generator_Run', 'Tractor_Idle', 'Charger_Hum')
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
    w.set_editor_property('looping', name.startswith(LOOPS))
    lib.save_asset('%s/%s' % (DST, name))

S = lambda n: unreal.load_asset('%s/%s' % (DST, n))
C = unreal.BuzAudioCategory
NEW = {
    # name: (sound, category, volume, pitch min, max, spatial, muffled by storm, muffled indoors)
    'fire_loop': ('Fire_Loop', C.EFFECTS, 0.7, 1.0, 1.0, True, False, False),
    'generator_run': ('Generator_Run', C.EFFECTS, 0.8, 1.0, 1.0, True, False, False),
    'tractor_idle': ('Tractor_Idle', C.EFFECTS, 0.8, 1.0, 1.0, True, False, False),
    'charger_hum': ('Charger_Hum', C.EFFECTS, 0.5, 1.0, 1.0, True, False, False),
    'consume_drink': ('Consume_Drink', C.EFFECTS, 0.7, 1.0, 1.0, False, False, False),
    'consume_food': ('Consume_Food', C.EFFECTS, 0.7, 1.0, 1.0, False, False, False),
    'fuel_pour': ('Fuel_Pour', C.EFFECTS, 0.8, 1.0, 1.0, True, False, False),
    'auto_door': ('Auto_Door', C.EFFECTS, 0.8, 0.95, 1.05, True, False, False),
}
da = unreal.load_asset('/Game/Buzuliyet/Audio/DA_AudioSettings')
cues = {str(k): v for k, v in da.get_editor_property('cues').items()}  # keys come back as FName; plain strings would add duplicates
for name, (snd, cat, vol, p0, p1, spatial, storm, indoors) in NEW.items():
    cue = unreal.BuzSoundCue()
    cue.set_editor_property('sound', S(snd))
    cue.set_editor_property('category', cat)
    cue.set_editor_property('volume', vol)
    cue.set_editor_property('pitch_min', p0)
    cue.set_editor_property('pitch_max', p1)
    cue.set_editor_property('spatial', spatial)
    cue.set_editor_property('muffled_by_storm', storm)
    cue.set_editor_property('muffled_indoors', indoors)
    cues[name] = cue
# the ice creak variations point at the same asset names, which were just replaced; refresh the references
ice = cues['ice_creak']
ice.set_editor_property('variations', [S('IceCreak_%02d' % i) for i in range(1, 5)])
ice.set_editor_property('sound', S('IceCreak_01'))
cues['ice_creak'] = ice
da.set_editor_property('cues', cues)
lib.save_asset('/Game/Buzuliyet/Audio/DA_AudioSettings')
print('freesound imported:', len(files), 'files; cues now', len(cues))
