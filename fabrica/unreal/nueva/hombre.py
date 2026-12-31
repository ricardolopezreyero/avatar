# RLR · Molde de hombre: cara mezclada de varias caras inventadas, cuerpo atlético, barba corta y sin maquillaje — Ricardo López Reyero
"""Dentro de Unreal. Parte de MOLDE (así los 81 puntos de la cara se llaman igual que en las mujeres) y le cambia cuerpo, cara, piel, pelo y barba.
crea(nombre, F) recibe una ficha como las de fabrica/personas. Nunca sale de fotos ni de una persona real; siempre adulto y vestido."""
import unreal, time
import taller, molde
from taller import M, EAL, OPC, pon, col
_RLR = "Ricardo López Reyero"
# medidas en cm; las que faltan las calcula el programa
CUERPO = {'Height': 184., 'Inseam': 86., 'Chest': 107., 'Underbust': 95., 'Waist': 79., 'High Hip': 88., 'Hip': 98., 'Thigh': 59., 'Knee': 39., 'Calf': 39.5, 'Bicep': 36.5, 'Forearm': 29.5, 'Wrist': 17.8,
          'Neck': 39.5, 'Neck Length': 8.2, 'Across Shoulder': 40.5, 'Fat': -1.5, 'Muscularity': 1.35, 'Masculine/Feminine': -1.7}
G = OPC + 'Grooms/Bindings/'


def crea(nombre, F):
    nombre += time.strftime('_%d%H%M%S'); molde.limpia(); q = {n: molde.rasgos(n) for n in F['mezcla']}; P = '/Game/Avatares/' + nombre; c = EAL.duplicate_asset(molde.MOLDE, P); K = c.internal_collection; b = F.get('barba') or {}
    # el peinado, las cejas y la barba se escogen antes de abrir a la persona: después ya no los cambia
    for h, w in (('Hair', 'Hair/WI_Hair_' + F['pelo']['corte']), ('Eyebrows', 'Eyebrows/WI_Eyebrows_' + F['cejas']['corte']), ('Eyelashes', 'Eyelashes/WI_Eyelashes_S_Fine'), ('Beard', b.get('corte') and 'Beards/WI_Beard_' + b['corte']), ('Mustache', b.get('bigote') and 'Mustaches/WI_Mustache_' + b['bigote'])):
        if w: K.default_instance.set_single_slot_selection(slot_name=h, item_key=K.try_add_item_from_wardrobe_item(h, unreal.load_asset(G + w)))
    if not M.try_add_object_to_edit(c): raise RuntimeError('no se pudo abrir')
    for n in ('remove_face_rig', 'remove_rigging'):
        if hasattr(M, n): getattr(M, n)(c); break
    L = []; med = dict(CUERPO, **F.get('cuerpo', {}))
    for m in M.get_body_constraints(c):
        v = med.get(str(m.name)); m.is_active = v is not None
        if v is not None: m.target_measurement = v
        L.append(m)
    M.set_body_constraints(c, L); M.commit_body_state(c)
    k = list(M.get_face_model_coefficients(c)); s = sum(F['mezcla'].values())
    for i in range(9, len(k)): k[i] = sum(w * q[n][i] for n, w in F['mezcla'].items()) / s
    M.set_face_model_coefficients(c, k); taller.esculpe(c, F['cara']); M.commit_face_state(c)
    s = c.skin_settings; p = s.skin; t = F['piel']; pon(p, dict(u=t['tono'], v=t['matiz'], roughness=t.get('brillo', 1.04), face_texture_index=t['cara'], body_texture_index=t['cuerpo'], show_top_underwear=False)); s.skin = p; r = s.freckles; pon(r, dict(density=0., strength=0., saturation=0.)); s.freckles = r
    M.commit_skin_settings(c, s); o = F['iris']; e = c.eyes_settings
    for lado in ('eye_left', 'eye_right'):
        x = e.get_editor_property(lado)
        for parte, v in dict(iris=dict(primary_color_u=o['u'], primary_color_v=o['v'], global_saturation=o['viveza'], global_tint=col(*o['luz'])), pupil=dict(dilation=1.0)).items(): w = x.get_editor_property(parte); pon(w, v); x.set_editor_property(parte, w)
        e.set_editor_property(lado, x)
    M.commit_eyes_settings(c, e); m = c.makeup_settings
    for parte, v in dict(eyes=dict(opacity=0.), blush=dict(intensity=0.), lips=dict(opacity=0.), foundation=dict(apply_foundation=False)).items(): w = m.get_editor_property(parte); pon(w, v); m.set_editor_property(parte, w)
    M.commit_makeup_settings(c, m)
    a = M.spawn_meta_human_actor(c); a.set_actor_label('est_persona'); M.assemble_for_preview(c); pinta(c, F); EAL.save_loaded_asset(c); print('hecha', P); return c


def pinta(c, F):
    """Color y grosor de pelo, cejas, barba y pestañas, directo en cada peinado. Cejas y barba van tupidas: de lejos el programa las aclara."""
    a = molde.actor('est_persona'); b = F.get('barba') or F['pelo']; N = dict(Hair=F['pelo'], Eyebrows=F['cejas'], Beard=b, Mustache=b, Eyelashes=dict(oscuro=.95, rojizo=.2)); GR = dict(Eyebrows=(.022, .4), Beard=(.013, .5), Mustache=(.013, .5))
    f = next(k for k in a.get_components_by_class(unreal.SkeletalMeshComponent) if k.get_name() == 'Face'); f.get_material(0).set_vector_parameter_value('Basecolor Hair Mask Eyebrows Multiply', unreal.LinearColor(.45, .40, .36, 1))
    for g in a.get_components_by_class(unreal.GroomComponent):
        g.set_enable_simulation(False); n = g.get_name(); r = N.get(n)
        if not r: continue
        for m in g.get_materials():
            if not isinstance(m, unreal.MaterialInstanceDynamic): continue
            for k, v in dict(hairMelanin=r['oscuro'], hairRedness=r['rojizo'], WhiteAmount=r.get('canas', 0.), **(dict(OpacityNear=3., OpacityFar=3., RIntensity=.06, RootFade=.2) if n in GR else {})).items(): m.set_scalar_parameter_value(k, v)
            if n in GR: m.set_vector_parameter_value('hairDye', unreal.LinearColor(*r.get('tinte', (.10, .07, .05)), 1))
        if n in GR: grosor(g.get_editor_property('groom_asset'), *GR[n])


def grosor(s, ancho, punta):
    L = list(s.get_editor_property('hair_groups_rendering'))
    if abs(L[0].get_editor_property('geometry_settings').get_editor_property('hair_width') - ancho) < 1e-5: return
    for r in L: q = r.get_editor_property('geometry_settings'); q.set_editor_property('hair_width', ancho); q.set_editor_property('hair_width_override', True); q.set_editor_property('hair_tip_scale', punta); r.set_editor_property('geometry_settings', q)
    s.set_editor_property('hair_groups_rendering', L)
