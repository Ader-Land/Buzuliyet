"""Puts the gas lamp on the family house's front window sill with a warm, faintly flickering light (editor). Idempotent.
The GDD makes this lamp the evidence that someone is inside; the door and the interior are handled in Phase 4."""
import unreal, json, math, os

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))
B = next(b for b in L['buildings'] if b['tag'] == 'FamilyHouse')
m = META[B['type']]
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Buzuliyet/Maps/L_Town')
for a in list(eas.get_all_level_actors()):
    if str(a.get_folder_path()) == 'Town/FamilyHouse' and a.get_actor_label().startswith('FamilyHouse_Lamp'):
        eas.destroy_actor(a)

# front windows sit at u = W*0.5 and W*0.83; the sill is 0.95 m high and the front wall's inner face is 0.3 m in
bx, by = m['W'] * 0.5 - m['W'] / 2, -(m['D'] / 2 - 0.3 - 0.12)
ang = math.radians(B['yaw'])
lx, ly = bx, -by
x = (B['x'] + lx * math.cos(ang) - ly * math.sin(ang)) * 100
y = (B['y'] + lx * math.sin(ang) + ly * math.cos(ang)) * 100
z = (B['z'] + 0.96) * 100

lamp = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=B['yaw']))
lamp.static_mesh_component.set_static_mesh(unreal.load_asset('/Game/Buzuliyet/Environment/Interiors/SM_I_GasLamp'))
lamp.set_actor_label('FamilyHouse_Lamp')
lamp.set_folder_path('Town/FamilyHouse')

light = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z + 14))
lc = light.get_component_by_class(unreal.PointLightComponent)
lc.set_editor_property('mobility', unreal.ComponentMobility.STATIONARY)
lc.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
lc.set_editor_property('intensity', 40.0)
lc.set_editor_property('light_color', unreal.Color(r=255, g=160, b=80, a=255))
lc.set_editor_property('attenuation_radius', 800.0)
lc.set_editor_property('source_radius', 4.0)
lc.set_editor_property('cast_shadows', True)
lc.set_editor_property('light_function_material', unreal.load_asset('/Game/Buzuliyet/Environment/Materials/M_LF_Flicker'))
light.set_actor_label('FamilyHouse_LampLight')
light.set_folder_path('Town/FamilyHouse')
les.save_current_level()
print('lamp at', x, y, z)
