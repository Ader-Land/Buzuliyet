"""M_Snowfall (editor): falling snow drawn by SM_SnowVolume. Idempotent (rebuilds the graph).
World position offset (vertex): each card's local position is a seed in a 1 m cube; it is scaled to the snow box,
moved by fall speed, drift and a little sway, wrapped into the box around the camera (so flakes stay fixed in the
world while the player walks) and turned to face the camera. Cards above the density cut-off collapse to nothing.
Opacity (pixel): soft disc, faded right in front of the lens and towards the box edge.
Parameters driven by ABuzWeatherActor: Density, FallSpeed, FlakeSize, Drift."""
import unreal

P = '/Game/Buzuliyet/Weather/M_Snowfall'
lib = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

if lib.does_asset_exist(P):
    m = unreal.load_asset(P)
    # one call only removes part of the graph (it walks the list while deleting), so repeat until it is empty
    for _ in range(20):
        if mel.get_num_material_expressions(m) == 0:
            break
        mel.delete_all_material_expressions(m)
else:
    m = tools.create_asset('M_Snowfall', '/Game/Buzuliyet/Weather', unreal.Material, unreal.MaterialFactoryNew())
m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL)
m.set_editor_property('two_sided', True)
# without velocity, temporal upscaling smears the moving flakes into rain-like streaks
m.set_editor_property('output_translucent_velocity', True)

X = lambda cls, x, y: mel.create_material_expression(m, cls, x, y)


def scalar(name, value, y):
    e = X(unreal.MaterialExpressionScalarParameter, -900, y)
    e.set_editor_property('parameter_name', name)
    e.set_editor_property('default_value', value)
    return e


def custom(code, inputs, out_type, x, y, desc):
    e = X(unreal.MaterialExpressionCustom, x, y)
    e.set_editor_property('code', code)
    e.set_editor_property('output_type', out_type)
    e.set_editor_property('description', desc)
    pins = []
    for n in inputs:
        ci = unreal.CustomInput()
        ci.set_editor_property('input_name', n)
        pins.append(ci)
    e.set_editor_property('inputs', pins)
    return e


