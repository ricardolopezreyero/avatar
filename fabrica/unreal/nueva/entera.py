# RLR · Pone a la persona completa (cuerpo y cara en alta) y saca sus dos mallas — Ricardo López Reyero
# Dentro de Unreal. SAL/nombre dice a quién; deja cuerpo.glb y cara.glb en SAL y las mallas en unreal._v5 para posturas.py
import unreal
from molde import M, A
ch = unreal.load_asset(open(SAL + '/nombre').read()); M.is_object_added_for_editing(ch) or M.try_add_object_to_edit(ch)
for a in A.get_all_level_actors():
    if a.get_actor_label() == 'v5_entera': A.destroy_actor(a)
a = M.spawn_meta_human_actor(ch, True); a.set_actor_label('v5_entera'); a.set_actor_location(unreal.Vector(-600, 3000, 0), False, False)
unreal._v5 = {k.get_name(): k.get_skeletal_mesh_asset() for k in a.get_components_by_class(unreal.SkeletalMeshComponent)}; unreal._v5a = a
op = unreal.GLTFExportOptions(); op.set_editor_property('bake_material_inputs', unreal.GLTFMaterialBakeMode.DISABLED)
for n, f in (('Body', 'cuerpo'), ('Face', 'cara')): print('entera', f, unreal.GLTFExporter.export_to_gltf(unreal._v5[n], f'{SAL}/{f}.glb', op, set()) is not None)
