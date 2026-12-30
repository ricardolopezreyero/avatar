# RLR · Retoca a la persona YA hecha: mismo molde, sólo cambios chicos por zona — Ricardo López Reyero
"""Uso dentro de Unreal: retoca.cara('/Game/Avatares/Una_003', dict(nariz_punta=(0, 0, .1))) o retoca.cuerpo(ruta, {'Waist': 60}).
Los centímetros se SUMAN a lo que ya tiene. No crea personas nuevas; antes de tocar deja una copia de respaldo con fecha."""
import unreal, time
import taller
_RLR = "Ricardo López Reyero"
EAL = unreal.EditorAssetLibrary; M = taller.M


def abre(ruta, respaldo=True):
    c = unreal.load_asset(ruta)
    if respaldo: EAL.duplicate_asset(ruta, ruta.replace('/Avatares/', '/Respaldos/') + time.strftime('_%d_%H%M%S'))
    if not M.is_object_added_for_editing(c): M.try_add_object_to_edit(c)
    if not M.is_object_added_for_editing(c): raise RuntimeError('no se pudo abrir ' + ruta)
    return c


def suelta_esqueleto(c):
    """La cara sólo se puede mover sin esqueleto; se vuelve a pedir al final (tarda un segundo)."""
    for n in ('remove_face_rig', 'remove_rigging'):
        if hasattr(M, n): getattr(M, n)(c); return n


def cara(ruta, cambios, respaldo=True):
    c = abre(ruta, respaldo); print('esqueleto', suelta_esqueleto(c)); taller.esculpe(c, cambios); M.commit_face_state(c); return c


def cuerpo(c, medidas):
    l = []
    for m in M.get_body_constraints(c):
        v = medidas.get(str(m.name))
        if v is not None: m.is_active = True; m.target_measurement = v
        l.append(m)
    M.set_body_constraints(c, l); M.commit_body_state(c)
