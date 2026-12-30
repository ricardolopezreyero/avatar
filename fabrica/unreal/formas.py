# RLR · saca cara, cuerpo y tarjetas de pelo sin recalcular materiales
import unreal, os
D = '/opt/avatar/web/characters/una/01-glb'; r = unreal.AssetRegistryHelpers.get_asset_registry(); r.scan_paths_synchronous(['/Game/Armada'], True)
op = unreal.GLTFExportOptions(); op.set_editor_property('bake_material_inputs', unreal.GLTFMaterialBakeMode.DISABLED)
for n, v in dict(export_morph_targets=False, export_vertex_skin_weights=True, export_uniform_scale=0.01, default_level_of_detail=0, export_preview_mesh=False).items():
    try: op.set_editor_property(n, v)
    except Exception as x: print('op', n)
for d in r.get_assets_by_path('/Game/Armada/Una', recursive=True, include_only_on_disk_assets=False):
    n = str(d.asset_name); k = str(d.asset_class_path.asset_name)
    if k == 'SkeletalMesh' or (k == 'StaticMesh' and n.endswith('LOD0')):
        f = D + '/' + ('ropa_sola' if 'Outfits' in n else n) + '.glb'; print(n, bool(unreal.GLTFExporter.export_to_gltf(d.get_asset(), f, op, set())), os.path.getsize(f))
import json
P = {}
for d in r.get_assets_by_path('/Game/Armada/Una', recursive=True, include_only_on_disk_assets=False):
    if 'MaterialInstance' in str(d.asset_class_path.asset_name):
        m = d.get_asset(); P[str(d.asset_name)] = dict(e={str(q.parameter_info.name): q.parameter_value for q in m.scalar_parameter_values}, v={str(q.parameter_info.name): list(q.parameter_value.to_tuple()) for q in m.vector_parameter_values}, t={str(q.parameter_info.name): q.parameter_value.get_name() if q.parameter_value else None for q in m.texture_parameter_values})
json.dump(P, open(D + '/materiales.json', 'w'), indent=1); print('materiales', len(P))
