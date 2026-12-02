"""Phase 7.A in the editor (idempotent): the spatial falloff asset SA_BuzDefault, the audio data asset DA_AudioSettings (cue table starts empty; the
cues are filled by import_audio.py as sounds arrive) and the settings texts. Voice lines are (re)built by Narration/setup_narration.py."""
import unreal

lib = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
AUDIO = '/Game/Buzuliyet/Audio'

# spatial falloff: full level within 3 m, gone by about 30 m (doors, machines, fire); log-reverse falloff feels natural for rooms and streets
sa_path = AUDIO + '/SA_BuzDefault'
if not lib.does_asset_exist(sa_path):
    tools.create_asset('SA_BuzDefault', AUDIO, unreal.SoundAttenuation, unreal.SoundAttenuationFactory())
sa = unreal.load_asset(sa_path)
att = sa.get_editor_property('attenuation')
att.set_editor_property('attenuate', True)
att.set_editor_property('spatialize', True)
att.set_editor_property('distance_algorithm', unreal.AttenuationDistanceModel.NATURAL_SOUND)
att.set_editor_property('attenuation_shape', unreal.AttenuationShape.SPHERE)
att.set_editor_property('attenuation_shape_extents', unreal.Vector(300.0, 0.0, 0.0))
att.set_editor_property('falloff_distance', 3000.0)
sa.set_editor_property('attenuation', att)
lib.save_asset(sa_path)

da_path = AUDIO + '/DA_AudioSettings'
if not lib.does_asset_exist(da_path):
    tools.create_asset('DA_AudioSettings', AUDIO, unreal.BuzAudioSettings, unreal.DataAssetFactory())
da = unreal.load_asset(da_path)
da.set_editor_property('default_attenuation', sa)
lib.save_asset(da_path)

st = unreal.load_asset('/Game/Buzuliyet/UI/ST_UI')
for k, v in {'Set_Volume': 'Genel ses düzeyi', 'Set_MusicVolume': 'Müzik düzeyi', 'Set_EffectsVolume': 'Efekt düzeyi', 'Set_VoiceVolume': 'Replik düzeyi'}.items():
    unreal.BuzTextTools.set_string_table_entry(st, k, v)
lib.save_loaded_asset(st)
print('audio settings ready', da.get_editor_property('default_attenuation'))
