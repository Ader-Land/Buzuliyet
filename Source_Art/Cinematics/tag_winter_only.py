"""Phase 8.B (editor, idempotent): tags everything that exists only in the frozen town with WinterOnly, so ABuzWeatherActor hides it while the
town is shown sunny (opening act 1, the epilogue's "before" shots). Whole actors (snow banks and drifts, icicles, frost panes, the snow sill, prints
in the snow, the ice barriers, the creek ice) get an actor tag; actors that keep a working part in summer (the frozen doors, the market shutter,
the garage doors) get the tag only on their ice components. Re-run after a placement script rebuilds one of these folders."""
import re
import unreal

TAG = 'WinterOnly'
WINTER_MESH = re.compile(r'(SnowBank|SnowDrift|SnowSill|Icicles|FrostPane|IceBarrier|Creek_Ice|DoorIce_|ShutterIce|GarageIce)', re.I)
WINTER_MAT = re.compile(r'^(M_Ice|MI_FootMark|MI_HandPrint)', re.I)
# actors whose ice is only a part of them: tag the component, never the whole door
PART_CLASSES = (unreal.BuzFrozenDoor, unreal.BuzShutter, unreal.BuzGarageDoor)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')


def is_winter(comp):
    mesh = comp.static_mesh
    if mesh and WINTER_MESH.search(mesh.get_name()):
        return True
    return any(m and WINTER_MAT.search(m.get_name()) for m in comp.get_materials())


actor_count = comp_count = 0
for a in eas.get_all_level_actors():
    label = a.get_actor_label()
    tags = [str(t) for t in a.tags if str(t) != TAG]
    comps = a.get_components_by_class(unreal.StaticMeshComponent)
    winter = [c for c in comps if is_winter(c)]
    if isinstance(a, PART_CLASSES):
        for c in comps:
            ctags = [str(t) for t in c.component_tags if str(t) != TAG]
            if c in winter:
                ctags.append(TAG)
                comp_count += 1
            c.set_editor_property('component_tags', ctags)
        a.tags = tags
        continue
    whole = (winter and len(winter) == len(comps)) or label.startswith('HandPrint_') or label == 'BootPrints'
    if whole:
        tags.append(TAG)
        actor_count += 1
    a.tags = tags
les.save_current_level()
print('WinterOnly: %d actors, %d components' % (actor_count, comp_count))
