# RLR · Paso de la V4 en Unreal — Ricardo López Reyero
import unreal
A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); a = next(x for x in A.get_all_level_actors() if x.get_actor_label() == 'est_persona'); globals().setdefault('BASE4', None)
import builtins
if not hasattr(builtins, 'RLR_YAW'): builtins.RLR_YAW = a.get_actor_rotation().yaw
a.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=builtins.RLR_YAW + %G%), False)
for g in a.get_components_by_class(unreal.GroomComponent): g.set_enable_simulation(False); g.reset_simulation()
