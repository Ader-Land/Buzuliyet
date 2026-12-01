"""M_FireGlow (editor): the stove's mica window. Dark iron-brown when cold; the emissive is a flame colour times the scalar parameter
GlowIntensity, which ABuzFireSource drives every tick (0 when the fire is out, flickering around GlowIntensity while it burns).
The material is assigned to the 'Light' slot of SM_Item_Stove (slot name BI_Light after import) and ABuzFireSource.GlowSlotName points at it.
Idempotent (rebuilds the graph in place)."""
import unreal

P = '/Game/Buzuliyet/Survival/M_FireGlow'
lib = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

if lib.does_asset_exist(P):
    m = unreal.load_asset(P)
    for _ in range(20):
        if mel.get_num_material_expressions(m) == 0:
            break
        mel.delete_all_material_expressions(m)
else:
    m = tools.create_asset('M_FireGlow', '/Game/Buzuliyet/Survival', unreal.Material, unreal.MaterialFactoryNew())
X = lambda cls, x, y: mel.create_material_expression(m, cls, x, y)

glow = X(unreal.MaterialExpressionScalarParameter, -600, 100)
glow.set_editor_property('parameter_name', 'GlowIntensity')
glow.set_editor_property('default_value', 0.0)
hot = X(unreal.MaterialExpressionConstant3Vector, -600, 220)
hot.set_editor_property('constant', unreal.LinearColor(1.0, 0.36, 0.07, 1.0))
emissive = X(unreal.MaterialExpressionMultiply, -300, 160)
mel.connect_material_expressions(hot, '', emissive, 'A')
mel.connect_material_expressions(glow, '', emissive, 'B')
base = X(unreal.MaterialExpressionConstant3Vector, -300, -60)
base.set_editor_property('constant', unreal.LinearColor(0.10, 0.045, 0.02, 1.0))
rough = X(unreal.MaterialExpressionConstant, -300, 20)
rough.set_editor_property('r', 0.55)
mel.connect_material_property(base, '', unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(rough, '', unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(emissive, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
mel.recompile_material(m)
lib.save_asset(P)

# put it on the stove mesh and tell every fire that uses the mesh which slot glows
sm = unreal.load_asset('/Game/Buzuliyet/Environment/Items/SM_Item_Stove')
slot = None
for i, s in enumerate(list(sm.static_materials)):
    n = str(s.material_slot_name)
    if n.endswith('Light'):
        sm.set_material(i, m)
        slot = n
lib.save_asset('/Game/Buzuliyet/Environment/Items/SM_Item_Stove')
print('M_FireGlow ready, slot', slot)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

count = 0
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.BuzFireSource):
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        if c and c.static_mesh and c.static_mesh.get_name() == 'SM_Item_Stove':
            a.set_editor_property('glow_slot_name', slot)
            # the flame light sits in front of the fire door (+X of the stove): inside the iron body it was shadowed by its own stove
            a.get_component_by_class(unreal.PointLightComponent).set_editor_property('relative_location', unreal.Vector(34, 0, 48))
            # reach further into the room (was 500 cm: only the stove corner lit at night)
            a.get_component_by_class(unreal.PointLightComponent).set_editor_property('attenuation_radius', 900.0)
            count += 1
print('fires updated', count)
