# RLR · Saca de Unreal los peinados de mujer: sus tarjetas y la foto de dónde hay hebra — Ricardo López Reyero
"""Se manda al Unreal abierto: ue peinados.py 200. Deja /opt/prueba/serie_m/pelo/NOMBRE.0.glb (y .1.glb si trae dos capas) y NOMBRE.png. Licencia de MetaHuman: no van al repositorio."""
import unreal, os
_RLR = "Ricardo López Reyero"
D = '/opt/prueba/serie_m/pelo'; os.makedirs(D, exist_ok=True); r = unreal.AssetRegistryHelpers.get_asset_registry(); P = '/MetaHumanCharacter/Optional/Grooms/GroomAssets/Hair/'
op = unreal.GLTFExportOptions(); op.set_editor_property('bake_material_inputs', unreal.GLTFMaterialBakeMode.DISABLED); op.set_editor_property('export_uniform_scale', 0.01); op.set_editor_property('default_level_of_detail', 0); op.set_editor_property('export_preview_mesh', False)
SI = 'L_AfroCurly L_MessyClumps L_Straight L_StraightBangs M_BobBangs M_BobCurly M_BobMessy M_BobSlick M_BobStraight M_Layered M_SideSweptFringe M_TwistedBraids S_BobLayered S_LowPonytail S_Pixie S_PulledBack S_Updo S_UpdoBraids S_UpdoBuns S_Cornrows'.split()
for d in r.get_assets_by_path(P[:-1], recursive=True, include_only_on_disk_assets=False):
    a = str(d.asset_name); k = str(d.asset_class_path.asset_name); n = a[5:].split('_Cards')[0]
    if n not in SI: continue
    if k == 'StaticMesh' and a.endswith('LOD0'): f = f"{D}/{n}.{a.split('Group')[1][0]}.glb"; os.path.exists(f) or print(n, 'malla', bool(unreal.GLTFExporter.export_to_gltf(d.get_asset(), f, op, set())))
    if k == 'Texture2D' and a.endswith('CardsAtlas_Attribute'):
        f = f'{D}/{n}.png'
        if not os.path.exists(f): t = unreal.AssetExportTask(); t.object = d.get_asset(); t.filename = f; t.automated = True; t.prompt = False; t.replace_identical = True; print(n, 'foto', unreal.Exporter.run_asset_export_task(t))
