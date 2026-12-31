# RLR · Saca de Unreal los demás peinados de hombre para la segunda serie — Ricardo López Reyero
"""Se manda al Unreal abierto: ue peinados300.py 90. Deja /opt/prueba/serie_h3/pelo/NOMBRE.N.glb y NOMBRE.png (licencia de MetaHuman: no van al repositorio)."""
import unreal, os
_RLR = "Ricardo López Reyero"
D = '/opt/prueba/serie_h3/pelo'; r = unreal.AssetRegistryHelpers.get_asset_registry(); SI = dict(Hair_M_FauxMohawk='FauxMohawk', Hair_M_Mohawk='Mohawk')
op = unreal.GLTFExportOptions(); op.set_editor_property('bake_material_inputs', unreal.GLTFMaterialBakeMode.DISABLED); op.set_editor_property('export_uniform_scale', 0.01); op.set_editor_property('default_level_of_detail', 0); op.set_editor_property('export_preview_mesh', False)
for c, n in SI.items():
    P = '/MetaHumanCharacter/Optional/Grooms/GroomAssets/Hair/' + c; r.scan_paths_synchronous([P], True)
    for d in r.get_assets_by_path(P, recursive=True, include_only_on_disk_assets=False):
        a = str(d.asset_name); k = str(d.asset_class_path.asset_name)
        if k == 'StaticMesh' and a.endswith('LOD0') and 'Group' in a: f = f"{D}/{n}.{a.split('Group')[1][0]}.glb"; print(n, a, bool(unreal.GLTFExporter.export_to_gltf(d.get_asset(), f, op, set())))
        if k == 'Texture2D' and a.endswith('CardsAtlas_Attribute'):
            t = unreal.AssetExportTask(); t.object = d.get_asset(); t.filename = f'{D}/{n}.png'; t.automated = True; t.prompt = False; t.replace_identical = True; print(n, 'foto', unreal.Exporter.run_asset_export_task(t))
