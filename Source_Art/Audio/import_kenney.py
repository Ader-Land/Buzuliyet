"""Phase 7 (editor, idempotent): imports the CC0 Kenney WAVs (Downloaded/Kenney/Wav, made by convert_kenney.py) into /Game/Buzuliyet/Audio/Sfx and
points the cues of footsteps, doors and the like at them. The synthesized wind, snow, room tone, breath and ice creaks stay (Ambience/)."""
import unreal, os, glob

ROOT = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Audio\Downloaded\Kenney\Wav"
DST = '/Game/Buzuliyet/Audio/Sfx'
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
    lib.save_asset('%s/%s' % (DST, name))

S = lambda n: unreal.load_asset('%s/%s' % (DST, n))
V = lambda prefix, n: [prefix + '_%02d' % i for i in range(1, n + 1)]
C = unreal.BuzAudioCategory
CUES = {
    # name: (sounds, category, volume, pitch min, max, spatial, muffled by storm, muffled indoors)
    'step_snow': (V('Step_Snow', 5), C.AMBIENCE, 0.7, 0.92, 1.08, False, True, False),
    'step_wood': (V('Step_Wood', 4), C.AMBIENCE, 0.7, 0.92, 1.08, False, True, False),
    'step_concrete': (V('Step_Concrete', 4), C.AMBIENCE, 0.7, 0.92, 1.08, False, True, False),
    'step_ladder': (V('Step_Ladder', 3), C.AMBIENCE, 0.6, 0.95, 1.05, False, True, False),
    'door_open': (V('Door_Open', 2), C.EFFECTS, 0.8, 0.9, 1.05, True, False, False),
    'door_close': (V('Door_Close', 4), C.EFFECTS, 0.8, 0.9, 1.05, True, False, False),
    'door_locked': (V('Plank_Knock', 3), C.EFFECTS, 0.7, 0.95, 1.05, True, False, False),
    'wood_creak': (V('Creak_Wood', 3), C.EFFECTS, 0.6, 0.9, 1.1, True, False, False),
    'ice_smash': (V('Ice_Smash', 3), C.EFFECTS, 0.9, 0.85, 1.0, True, False, False),
    'metal_clunk': (V('Metal_Clunk', 3), C.EFFECTS, 0.8, 0.9, 1.05, True, False, False),
    'metal_heavy': (V('Metal_Heavy', 3), C.EFFECTS, 0.9, 0.9, 1.0, True, False, False),
    'part_fit': (V('Part_Fit', 3), C.EFFECTS, 0.8, 0.95, 1.05, True, False, False),
    'pickup': (V('Pickup', 3), C.EFFECTS, 0.7, 0.95, 1.05, False, False, False),
    'drop': (V('Drop', 3), C.EFFECTS, 0.7, 0.95, 1.05, True, False, False),
    'note_open': (['Note_Open'], C.EFFECTS, 0.6, 0.95, 1.05, False, False, False),
    'note_close': (['Note_Close'], C.EFFECTS, 0.6, 0.95, 1.05, False, False, False),
    'radio_on': (['Radio_On'], C.EFFECTS, 0.6, 1.0, 1.0, False, False, False),
    'radio_off': (['Radio_Off'], C.EFFECTS, 0.6, 1.0, 1.0, False, False, False),
    'ui_select': (V('Ui_Select', 3), C.EFFECTS, 0.5, 1.0, 1.0, False, False, False),
    'ui_click': (V('Ui_Click', 3), C.EFFECTS, 0.5, 1.0, 1.0, False, False, False),
    'ui_confirm': (['Ui_Confirm'], C.EFFECTS, 0.5, 1.0, 1.0, False, False, False),
    'ui_back': (['Ui_Back'], C.EFFECTS, 0.5, 1.0, 1.0, False, False, False),
    'ui_error': (['Ui_Error'], C.EFFECTS, 0.5, 1.0, 1.0, False, False, False),
}
da = unreal.load_asset('/Game/Buzuliyet/Audio/DA_AudioSettings')
cues = {str(k): v for k, v in da.get_editor_property('cues').items()}  # keys come back as FName; plain strings would add duplicates
for name, (snds, cat, vol, p0, p1, spatial, storm, indoors) in CUES.items():
    cue = unreal.BuzSoundCue()
    cue.set_editor_property('variations', [S(x) for x in snds])
    cue.set_editor_property('sound', S(snds[0]))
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
print('kenney imported:', len(files), 'files; cues now', len(cues))
