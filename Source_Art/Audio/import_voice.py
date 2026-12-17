"""Editor, idempotent: imports Voice/<LineId>.wav (convert_voice.py) as SoundWaves /Game/Buzuliyet/Audio/Voice/SW_VO_<LineId> and points the Sound
column of the matching DT_VoiceLines rows at them; every other column is left as it is. Lines without a WAV stay silent subtitles."""
import csv
import glob
import io
import os
import unreal

ROOT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Source_Art', 'Audio', 'Voice')
DST = '/Game/Buzuliyet/Audio/Voice'
DT = '/Game/Buzuliyet/Narration/DT_VoiceLines'
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary

files = sorted(glob.glob(os.path.join(ROOT, '*.wav')))
tasks = []
for f in files:
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', f)
    t.set_editor_property('destination_path', DST)
    t.set_editor_property('destination_name', 'SW_VO_' + os.path.splitext(os.path.basename(f))[0])
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', False)
    tasks.append(t)
tools.import_asset_tasks(tasks)

sounds = {}
for f in files:
    line = os.path.splitext(os.path.basename(f))[0]
    path = '%s/SW_VO_%s' % (DST, line)
    if not lib.does_asset_exist(path):
        raise RuntimeError('import failed: ' + line)
    lib.save_asset(path)
    sounds[line] = '%s.SW_VO_%s' % (path, line)

dt = unreal.load_asset(DT)
exported = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)
if isinstance(exported, tuple):
    exported = exported[-1]
rows = list(csv.reader(io.StringIO(exported)))
column = rows[0].index('Sound')
filled = 0
for row in rows[1:]:
    if row and row[0] in sounds:
        row[column] = sounds[row[0]]
        filled += 1
if filled != len(sounds):
    raise RuntimeError('WAV files without a row: %s' % sorted(set(sounds) - {r[0] for r in rows[1:] if r}))
out = io.StringIO()
csv.writer(out, lineterminator='\n').writerows(rows)
if not unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue()):
    raise RuntimeError('DT_VoiceLines could not be refilled')
lib.save_asset(DT)
print('voice clips imported:', len(sounds), '| rows:', len(rows) - 1)
