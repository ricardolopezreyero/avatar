# RLR · Paso de la V4 en Unreal — Ricardo López Reyero
import sys, unreal
sys.path.insert(0, '/opt/avatar/orden6')
import taller; MEL = unreal.MaterialEditingLibrary
a = next(x for x in taller.A.get_all_level_actors() if x.get_actor_label() == 'est_persona')
f = next(k for k in a.get_components_by_class(unreal.SkeletalMeshComponent) if k.get_name() == 'Face'); m = f.get_material(0); m.set_vector_parameter_value('Basecolor Hair Mask Eyebrows Multiply', unreal.LinearColor(.50, .44, .40, 1))
for g in a.get_components_by_class(unreal.GroomComponent):
    w = {'Eyebrows': (.024, .4), 'Hair': (.0085, .5)}.get(g.get_name())
    if w:
        s = g.get_editor_property('groom_asset'); R = list(s.get_editor_property('hair_groups_rendering'))
        for r in R: q = r.get_editor_property('geometry_settings'); print(g.get_name(), q.export_text()); q.set_editor_property('hair_width', w[0]); q.set_editor_property('hair_width_override', True); q.set_editor_property('hair_tip_scale', w[1]); r.set_editor_property('geometry_settings', q)
        s.set_editor_property('hair_groups_rendering', R)
    if g.get_name() == 'Hair': g.set_visibility(True, False)
taller.luces(principal=8, relleno=9, contra=3, contra2=3, ancho=dict(principal=(300, 300), relleno=(300, 300), contra=(160, 200), contra2=(160, 200))); taller.camara(dist=275, alto=-3)
