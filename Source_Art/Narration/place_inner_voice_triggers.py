"""Phase 7.E (editor, idempotent): story-trigger zones for the place-bound inner thoughts (the square, the hospital, the workshop). Clears and rebuilds
Town/InnerVoice. The thoughts are DT_VoiceLines rows (setup_narration.py); a trigger fires once, by a position query, when its flag (if any) is set."""
import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world_ = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
V = unreal.Vector
FOLDER = 'Town/InnerVoice'
TRIGGER = unreal.load_class(None, '/Script/Buzuliyet.BuzStoryTrigger')

for a in eas.get_all_level_actors():
    if a.get_folder_path() == FOLDER:
        a.destroy_actor()


def ground_z(x, y, fallback):
    hit = unreal.SystemLibrary.line_trace_single(world_, V(x, y, 5000), V(x, y, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                 True, [], unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple() if hit else None
    return t[4].z if t and t[0] else fallback


def trigger(label, x, y, floor_z, extent, lines, required_flag=''):
    t = eas.spawn_actor_from_class(TRIGGER, V(x, y, floor_z + 100), unreal.Rotator(roll=0, pitch=0, yaw=0))
    t.set_editor_property('extent', V(*extent))
    t.set_editor_property('lines', lines)
    if required_flag:
        t.set_editor_property('required_flag', required_flag)
    t.set_actor_label(label)
    t.set_folder_path(FOLDER)
    print(label, round(x), round(y), round(floor_z))
    return t


# the square: the fountain stands at the origin
# (the trace at the origin would hit the fountain's top, so the paving is measured beside it)
trigger('InnerVoice_Square', 0.0, 0.0, ground_z(400.0, 0.0, 92.0), (600, 600, 220), ['Square_First'])
# hospital: just inside the sliding door, then deeper among the beds (only once the power is on)
trigger('InnerVoice_Hospital_Warm', 0.0, 10250.0, -287.0, (250, 260, 150), ['Hospital_Warm'], 'GeneratorOn')
trigger('InnerVoice_Hospital_Beds', -330.0, 10966.0, -287.0, (320, 320, 150), ['Hospital_Beds'], 'GeneratorOn')
# workshop: beside the unfinished tractor
trigger('InnerVoice_Workshop', 30790.0, 18060.0, -520.0, (420, 380, 150), ['Workshop_Inside'])

les.save_current_level()
print('inner voice triggers placed')
