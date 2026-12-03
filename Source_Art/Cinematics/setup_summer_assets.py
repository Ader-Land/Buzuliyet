"""Phase 8.B (editor, idempotent): the assets of the sunny town.
- imports T_Grass_D and T_RoadDry_D (gen_textures.py -- grass road_dry) next to the other surface textures
- imports the plane trees' summer canopies SM_N_PlaneLeaves_A/B/C (plane_leaves.py; no collision, no Nanite) with MI_S_Leaves
- places one instance actor per canopy (Town/Nature, Inst_PlaneLeaves_*) over every plane tree instance, tagged SummerOnly so the weather actor
  shows them only while the town is sunny. Re-run after place_nature.py moves the trees.
M_Terrain carries the summer layers (made once with Monolith build_material_graph, not by this script): SummerGroundAlbedo (T_Grass_D, ground
UVs) and SummerRoadAlbedo (T_RoadDry_D, road UVs) are lerped with the ground and road albedo by the existing MPC_World SnowAmount node (a new
CollectionParameter node needs its ParameterId, or the material fails to compile with no message); every texture sample uses the shared wrap
sampler."""
import os
import unreal

ART = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art"
TEX = '/Game/Buzuliyet/Environment/Textures'
NAT = '/Game/Buzuliyet/Environment/Nature'
MATS = '/Game/Buzuliyet/Environment/Materials'
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)

# ---- textures (albedo only: the summer layers reuse the ground and road normal maps)
tasks = []
for name in ('T_Grass_D', 'T_RoadDry_D'):
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', os.path.join(ART, 'Textures', 'Output', name + '.png'))
    t.set_editor_property('destination_path', TEX)
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', False)
    tasks.append(t)
tools.import_asset_tasks(tasks)
for name in ('T_Grass_D', 'T_RoadDry_D'):
    tex = unreal.load_asset('%s/%s' % (TEX, name))
    tex.set_editor_property('srgb', True)
    tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_DEFAULT)
    lib.save_asset(tex.get_path_name())

# ---- canopies
tasks = []
for letter in 'ABC':
    ui = unreal.FbxImportUI()
    ui.set_editor_property('import_mesh', True)
    ui.set_editor_property('import_as_skeletal', False)
    ui.set_editor_property('import_materials', False)
    ui.set_editor_property('import_textures', False)
    ui.set_editor_property('automated_import_should_detect_type', False)
    ui.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_STATIC_MESH)
    sm = ui.static_mesh_import_data
    sm.set_editor_property('import_uniform_scale', 1.0)
    sm.set_editor_property('combine_meshes', True)
    sm.set_editor_property('auto_generate_collision', False)
    sm.set_editor_property('build_nanite', False)
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', os.path.join(ART, 'Environment', 'Nature', 'FBX', 'SM_N_PlaneLeaves_%s.fbx' % letter))
    t.set_editor_property('destination_path', NAT)
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', False)
    t.set_editor_property('options', ui)
    tasks.append(t)
tools.import_asset_tasks(tasks)

MI = '%s/MI_S_Leaves' % MATS
if not lib.does_asset_exist(MI):
    tools.create_asset('MI_S_Leaves', MATS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
mi = unreal.load_asset(MI)
mel = unreal.MaterialEditingLibrary
mel.set_material_instance_parent(mi, unreal.load_asset('/Game/Buzuliyet/Environment/M_Surface'))
mel.set_material_instance_texture_parameter_value(mi, 'AlbedoTex', unreal.load_asset(TEX + '/T_Grass_D'))
mel.set_material_instance_texture_parameter_value(mi, 'NormalTex', unreal.load_asset(TEX + '/T_Ground_N'))
mel.set_material_instance_texture_parameter_value(mi, 'ORMTex', unreal.load_asset(TEX + '/T_Ground_ORM'))
mel.set_material_instance_vector_parameter_value(mi, 'Tint', unreal.LinearColor(1.15, 1.2, 0.95, 1.0))
for k, v in (('Tiling', 0.6), ('NormalStrength', 1.2), ('RoughnessScale', 1.0), ('SnowResponse', 0.0), ('IceResponse', 0.0)):
    mel.set_material_instance_scalar_parameter_value(mi, k, v)
lib.save_asset(MI)

for letter in 'ABC':
    path = '%s/SM_N_PlaneLeaves_%s' % (NAT, letter)
    mesh = unreal.load_asset(path)
    for i in range(len(mesh.static_materials)):
        mesh.set_material(i, mi)
    lib.save_asset(path)
    b = mesh.get_bounds().box_extent
    print(path, 'extent cm', round(b.x), round(b.y), round(b.z), 'tris', mesh.get_num_triangles(0))

# ---- placement over the trees
les.load_level('/Game/Buzuliyet/Maps/L_Town')
inst_cls = unreal.load_class(None, '/Script/Buzuliyet.BuzInstanceActor')
actors = eas.get_all_level_actors()
for a in actors:
    if a.get_actor_label().startswith('Inst_PlaneLeaves_'):
        eas.destroy_actor(a)
for letter in 'ABC':
    trees = [a for a in actors if a.get_actor_label() == 'Inst_Plane_' + letter]
    if not trees:
        continue
    hism = trees[0].get_components_by_class(unreal.InstancedStaticMeshComponent)[0]
    trs = [hism.get_instance_transform(i, True) for i in range(hism.get_instance_count())]
    a = eas.spawn_actor_from_class(inst_cls, unreal.Vector(0, 0, 0))
    a.set_actor_label('Inst_PlaneLeaves_' + letter)
    a.set_folder_path('Town/Nature')
    a.set_mesh(unreal.load_asset('%s/SM_N_PlaneLeaves_%s' % (NAT, letter)))
    a.add_instances_from_transforms(trs)
    a.set_collision_enabled_for_instances(False)
    a.tags = ['SummerOnly']
    a.set_actor_hidden_in_game(True)  # the game is winter; the weather actor shows them only for the sunny look
    print('Inst_PlaneLeaves_' + letter, len(trs))
les.save_current_level()
print('summer assets ready')
