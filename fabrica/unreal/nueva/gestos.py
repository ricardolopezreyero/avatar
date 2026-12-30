# RLR · Copia la cara de la mujer nueva en cada uno de los 52 gestos, tal como la mueve Unreal — Ricardo López Reyero
import unreal, os, struct, json, sys
import taller, molde; M, A = taller.M, taller.A
D = SAL + '/gestos'; os.makedirs(D, exist_ok=True); [os.remove(D + '/' + f) for f in os.listdir(D)]
ch = unreal.load_asset(open(SAL + '/nombre').read()); M.is_object_added_for_editing(ch) or M.try_add_object_to_edit(ch)
e = M.spawn_meta_human_actor(ch, True); e.set_actor_label('v5_entera'); e.set_actor_location(unreal.Vector(-600, 3000, 0), False, False); malla = {k.get_name(): k.get_skeletal_mesh_asset() for k in e.get_components_by_class(unreal.SkeletalMeshComponent)}['Face']
op = unreal.GLTFExportOptions(); op.set_editor_property('bake_material_inputs', unreal.GLTFMaterialBakeMode.DISABLED); print('cara', unreal.GLTFExporter.export_to_gltf(malla, SAL + '/cara.glb', op, set()) is not None)
s = unreal.load_asset('/MetaHumanCharacter/Face/ARKit/AS_MetaHuman_ARKit_Mapping'); N = [str(n) for n in unreal.load_asset('/MetaHumanCharacter/Face/ARKit/PA_MetaHuman_ARKit_Mapping').get_pose_names()][:52]
a = A.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, 3000, 0)); a.set_actor_label('rlr_cara'); c = a.skeletal_mesh_component; c.set_skinned_asset_and_update(malla)
c.set_override_post_process_anim_bp(unreal.load_asset('/Game/ArmadaCuatro/Cuatro/Face/SKM_Cuatro_003_FaceMesh').get_editor_property('post_process_anim_blueprint'), True); c.set_forced_lod(1); c.set_update_animation_in_editor(True)
c.set_editor_property('visibility_based_anim_tick_option', unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES); c.override_animation_data(s, False, False, 0., 0.)
E = dict(i=0, k=0, err=0); G, Q, L = unreal.GeometryScript_SceneUtils, unreal.GeometryScript_MeshQueries, unreal.GeometryScript_List; op = unreal.GeometryScriptCopyMeshFromComponentOptions()
for n in ('want_normals', 'want_tangents', 'want_instance_colors'):
    try: op.set_editor_property(n, False)
    except Exception: pass


def paso(dt):
    try:
        i = E['i']
        if E['k'] == 0: c.set_position(i / 24., False)
        E['k'] += 1
        if E['k'] < 4: return
        m = unreal.DynamicMesh(); G.copy_mesh_from_component(c, m, op, False); v = next(q for q in Q.get_all_vertex_positions(m, False) if isinstance(q, unreal.GeometryScriptVectorList)); P = L.convert_vector_list_to_array(v)
        with open(f'{D}/{i:02d}_{N[i]}.bin', 'wb') as f: f.write(b''.join(struct.pack('<3f', p.x, p.y, p.z) for p in P))
        E['i'] += 1; E['k'] = 0
    except Exception as x: open(D + '/error.txt', 'a').write(repr(x) + '\n'); E['err'] += 1; E['k'] = 0
    if E['i'] >= len(N) or E['err'] > 2: unreal.unregister_slate_post_tick_callback(H); A.destroy_actor(a); A.destroy_actor(e); open(D + '/listo', 'w').write('ok')
H = unreal.register_slate_post_tick_callback(paso); print('gestos', len(N))
