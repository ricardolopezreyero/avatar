# RLR · Arma a la persona completa (mallas, pieles horneadas y ropa ajustada) — Ricardo López Reyero
import unreal, sys
sys.path.insert(0, '/opt/avatar/circuito/o')
import taller; taller.cierra_todo(); A = taller.A; V = '004'
for a in A.get_all_level_actors():
    if a.get_actor_label().startswith('est_persona'): A.destroy_actor(a)
unreal.SystemLibrary.collect_garbage()
c = unreal.load_asset('/Game/Avatares/Una_' + V); print('abre', taller.M.try_add_object_to_edit(c), 'armable', taller.M.can_build_meta_human(c, True))
p = unreal.MetaHumanCharacterEditorBuildParameters()
p.pipeline_type = unreal.MetaHumanDefaultPipelineType.OPTIMIZED; p.pipeline_quality = unreal.MetaHumanQualityLevel.HIGH; p.absolute_build_path = '/Game/Armada' + V; p.common_folder_path = '/Game/Armada/Comun'; p.name_override = 'Una'
try: taller.M.build_meta_human(c, p)
except SystemError as x: print('aviso al terminar', x)
print('guardado', unreal.EditorAssetLibrary.save_directory('/Game/Armada' + V, only_if_is_dirty=False, recursive=True))
