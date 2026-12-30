# RLR · Taller: arma una mujer MetaHuman dentro de Unreal a partir de una receta — Ricardo López Reyero
"""Se ejecuta DENTRO de Unreal 5.8. Cada receta parte de una persona base de Epic y cambia
cara, cuerpo, piel, ojos, maquillaje, pelo y ropa. Siempre vestida; el cuerpo base trae ropa interior."""
import unreal
_RLR = "Ricardo López Reyero"
EAL = unreal.EditorAssetLibrary
M = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
OPC = '/MetaHumanCharacter/Optional/'

# Puntos de la cara por zona: (derecha, izquierda) o centro. x = hacia afuera, y = hacia el frente, z = hacia arriba; en cm.
PARES = dict(mandibula=(1, 28), mejilla_baja=(2, 29), menton_lado=(3, 30), mandibula_frente=(63, 43), angulo=(55, 21), angulo_bajo=(80, 79),
             comisura=(11, 17), arco=(47, 31), labio_inf_lado=(48, 32), aleta=(67, 45), nariz_lado=(57, 40), lagrimal=(33, 19), ojo_fuera=(22, 18),
             parpado=(44, 20), parpado_fuera=(51, 35), parpado_dentro=(52, 36), parpado_bajo=(53, 37), ceja_dentro=(77, 24), ceja_medio=(10, 26),
             ceja_fuera=(78, 25), pomulo=(66, 23), pomulo_lado=(58, 41), mejilla=(70, 74), sien=(71, 75), oreja_alta=(56, 39), oreja_baja=(54, 38), frente_lado=(0, 27))
CENTRO = dict(menton=62, menton_bajo=8, labio_inf=4, labio_sup=5, boca=50, nariz_punta=64, nariz_base=65, puente=6, entrecejo=59, frente=7)


def col(r, g, b): return unreal.LinearColor(r, g, b, 1.0)


def pon(obj, valores):
    for k, v in valores.items(): obj.set_editor_property(k, v)
    return obj


def cierra_todo():
    for a in A.get_all_level_actors():
        if 'MetaHumanDefaultEditorPipeline' in a.get_class().get_name(): A.destroy_actor(a)
    for p in EAL.list_assets('/Game/Avatares', recursive=False):
        o = unreal.load_asset(p)
        if isinstance(o, unreal.MetaHumanCharacter) and M.is_object_added_for_editing(o): M.remove_object_to_edit(o)


def esculpe(c, cara):
    idx, d = [], []
    for zona, (x, y, z) in cara.items():
        if zona in CENTRO: idx.append(CENTRO[zona]); d.append(unreal.Vector(x, y, z))
        else:
            r, l = PARES[zona]; idx += [r, l]; d += [unreal.Vector(-x, y, z), unreal.Vector(x, y, z)]
    # En pasos chicos, para que la cara se acomode sin deformarse
    for _ in range(4): M.translate_face_landmarks(c, idx, [unreal.Vector(v.x / 4, v.y / 4, v.z / 4) for v in d])


def mezcla(c, otras):
    """Mezcla rasgos: suma una fracción de los coeficientes de otras personas base (no mueve la posición de la cabeza)."""
    k = list(M.get_face_model_coefficients(c)); n0 = 9; base = list(k)
    for nombre, peso in otras.items():
        p = '/Game/Avatares/B_' + nombre
        o = unreal.load_asset(p) if EAL.does_asset_exist(p) else EAL.duplicate_asset(OPC + 'Presets/' + nombre, p)
        era = M.is_object_added_for_editing(o) or M.try_add_object_to_edit(o); q = M.get_face_model_coefficients(o); M.remove_object_to_edit(o)
        for i in range(n0, len(k)): k[i] += peso * (q[i] - base[i])
    M.set_face_model_coefficients(c, k)


