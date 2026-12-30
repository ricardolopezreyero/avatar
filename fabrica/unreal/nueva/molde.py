# RLR · Hace una mujer nueva sobre el molde que ya se mueve: mismo cuerpo y huesos, otra cara, piel, ojos y pelo — Ricardo López Reyero
"""Dentro de Unreal, que no deja rehacer una mujer con el mismo nombre: por eso cada una lleva la hora. El cuerpo, sus huesos y sus movimientos son los de MOLDE, así todo lo que ella sabe hacer sirve igual.
La cara es una mezcla de varias caras base más unos retoques por zona: nunca sale de fotos ni de una persona real."""
import unreal, json, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import taller
from taller import M, A, EAL, OPC, pon, col
_RLR = "Ricardo López Reyero"
MOLDE = '/Game/Avatares/Cuatro_003'
actor = lambda n: next((x for x in A.get_all_level_actors() if x.get_actor_label() == n), None)


def limpia():
    for a in A.get_all_level_actors():
        if a.get_actor_label() in ('est_persona', 'v5_cara', 'v5_cara2', 'v5_cuerpo', 'v5_entera', 'rlr_cara'): A.destroy_actor(a)
    taller.cierra_todo(); unreal.SystemLibrary.collect_garbage()


def rasgos(nombre):
    """Los números que describen la cara base de ese nombre (se leen una vez y se guardan)."""
    f = '/opt/avatar/rasgos.json'; J = json.load(open(f)) if os.path.exists(f) else {}
    if nombre not in J:
        p = MOLDE if nombre == 'molde' else '/Game/Avatares/B_' + nombre; o = unreal.load_asset(p) if EAL.does_asset_exist(p) else EAL.duplicate_asset(OPC + 'Presets/' + nombre, p)
        M.is_object_added_for_editing(o) or M.try_add_object_to_edit(o); J[nombre] = list(M.get_face_model_coefficients(o)); M.remove_object_to_edit(o); json.dump(J, open(f, 'w'))
    return J[nombre]


def crea(nombre, R):
    nombre += time.strftime('_%d%H%M%S'); limpia(); q = {n: rasgos(n) for n in R['mezcla']}; P = '/Game/Avatares/' + nombre
    c = EAL.duplicate_asset(MOLDE, P)
    if not M.try_add_object_to_edit(c): raise RuntimeError('no se pudo abrir')
    for n in ('remove_face_rig', 'remove_rigging'):
        if hasattr(M, n): getattr(M, n)(c); break
    k = list(M.get_face_model_coefficients(c)); s = sum(R['mezcla'].values())
    for i in range(9, len(k)): k[i] = sum(w * q[n][i] for n, w in R['mezcla'].items()) / s
    M.set_face_model_coefficients(c, k); f = R.get('fuerza', 1.); taller.esculpe(c, {z: tuple(f * v for v in d) for z, d in R['cara'].items()}); M.commit_face_state(c)
    s = c.skin_settings; p = s.skin; pon(p, dict(R['piel'], show_top_underwear=True)); s.skin = p; r = s.freckles; pon(r, R['pecas']); s.freckles = r; M.commit_skin_settings(c, s)
    e = c.eyes_settings
    for lado in ('eye_left', 'eye_right'):
        o = e.get_editor_property(lado)
        for parte, v in R['ojos'].items(): w = o.get_editor_property(parte); pon(w, v); o.set_editor_property(parte, w)
        e.set_editor_property(lado, o)
    M.commit_eyes_settings(c, e); m = c.makeup_settings
    for parte, v in R['maquillaje'].items(): w = m.get_editor_property(parte); pon(w, v); m.set_editor_property(parte, w)
    M.commit_makeup_settings(c, m); K = c.internal_collection; G = OPC + 'Grooms/Bindings/'
    for h, w in (('Hair', 'Hair/WI_Hair_' + R['pelo']['corte']), ('Eyebrows', 'Eyebrows/WI_Eyebrows_' + R['cejas']['corte']), ('Eyelashes', 'Eyelashes/WI_Eyelashes_' + R['pestanas']['corte'])): K.default_instance.set_single_slot_selection(slot_name=h, item_key=K.try_add_item_from_wardrobe_item(h, unreal.load_asset(G + w)))
    a = M.spawn_meta_human_actor(c); a.set_actor_label('est_persona'); M.assemble_for_preview(c); pinta(c, R); EAL.save_loaded_asset(c); print('hecha', P); return c


