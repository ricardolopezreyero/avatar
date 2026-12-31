# RLR · Saca de Unreal los peinados cortos de hombre: sus tarjetas y la foto de dónde hay hebra — Ricardo López Reyero
"""Se manda al Unreal abierto: ue peinados.py 90. Deja /opt/prueba/serie_h/pelo/NOMBRE.glb y NOMBRE.Hair_S_NOMBRE_CardsAtlas_Attribute.png (licencia de MetaHuman: no van al repositorio)."""
import unreal, os
_RLR = "Ricardo López Reyero"
D = '/opt/prueba/serie_h/pelo'; os.makedirs(D, exist_ok=True); r = unreal.AssetRegistryHelpers.get_asset_registry()
op = unreal.GLTFExportOptions(); op.set_editor_property('bake_material_inputs', unreal.GLTFMaterialBakeMode.DISABLED); op.set_editor_property('export_uniform_scale', 0.01); op.set_editor_property('default_level_of_detail', 0); op.set_editor_property('export_preview_mesh', False)
for n in 'Messy SweptUp Casual Clean SideSweptFringe SlickBack BrushCut CurlyFade Coil AfroFade'.split():
    P = '/MetaHumanCharacter/Optional/Grooms/GroomAssets/Hair/Hair_S_' + n; r.scan_paths_synchronous([P], True)
    for d in r.get_assets_by_path(P, recursive=True, include_only_on_disk_assets=False):
        a = str(d.asset_name); k = str(d.asset_class_path.asset_name)
        if k == 'StaticMesh' and a.endswith('CardsMesh_Group0_LOD0'): print(n, 'malla', bool(unreal.GLTFExporter.export_to_gltf(d.get_asset(), f'{D}/{n}.glb', op, set())))
        if k == 'Texture2D' and a.endswith('CardsAtlas_Attribute'):
            t = unreal.AssetExportTask(); t.object = d.get_asset(); t.filename = f'{D}/{n}.{a}.png'; t.automated = True; t.prompt = False; t.replace_identical = True; print(n, 'foto', unreal.Exporter.run_asset_export_task(t))