def crea(nombre, R):
    cierra_todo(); n = 1
    while EAL.does_asset_exist('/Game/Avatares/%s_%03d' % (nombre, n)): n += 1
    P = '/Game/Avatares/%s_%03d' % (nombre, n)  # cada intento queda guardado con su número; no se pisa nada
    c = EAL.duplicate_asset(OPC + 'Presets/' + R['base'], P); colec = c.internal_collection; ins = colec.default_instance
    G = 'Grooms/Bindings/'
    for hueco, ruta in dict(Hair=G + 'Hair/WI_Hair_' + R['pelo']['corte'], Eyebrows=G + 'Eyebrows/WI_Eyebrows_' + R['cejas']['corte'], Eyelashes=G + 'Eyelashes/WI_Eyelashes_' + R['pestanas']['corte'],
                            Peachfuzz=G + 'Peachfuzz/WI_Peachfuzz_M_Thin', Outfits='Clothing/WI_DefaultGarment').items():
        ins.set_single_slot_selection(slot_name=hueco, item_key=colec.try_add_item_from_wardrobe_item(hueco, unreal.load_asset(OPC + ruta)))
    if not M.try_add_object_to_edit(c): raise RuntimeError('no se pudo editar')
    if R.get('mezcla'): mezcla(c, R['mezcla'])
    esculpe(c, R['cara']); M.commit_face_state(c)
    med = M.get_body_constraints(c); lista = []
    for m in med:
        v = R['cuerpo'].get(str(m.name)); m.is_active = v is not None
        if v is not None: m.target_measurement = v
        lista.append(m)
    M.set_body_constraints(c, lista); M.commit_body_state(c)
    s = c.skin_settings; piel = s.skin; pon(piel, dict(R['piel'], show_top_underwear=True)); s.skin = piel
    fr = s.freckles; pon(fr, R.get('pecas', {})); s.freckles = fr
    ac = s.accents
    for z, v in R.get('acentos', {}).items(): w = ac.get_editor_property(z); pon(w, v); ac.set_editor_property(z, w)
    s.accents = ac; c.preview_material_type = unreal.MetaHumanCharacterSkinPreviewMaterial.EDITABLE; M.commit_skin_settings(c, s)
    e = c.eyes_settings
    for lado in ('eye_left', 'eye_right'):
        o = e.get_editor_property(lado)
        for parte, v in R['ojos'].items(): w = o.get_editor_property(parte); pon(w, v); o.set_editor_property(parte, w)
        e.set_editor_property(lado, o)
    M.commit_eyes_settings(c, e)
    q = c.makeup_settings
    for parte, v in R['maquillaje'].items(): w = q.get_editor_property(parte); pon(w, v); q.set_editor_property(parte, w)
    M.commit_makeup_settings(c, q)
    a = M.spawn_meta_human_actor(c); a.set_actor_label('est_persona'); M.assemble_for_preview(c); tine(c, R); EAL.save_loaded_asset(c)
    f = next(k for k in a.get_components_by_class(unreal.SkeletalMeshComponent) if k.get_name() == 'Face'); print(P, 'cabeza', f.get_socket_location('head').z)
    return c


MAT = {'Melanin': 'hairMelanin', 'Redness': 'hairRedness', 'Whiteness': 'WhiteAmount'}


def tine(c, R):
    """Color de pelo, cejas, pestañas y ropa. La vista previa guarda el valor pero no lo pasa al material: se pone también directo."""
    z = M.get_preview_collection(c).default_instance; n = 0
    for p in z.get_instance_parameter_item_paths():
        t = p.export_text(); quien = 'pelo' if '/WI_Hair_' in t else 'cejas' if 'Eyebrows' in t else 'pestanas' if 'Eyelashes' in t else 'ropa' if 'Garment' in t else None
        for q in z.get_instance_parameters(item_path=p):
            v = R.get(quien, {}).get(str(q.name))
            if v is None: continue
            (q.set_color if isinstance(v, unreal.LinearColor) else q.set_bool if isinstance(v, bool) else q.set_float)(v); n += 1
    a = next(x for x in A.get_all_level_actors() if x.get_actor_label() == 'est_persona')
    for g in a.get_components_by_class(unreal.GroomComponent):
        r = R.get({'Hair': 'pelo', 'Eyebrows': 'cejas', 'Eyelashes': 'pestanas'}.get(g.get_name()), {})
        for m in g.get_materials():
            if not isinstance(m, unreal.MaterialInstanceDynamic): continue
            for k, v in r.items():
                if isinstance(v, (int, float)) and not isinstance(v, bool): m.set_scalar_parameter_value(MAT.get(k, k), float(v))
    print('ajustes de color', n)


def camara(alto=0.0, dist=135.0, focal=85.0, lado=0.0, apert=5.6, mira=None):
    """Retrato: alto relativo a la cabeza (cm), lado en grados alrededor de la persona."""
    import math
    T = {x.get_actor_label(): x for x in A.get_all_level_actors()}; a = T['est_persona']; cam = T['est_camara']
    f = next(k for k in a.get_components_by_class(unreal.SkeletalMeshComponent) if k.get_name() == 'Face'); h = f.get_socket_location('head')
    m = unreal.Vector(0, 2, h.z + alto if mira is None else mira); g = math.radians(lado)
    p = unreal.Vector(math.sin(g) * dist, 2 + math.cos(g) * dist, m.z); cam.set_actor_location(p, False, False); cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(p, m), False)
    k = cam.get_cine_camera_component(); k.set_editor_property('current_focal_length', focal); k.set_editor_property('current_aperture', apert)
    fs = k.get_editor_property('focus_settings'); fs.set_editor_property('manual_focus_distance', dist - 9); k.set_editor_property('focus_settings', fs)


def luces(principal=16, relleno=2.6, contra=12, contra2=6, ancho=None):
    T = {x.get_actor_label(): x for x in A.get_all_level_actors()}
    for k, v in dict(principal=principal, relleno=relleno, contra=contra, contra2=contra2).items():
        l = T['est_' + k].get_component_by_class(unreal.RectLightComponent); l.set_editor_property('intensity', float(v))
        if ancho and k in ancho: l.set_editor_property('source_width', float(ancho[k][0])); l.set_editor_property('source_height', float(ancho[k][1]))
        print(k, T['est_' + k].get_actor_location().to_tuple(), l.get_editor_property('source_width'), l.get_editor_property('source_height'))
