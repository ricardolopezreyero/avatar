# RLR · Paso de la V4 en Unreal — Ricardo López Reyero
import sys, unreal, importlib
sys.path.insert(0, '/opt/avatar/circuito/o')
import taller, recetas; importlib.reload(taller); importlib.reload(recetas); A = taller.A
c = next(o for o in [unreal.load_asset(p) for p in unreal.EditorAssetLibrary.list_assets('/Game/Avatares', recursive=False)] if isinstance(o, unreal.MetaHumanCharacter) and taller.M.is_object_added_for_editing(o)); print(c.get_name())
T = {x.get_actor_label(): x for x in A.get_all_level_actors()}; taller.tine(c, recetas.CUATRO)
for g in T['est_persona'].get_components_by_class(unreal.GroomComponent):
    if g.get_name() == 'Eyebrows':
        for m in g.get_materials():
            if isinstance(m, unreal.MaterialInstanceDynamic):
                m.set_vector_parameter_value('hairDye', unreal.LinearColor(.16, .11, .08, 1))
                for n, v in dict(OpacityNear=3.0, OpacityFar=3.0, RIntensity=.06, RootFade=.2).items(): m.set_scalar_parameter_value(n, v)
for g in T['est_persona'].get_components_by_class(unreal.GroomComponent):
    if g.get_name() in ('Eyebrows', 'Hair'):
        L = list(g.get_editor_property('groom_groups_desc')); print(g.get_name(), g.get_editor_property('groom_asset').get_name() if g.get_editor_property('groom_asset') else None, [(round(d.hair_width, 4), d.hair_width_override) for d in L])
        if g.get_name() == 'Eyebrows':
            for d in L: d.hair_width = .026; d.hair_width_override = True; d.hair_root_scale = 1.0; d.hair_root_scale_override = True; d.hair_tip_scale = .5; d.hair_tip_scale_override = True
            g.set_editor_property('groom_groups_desc', L)
