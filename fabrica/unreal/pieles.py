# RLR · saca en PNG las pieles horneadas de la persona armada
import unreal, os
D = '/opt/avatar/web/characters/una/pieles'; os.makedirs(D, exist_ok=True)
r = unreal.AssetRegistryHelpers.get_asset_registry(); n = 0
for d in r.get_assets_by_path('/Game/Armada/Una', recursive=True, include_only_on_disk_assets=False):
    p = str(d.package_name)
    if str(d.asset_class_path.asset_name) != 'Texture2D' or '/Baked/' not in p or 'LOD3' in p or 'LOD5' in p or 'LOD4' in p: continue
    x = d.get_asset(); t = unreal.AssetExportTask(); t.object = x; t.filename = D + '/' + str(d.asset_name) + '.png'; t.automated = True; t.prompt = False; t.replace_identical = True
    print(d.asset_name, x.blueprint_get_size_x(), unreal.Exporter.run_asset_export_task(t)); n += 1
