"""M_BreathPuff (editor): one wisp of breath vapour on a camera-facing card (UBuzBreathComponent turns the card).
Soft radial falloff broken up by slowly drifting noise, faded where the card cuts into a surface (depth fade) and right
in front of the lens. Per-puff parameters: Opacity, Seed. Idempotent (rebuilds the graph in place)."""
import unreal

P = '/Game/Buzuliyet/Survival/M_BreathPuff'
lib = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

if lib.does_asset_exist(P):
    m = unreal.load_asset(P)
    for _ in range(20):          # one call only clears part of the graph
        if mel.get_num_material_expressions(m) == 0:
            break
        mel.delete_all_material_expressions(m)
else:
    m = tools.create_asset('M_BreathPuff', '/Game/Buzuliyet/Survival', unreal.Material, unreal.MaterialFactoryNew())
m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL)
m.set_editor_property('two_sided', True)
# no translucent velocity: it writes depth and the depth fade below needs to read it (the slow puffs barely smear)
m.set_editor_property('output_translucent_velocity', False)

X = lambda cls, x, y: mel.create_material_expression(m, cls, x, y)


def scalar(name, value, y):
    e = X(unreal.MaterialExpressionScalarParameter, -900, y)
    e.set_editor_property('parameter_name', name)
    e.set_editor_property('default_value', value)
    return e


uv = X(unreal.MaterialExpressionTextureCoordinate, -900, -200)
time = X(unreal.MaterialExpressionTime, -900, -120)
seed = scalar('Seed', 0.0, -40)
opacity = scalar('Opacity', 0.2, 40)
depth = X(unreal.MaterialExpressionPixelDepth, -900, 120)

# noise sample position: card UV, a per-puff offset and a slow drift so the wisp curls while it lives
pos = X(unreal.MaterialExpressionCustom, -650, -160)
pos.set_editor_property('code', 'return float3(UV * 2.2 + Seed * 7.31, T * 0.35 + Seed * 3.7);')
pos.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
pos.set_editor_property('description', 'Noise position')
pins = []
for n in ('UV', 'T', 'Seed'):
    ci = unreal.CustomInput()
    ci.set_editor_property('input_name', n)
    pins.append(ci)
pos.set_editor_property('inputs', pins)
for n, src in (('UV', uv), ('T', time), ('Seed', seed)):
    mel.connect_material_expressions(src, '', pos, n)

noise = X(unreal.MaterialExpressionNoise, -400, -160)
noise.set_editor_property('scale', 1.0)
noise.set_editor_property('levels', 3)
noise.set_editor_property('output_min', 0.0)
noise.set_editor_property('output_max', 1.0)
noise.set_editor_property('turbulence', True)
if not mel.connect_material_expressions(pos, '', noise, 'Position'):
    mel.connect_material_expressions(pos, '', noise, '')

soft = X(unreal.MaterialExpressionDepthFade, -400, 60)
soft.set_editor_property('fade_distance_default', 12.0)

shape = X(unreal.MaterialExpressionCustom, -150, -40)
shape.set_editor_property('code', """
float2 c = UV - 0.5;
float r = saturate(1.0 - length(c) * 2.0);
float body = r * r * (3.0 - 2.0 * r);
float wisp = saturate(body * 1.7 - (1.0 - N) * 0.9);
float lens = saturate((Depth - 8.0) / 18.0);
return wisp * lens * Soft * Opacity;
""")
shape.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT1)
shape.set_editor_property('description', 'Vapour wisp opacity')
pins = []
for n in ('UV', 'N', 'Depth', 'Soft', 'Opacity'):
    ci = unreal.CustomInput()
    ci.set_editor_property('input_name', n)
    pins.append(ci)
shape.set_editor_property('inputs', pins)
for n, src in (('UV', uv), ('N', noise), ('Depth', depth), ('Soft', soft), ('Opacity', opacity)):
    mel.connect_material_expressions(src, '', shape, n)

color = X(unreal.MaterialExpressionConstant3Vector, -150, 200)
color.set_editor_property('constant', unreal.LinearColor(0.86, 0.89, 0.93, 1.0))
glow = X(unreal.MaterialExpressionMultiply, 50, 260)
glow.set_editor_property('const_b', 0.06)
mel.connect_material_expressions(color, '', glow, 'A')
mel.connect_material_property(color, '', unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(glow, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
mel.connect_material_property(shape, '', unreal.MaterialProperty.MP_OPACITY)
mel.recompile_material(m)
lib.save_asset(P)
print('M_BreathPuff built', mel.get_num_material_expressions(m))
