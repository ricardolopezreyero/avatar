# RLR · Una foto de la cara sin cabello con la cámara medida: así se pasa la piel de Unreal al modelo del navegador — Ricardo López Reyero
import sys, os, unreal, json, math
import taller, molde
a, cam = molde.actor('est_persona'), molde.actor('est_camara')
for g in a.get_components_by_class(unreal.GroomComponent):
    if g.get_name() in ('Hair', 'Peachfuzz'): g.set_visibility(False, False)
taller.luces(principal=6, relleno=7, contra=2, contra2=2, ancho=dict(principal=(400, 400), relleno=(400, 400))); molde.actor('est_cielo').get_component_by_class(unreal.SkyLightComponent).set_editor_property('intensity', .8)
g, e = math.radians(GIRO), math.radians(ALTO); c = unreal.Vector(0, 3, globals().get('CEN', 163)); d = 150
p = c + unreal.Vector(d * math.sin(g) * math.cos(e), d * math.cos(g) * math.cos(e), d * math.sin(e)); r = unreal.MathLibrary.find_look_at_rotation(p, c); cam.set_actor_location_and_rotation(p, r, False, False)
k = cam.get_cine_camera_component(); k.set_editor_property('current_focal_length', 85.); k.set_editor_property('current_aperture', 22.0); f = k.get_editor_property('focus_settings'); f.set_editor_property('manual_focus_distance', d - 8.0); k.set_editor_property('focus_settings', f)
o = [list(v.to_tuple()) for v in (p, unreal.MathLibrary.get_forward_vector(r), unreal.MathLibrary.get_right_vector(r), unreal.MathLibrary.get_up_vector(r))]
json.dump(dict(cam=o, focal=k.get_editor_property('current_focal_length'), sensor=k.filmback.sensor_width, alto=k.filmback.sensor_height), open(SAL + '/b_%d.json' % N, 'w'))
