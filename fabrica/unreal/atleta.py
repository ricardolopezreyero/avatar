# RLR · Mismo molde, cuerpo más atlético: copia numerada de la persona y cambia sólo medidas — Ricardo López Reyero
import unreal, sys, os
sys.path.insert(0, '/opt/avatar/circuito/o')
import taller; taller.cierra_todo(); M, EAL = taller.M, unreal.EditorAssetLibrary
ORIGEN, DESTINO = '/Game/Avatares/Una_003', '/Game/Avatares/Una_004'
MED = {'Chest': 91.5, 'Underbust': 70.5, 'Waist': 60.5, 'Hip': 96.5, 'High Hip': 75.5, 'Thigh': 54.5, 'Calf': 36.3, 'Bicep': 28.0, 'Forearm': 23.4, 'Muscularity': 1.75, 'Fat': -1.55}
c = unreal.load_asset(DESTINO) if EAL.does_asset_exist(DESTINO) else EAL.duplicate_asset(ORIGEN, DESTINO)
print('abre', M.try_add_object_to_edit(c)); L = []
for m in M.get_body_constraints(c):
    if str(m.name) in MED: m.is_active = True; m.target_measurement = MED[str(m.name)]
    L.append(m)
M.set_body_constraints(c, L); M.commit_body_state(c); print('armable', M.can_build_meta_human(c, True), 'estado', c.has_high_resolution_textures)
print('guardado', EAL.save_asset(DESTINO, only_if_is_dirty=False))
a = M.spawn_meta_human_actor(c, True); op = unreal.GLTFExportOptions(); op.set_editor_property('bake_material_inputs', unreal.GLTFMaterialBakeMode.DISABLED)
for k in a.get_components_by_class(unreal.SkeletalMeshComponent):
    s = k.get_skeletal_mesh_asset()
    if s: f = '/opt/avatar/salida/v4_%s.glb' % k.get_name(); print(k.get_name(), s.get_name(), unreal.GLTFExporter.export_to_gltf(s, f, op, set()) is not None, os.path.getsize(f))
taller.A.destroy_actor(a)
