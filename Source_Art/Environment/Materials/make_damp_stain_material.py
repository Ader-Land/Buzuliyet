"""M_DampStain (editor): a deferred decal for the faint water stains under the ceiling of old rooms. Opacity is a noisy band that is
strongest along the decal's top edge and runs out in ragged drips downwards; colour is a dull brown. No textures. Idempotent."""
import unreal

P = '/Game/Buzuliyet/Environment/Materials/M_DampStain'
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
    m = tools.create_asset('M_DampStain', '/Game/Buzuliyet/Environment/Materials', unreal.Material, unreal.MaterialFactoryNew())
m.set_editor_property('material_domain', unreal.MaterialDomain.MD_DEFERRED_DECAL)
m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)

X = lambda cls, x, y: mel.create_material_expression(m, cls, x, y)
uv = X(unreal.MaterialExpressionTextureCoordinate, -800, 0)
strength = X(unreal.MaterialExpressionScalarParameter, -800, 120)
strength.set_editor_property('parameter_name', 'Strength')
strength.set_editor_property('default_value', 0.6)
seed = X(unreal.MaterialExpressionScalarParameter, -800, 200)
seed.set_editor_property('parameter_name', 'Seed')
seed.set_editor_property('default_value', 0.0)

pos = X(unreal.MaterialExpressionCustom, -560, 0)
pos.set_editor_property('code', 'return float3(UV * float2(3.0, 2.2) + Seed * 5.7, 0.5);')
pos.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
pins = []
for n in ('UV', 'Seed'):
    ci = unreal.CustomInput()
    ci.set_editor_property('input_name', n)
    pins.append(ci)
pos.set_editor_property('inputs', pins)
mel.connect_material_expressions(uv, '', pos, 'UV')
mel.connect_material_expressions(seed, '', pos, 'Seed')

noise = X(unreal.MaterialExpressionNoise, -340, 0)
noise.set_editor_property('scale', 1.0)
noise.set_editor_property('levels', 4)
noise.set_editor_property('output_min', 0.0)
noise.set_editor_property('output_max', 1.0)
noise.set_editor_property('turbulence', True)
if not mel.connect_material_expressions(pos, '', noise, 'Position'):
    mel.connect_material_expressions(pos, '', noise, '')

shape = X(unreal.MaterialExpressionCustom, -100, 0)
shape.set_editor_property('code', """
float2 c = UV;
float band = saturate((N * 0.75 + 0.45) - c.y * 1.55);          // strongest at the top edge, drips run down through the noise
float side = saturate(1.0 - abs(c.x - 0.5) * 1.9);
float ring = saturate((N - 0.55) * 2.0) * saturate(1.0 - c.y * 1.1);   // darker tide marks inside the stain
return saturate(band * side * (0.7 + 0.5 * ring)) * Strength;
""")
shape.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT1)
pins = []
for n in ('UV', 'N', 'Strength'):
    ci = unreal.CustomInput()
    ci.set_editor_property('input_name', n)
    pins.append(ci)
shape.set_editor_property('inputs', pins)
mel.connect_material_expressions(uv, '', shape, 'UV')
mel.connect_material_expressions(noise, '', shape, 'N')
mel.connect_material_expressions(strength, '', shape, 'Strength')

color = X(unreal.MaterialExpressionConstant3Vector, -100, 200)
color.set_editor_property('constant', unreal.LinearColor(0.10, 0.075, 0.05, 1.0))
mel.connect_material_property(color, '', unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(shape, '', unreal.MaterialProperty.MP_OPACITY)
mel.recompile_material(m)
lib.save_asset(P)
print('M_DampStain built', mel.get_num_material_expressions(m))