def pinta(c, R):
    """Color de pelo y cejas, y el grosor de sus hebras."""
    taller.tine(c, R); a = actor('est_persona'); E = unreal.LinearColor(*R['cejas'].get('tinte', (.16, .11, .08)), 1)
    f = next(k for k in a.get_components_by_class(unreal.SkeletalMeshComponent) if k.get_name() == 'Face'); f.get_material(0).set_vector_parameter_value('Basecolor Hair Mask Eyebrows Multiply', unreal.LinearColor(.50, .44, .40, 1))
    for g in a.get_components_by_class(unreal.GroomComponent):
        g.set_enable_simulation(False); w = {'Eyebrows': (.024, .4), 'Hair': (.0085, .5)}.get(g.get_name())
        if g.get_name() == 'Eyebrows':
            for m in g.get_materials():
                if isinstance(m, unreal.MaterialInstanceDynamic):
                    m.set_vector_parameter_value('hairDye', E)
                    for n, v in dict(OpacityNear=3.0, OpacityFar=3.0, RIntensity=.06, RootFade=.2).items(): m.set_scalar_parameter_value(n, v)
        if w:
            s = g.get_editor_property('groom_asset'); L = list(s.get_editor_property('hair_groups_rendering'))
            if abs(L[0].get_editor_property('geometry_settings').get_editor_property('hair_width') - w[0]) > 1e-5:
                for r in L: q = r.get_editor_property('geometry_settings'); q.set_editor_property('hair_width', w[0]); q.set_editor_property('hair_width_override', True); q.set_editor_property('hair_tip_scale', w[1]); r.set_editor_property('geometry_settings', q)
                s.set_editor_property('hair_groups_rendering', L)


def mide(c):
    """Proporciones de la cara (todo entre el ancho de los pómulos) y qué tan pareja es de un lado y otro."""
    L = [v.to_tuple() for v in M.get_face_landmarks(c)]; Z = {**taller.PARES}; ce = taller.CENTRO; an = lambda z: abs(L[Z[z][0]][0] - L[Z[z][1]][0]); w = an('pomulo_lado'); z = lambda n: sum(L[i][2] for i in Z[n]) / 2 if n in Z else L[ce[n]][2]
    d = dict(quijada=an('angulo') / w, menton=an('menton_lado') / w, boca=an('comisura') / w, nariz=an('aleta') / w, entre_ojos=an('lagrimal') / w, ojo_largo=(an('ojo_fuera') - an('lagrimal')) / 2 / w, ojo_abierto=(z('parpado') - z('parpado_bajo')) / w, rasgado=(z('ojo_fuera') - z('lagrimal')) / w, labios=(z('labio_sup') - z('labio_inf')) / w, largo=(z('entrecejo') - z('menton_bajo')) / w)
    d['disparejo_mm'] = 10 * max(max(abs(L[a][0] + L[b][0]), abs(L[a][2] - L[b][2])) for a, b in Z.values()); return {k: round(v, 4) for k, v in d.items()}


def retrato(dist=215, alto=-3.2, lado=0):
    actor('est_cielo').get_component_by_class(unreal.SkyLightComponent).set_editor_property('intensity', .75)
    taller.luces(principal=6.5, relleno=8, contra=2, contra2=2.4, ancho=dict(principal=(380, 380), relleno=(380, 380), contra=(200, 240), contra2=(200, 240))); taller.camara(dist=dist, alto=alto, lado=lado)
