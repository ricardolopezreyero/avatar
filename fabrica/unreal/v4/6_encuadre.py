# RLR · Paso de la V4 en Unreal — Ricardo López Reyero
import sys, unreal
sys.path.insert(0, '/opt/avatar/orden6')
import taller
T = {x.get_actor_label(): x for x in taller.A.get_all_level_actors()}; T['est_cielo'].get_component_by_class(unreal.SkyLightComponent).set_editor_property('intensity', .75)
taller.luces(principal=6.5, relleno=8, contra=2, contra2=2.4, ancho=dict(principal=(380, 380), relleno=(380, 380), contra=(200, 240), contra2=(200, 240))); taller.camara(dist=305, alto=-3.2)
