"""Phase 7.F (editor, idempotent): the townspeople's five voice recorders and three written notes. Clears and rebuilds Town/Testimony.
The market ledger and the doctor's clipboard were dressing (StaticMeshActors); they are replaced by readable ABuzNote actors at the same spot.
Everything stands on the surface found by a line trace, so the props sit on the counters and desks as they are in the level."""
import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world_ = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
V = unreal.Vector
FOLDER = 'Town/Testimony'
RECORDER = unreal.load_class(None, '/Script/Buzuliyet.BuzVoiceRecorder')
NOTE = unreal.load_class(None, '/Script/Buzuliyet.BuzNote')
IT = '/Game/Buzuliyet/Environment/Items/'

for a in eas.get_all_level_actors():
    if a.get_folder_path() == FOLDER or a.get_actor_label() in ('Market_Ledger', 'Hospital_Clipboard_Desk_A'):
        a.destroy_actor()


def surface_z(x, y, z_hint):
    """Top surface under (x, y) searched from just above the expected height, so a ceiling or a shelf above does not answer."""
    hit = unreal.SystemLibrary.line_trace_single(world_, V(x, y, z_hint + 60), V(x, y, z_hint - 200), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                 True, [], unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple() if hit else None
    return t[4].z if t and t[0] else z_hint


def place(cls, label, x, y, z_hint, yaw, trace=True):
    # the reception counter has no collision (dressing), so its height is given instead of traced
    z = surface_z(x, y, z_hint) if trace else z_hint
    a = eas.spawn_actor_from_class(cls, V(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    print(label, round(x), round(y), round(z), '(hint', round(z_hint), ')')
    return a


def recorder(label, x, y, z_hint, yaw, lines, trace=True):
    r = place(RECORDER, label, x, y, z_hint, yaw, trace)
    r.set_editor_property('message_lines', lines)
    r.set_editor_property('flag_when_heard', 'None')
    return r


def note(label, x, y, z_hint, yaw, mesh, title, body):
    n = place(NOTE, label, x, y, z_hint, yaw)
    n.get_component_by_class(unreal.StaticMeshComponent).set_static_mesh(unreal.load_asset(IT + mesh))
    n.set_editor_property('title_key', title)
    n.set_editor_property('body_key', body)
    return n


# market: the grocer's ledger on the counter where it lay, his recorder beside the till; a customer's recorder dropped among the debris
note('Testimony_Note_Shop', 660, -5045, 343, 100, 'SM_Item_Ledger', 'Note_Shop_Title', 'Note_Shop_Body')
recorder('Testimony_Rec_Shop', 660, -5180, 343, 95, ['Rec_Shop_1', 'Rec_Shop_2', 'Rec_Shop_3'])
recorder('Testimony_Rec_Customer', 120, -5330, 240, 30, ['Rec_Customer_1', 'Rec_Customer_2'])
# hospital: the doctor's report and recorder on her desk, the nurse's recorder at the reception
note('Testimony_Note_Hospital', 320, 10760, -209, -100, 'SM_Item_Clipboard', 'Note_Hospital_Title', 'Note_Hospital_Body')
recorder('Testimony_Rec_Doctor', 375, 10790, -209, -95, ['Rec_Doctor_1', 'Rec_Doctor_2', 'Rec_Doctor_3'])
recorder('Testimony_Rec_Nurse', -420, 10322, -177, -80, ['Rec_Nurse_1', 'Rec_Nurse_2'], trace=False)
# workshop: the mechanic's notebook and recorder on the small desk with the blade pin (not on the assembly bench: its interaction box would hide them)
note('Testimony_Note_Workshop', 31305, 18778, -444, -90, 'SM_Item_Ledger', 'Note_Workshop_Title', 'Note_Workshop_Body')
recorder('Testimony_Rec_Mechanic', 31308, 18830, -444, -85, ['Rec_Mechanic_1', 'Rec_Mechanic_2'])

les.save_current_level()
print('testimony placed')