seed = X(unreal.MaterialExpressionPreSkinnedPosition, -900, -600)      # the card's local (mesh-space) position
uv0 = X(unreal.MaterialExpressionTextureCoordinate, -900, -500)
uv1 = X(unreal.MaterialExpressionTextureCoordinate, -900, -420)
uv1.set_editor_property('coordinate_index', 1)
cam = X(unreal.MaterialExpressionCameraPositionWS, -900, -340)
vpos = X(unreal.MaterialExpressionWorldPosition, -900, -260)
vpos.set_editor_property('world_position_shader_offset', unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
time = X(unreal.MaterialExpressionTime, -900, -180)
density = scalar('Density', 0.35, -100)
fall = scalar('FallSpeed', 90.0, -20)
size = scalar('FlakeSize', 2.0, 60)
box_xy = scalar('BoxXY', 1600.0, 140)
box_z = scalar('BoxZ', 900.0, 220)
sway = scalar('Sway', 20.0, 300)
drift = X(unreal.MaterialExpressionVectorParameter, -900, 380)
drift.set_editor_property('parameter_name', 'Drift')
drift.set_editor_property('default_value', unreal.LinearColor(40, 0, 0, 0))
opacity = scalar('Opacity', 0.85, 520)
depth = X(unreal.MaterialExpressionPixelDepth, -900, 600)

WPO = """
float3 B = float3(BoxXY, BoxXY, BoxZ);
// use the exact card centre: the corners sit +-0.5 cm apart in the 1 m seed cube, which becomes 12-24 cm once scaled
// to the snow box (tall streaks), and corners wrapping apart stretched a card across the whole box.
// The importer flips V (UE v = 1 - Blender v), hence the + on z.
float3 centre = Seed - float3(Corner.x - 0.5, 0.0, 0.5 - Corner.y);
float3 s = centre / 100.0 + 0.5;
float spd = Fall * (0.75 + 0.5 * Rand.x);
float t = T;
float3 p = s * B + float3(Drift.x, Drift.y, -spd) * t;
p.x += sin(t * 0.9 + Rand.y * 6.2831) * Sway;
p.y += cos(t * 0.7 + Rand.x * 6.2831) * Sway;
float3 rel = p - Cam;
rel = (frac(rel / B) - 0.5) * B;
float keep = Rand.y < Density ? 1.0 : 0.0;
// shrink to nothing near the box faces, so the jump to the far side never shows (or smears) as a streak
float3 r = abs(rel / B);
float edge = saturate((0.5 - r.x) * 12.0) * saturate((0.5 - r.y) * 12.0) * saturate((0.5 - r.z) * 12.0);
float storm = saturate((Density - 0.6) * 2.5);          // density above the calm value means a storm is blowing
float sz = Size * (0.6 + 0.8 * Rand.x) * keep * edge * (1.0 + 0.6 * storm);
float2 c = Corner - 0.5;
float3 world = Cam + rel + (c.x * ResolvedView.ViewRight - c.y * ResolvedView.ViewUp) * sz;
return world - VPos;
"""
wpo = custom(WPO, ['Seed', 'Corner', 'Rand', 'Cam', 'VPos', 'T', 'Density', 'Fall', 'Size', 'BoxXY', 'BoxZ', 'Sway', 'Drift'],
             unreal.CustomMaterialOutputType.CMOT_FLOAT3, -400, -300, 'Snow card placement')
for name, src in (('Seed', seed), ('Corner', uv0), ('Rand', uv1), ('Cam', cam), ('VPos', vpos), ('T', time), ('Density', density),
                  ('Fall', fall), ('Size', size), ('BoxXY', box_xy), ('BoxZ', box_z), ('Sway', sway), ('Drift', drift)):
    mel.connect_material_expressions(src, '', wpo, name)

OPA = """
float2 c = UV - 0.5;
float d = saturate(1.0 - length(c) * 2.0);
float nearFade = saturate((Depth - 15.0) / 40.0);
float farFade = saturate((FarDist - Depth) / 400.0);
return d * d * nearFade * farFade * Opacity;
"""
far = scalar('FadeDistance', 750.0, 680)
opa = custom(OPA, ['UV', 'Depth', 'FarDist', 'Opacity'], unreal.CustomMaterialOutputType.CMOT_FLOAT1, -400, 500, 'Soft flake disc')
for name, src in (('UV', uv0), ('Depth', depth), ('FarDist', far), ('Opacity', opacity)):
    mel.connect_material_expressions(src, '', opa, name)

color = X(unreal.MaterialExpressionConstant3Vector, -400, 300)
color.set_editor_property('constant', unreal.LinearColor(0.95, 0.97, 1.0, 1.0))
mel.connect_material_property(wpo, '', unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
mel.connect_material_property(opa, '', unreal.MaterialProperty.MP_OPACITY)
mel.connect_material_property(color, '', unreal.MaterialProperty.MP_BASE_COLOR)
# a faint self-light so flakes read at all (low enough not to glow at night), stronger in a storm so the driving
# snow still shows inside the whiteout fog
glow_amt = custom('return 0.12 + 0.6 * saturate((Density - 0.6) * 2.5);', ['Density'], unreal.CustomMaterialOutputType.CMOT_FLOAT1,
                  -400, 420, 'Flake self-light')
mel.connect_material_expressions(density, '', glow_amt, 'Density')
glow = X(unreal.MaterialExpressionMultiply, -200, 380)
mel.connect_material_expressions(color, '', glow, 'A')
mel.connect_material_expressions(glow_amt, '', glow, 'B')
mel.connect_material_property(glow, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
mel.recompile_material(m)
lib.save_asset(P)
print('M_Snowfall built')
