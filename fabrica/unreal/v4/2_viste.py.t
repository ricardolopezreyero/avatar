# RLR · Paso de la V4 en Unreal — Ricardo López Reyero
import sys, unreal, importlib
sys.path.insert(0, '/opt/avatar/circuito/o')
import taller, recetas; importlib.reload(taller); importlib.reload(recetas); M, A = taller.M, taller.A; R = recetas.CUATRO
c = unreal.load_asset('/Game/Avatares/%A%')
if not M.is_object_added_for_editing(c): taller.cierra_todo(); M.try_add_object_to_edit(c)
T = {x.get_actor_label(): x for x in A.get_all_level_actors()}
if 'est_persona' not in T: a = M.spawn_meta_human_actor(c); a.set_actor_label('est_persona'); T['est_persona'] = a
print([ (n, type(x).__name__) for n, x in T.items() if 'est' in n or 'Sky' in type(x).__name__])
e = c.eyes_settings
for lado in ('eye_left', 'eye_right'):
    o = e.get_editor_property(lado); w = o.get_editor_property('iris'); taller.pon(w, R['ojos']['iris']); o.set_editor_property('iris', w); e.set_editor_property(lado, o)
M.commit_eyes_settings(c, e)
k = c.internal_collection; G = taller.OPC + 'Grooms/Bindings/'
for h, w in (('Hair', 'Hair/WI_Hair_%P%'), ('Eyebrows', 'Eyebrows/WI_Eyebrows_%C%')): k.default_instance.set_single_slot_selection(slot_name=h, item_key=k.try_add_item_from_wardrobe_item(h, unreal.load_asset(G + w)))
M.assemble_for_preview(c); taller.tine(c, R)
if 'est_cielo' not in T: s = A.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 400)); s.set_actor_label('est_cielo'); T['est_cielo'] = s
s = T['est_cielo'].get_component_by_class(unreal.SkyLightComponent); s.set_mobility(unreal.ComponentMobility.MOVABLE); s.set_editor_property('source_type', unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP); s.set_editor_property('cubemap', unreal.load_asset('/Engine/EngineResources/GrayLightTextureCube') or unreal.load_asset('/Engine/EngineMaterials/DefaultCubemap')); s.set_editor_property('intensity', %S%); s.recapture_sky()
taller.luces(principal=8, relleno=9, contra=4, contra2=4, ancho=dict(principal=(300, 300), relleno=(300, 300), contra=(160, 200), contra2=(160, 200))); taller.camara(dist=210); taller.EAL.save_loaded_asset(c)
