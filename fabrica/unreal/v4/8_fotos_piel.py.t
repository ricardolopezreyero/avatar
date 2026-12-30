# RLR · fotos de la cara sin cabello desde varios ángulos, con la cámara medida, para pasar la piel de Unreal al modelo web
import sys, unreal, json, math, os
sys.path.insert(0, '/opt/avatar/orden6')
import taller; A = taller.A
T = {x.get_actor_label(): x for x in A.get_all_level_actors()}; a, cam = T['est_persona'], T['est_camara']
for g in a.get_components_by_class(unreal.GroomComponent):
    if g.get_name() in ('Hair', 'Peachfuzz'): g.set_visibility(%PELO%, False)
taller.luces(principal=6, relleno=7, contra=2, contra2=2, ancho=dict(principal=(400, 400), relleno=(400, 400))); T['est_cielo'].get_component_by_class(unreal.SkyLightComponent).set_editor_property('intensity', .8)
g, e = math.radians(%G%), math.radians(%E%); c = unreal.Vector(0, 3, 163); d = 150
p = c + unreal.Vector(d * math.sin(g) * math.cos(e), d * math.cos(g) * math.cos(e), d * math.sin(e)); r = unreal.MathLibrary.find_look_at_rotation(p, c); cam.set_actor_location_and_rotation(p, r, False, False)
k = cam.get_cine_camera_component(); k.set_editor_property('current_aperture', 22.0); f = k.get_editor_property('focus_settings'); f.set_editor_property('manual_focus_distance', d - 8.0); k.set_editor_property('focus_settings', f)
o = [list(v.to_tuple()) for v in (p, unreal.MathLibrary.get_forward_vector(r), unreal.MathLibrary.get_right_vector(r), unreal.MathLibrary.get_up_vector(r))]
json.dump(dict(cam=o, fov=k.get_editor_property('field_of_view'), focal=k.get_editor_property('current_focal_length'), actor=[list(a.get_actor_location().to_tuple()), a.get_actor_rotation().yaw], sensor=k.filmback.sensor_width, alto=k.filmback.sensor_height), open('/tmp/h/b_%N%.json', 'w'))
