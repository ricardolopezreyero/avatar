# RLR · De Avatar a la isla: saca a una persona con el esqueleto, los gestos y los materiales que usa Isla La Encantada — Ricardo López Reyero
#   python3 isla.py comun DATOS ISLA SALIDA/    lo que comparten todas (una vez): cuerpo.glb y uniforme.glb, cada uno con su versión ligera, y comun.json (huesos y clips)
#   python3 isla.py 5.6   DATOS ISLA SALIDA/    lo de cada una: v56.glb (cabeza y pelo, de cerca) · v56.ligera.glb (lo mismo, con la quinta parte) · v56.json y v56.npz (ficha y figura de lejos)
#   python3 isla.py comun_h …  ·  isla.py H1 …     lo mismo para los hombres: comun_h.json, cuerpo_h.glb, uniforme_h.glb y h1.glb (su molde está en DATOS/hombre; de H51 en adelante, uniforme)
#   python3 isla.py 7.2 …  ·  isla.py H401 …       los de la versión 7: v72.glb, h401.glb; su ficha dice "version": 7
#   python3 isla.py junta SALIDA/ ISLA          gente.json (la lista) y lejos.0.glb, lejos.1.glb… (las figuras de lejos, de 20 en 20)
#     DATOS   la carpeta web/cinco/datos (lo de todas en la raíz, lo suyo en v56/)      ISLA   la carpeta del repositorio de la isla
# Todas tienen el mismo cuerpo, así que se baja y se guarda una sola vez; cada una trae sólo su cabeza y el tono de su piel. 5.1 a 5.50 son para
# las visitas; de la 5.51 en adelante trabajan en la isla y llevan uniforme. La completa y la ligera tienen los mismos huesos y los mismos 52 gestos.
# Los 22 huesos que la isla mueve en todos llevan su mismo nombre y los demás cuelgan de ellos (dedos, ojos, mandíbula, torsión, columna y cuello);
# los mueve la isla en gente/fino.js. De lejos sale una figura con los 22. Los clips de caminar y respirar son los de la isla.
# necesita: pip install numpy scipy pillow opencv-python-headless meshoptimizer scikit-image
import ctypes, io, json, os, struct, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image

_RLR = "Ricardo López Reyero"
if sys.argv[1] == 'junta': sys.path.insert(0, sys.argv[3] + '/herramientas/estudio'); import isla_junta; isla_junta.junta(Path(sys.argv[2])); sys.exit()
COMUN = sys.argv[1][:5] == 'comun'; HOMBRE = sys.argv[1][0] == 'H' or sys.argv[1] == 'comun_h'; VER, DATOS, ISLA, SAL = ('H1' if HOMBRE else '5.1') if COMUN else sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
if HOMBRE: os.environ['HOMBRE'] = '1'; DATOS = DATOS / 'hombre'; ID = VER.lower(); NUM = int(VER[1:]); EQUIPO = 50 < NUM <= 100; SIETE = NUM > 400       # los hombres: h1 a h50 y de h101 en adelante, de visita; de h51 a h100 trabajan aquí y llevan uniforme
elif VER[0] == 'M': NUM = int(VER[1:]); ID = f'v6{NUM}'; EQUIPO = SIETE = False      # las hechas desde un retrato (M1, M2…): v61, v62…; son para escoger
else: ID = 'v' + VER.replace('.', ''); NUM = int(VER.split('.')[1]); SIETE = VER[0] == '7'; EQUIPO = NUM > 50 and not SIETE      # la versión 7 (7.1 en adelante; los hombres, de H401 en adelante) es toda para escoger
_H = '_h' if HOMBRE else ''; SAL.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ISLA / 'herramientas/estudio')); import glb; import multitud as mul
from comun import de_ella, a_el                                                         # las alturas de aquí abajo están escritas sobre el molde de mujer: de_ella traduce las de él
GENTE = ISLA / 'archivo/gente/cuerpos_p01_p36'; REF = 'p02' if HOMBRE else 'p03'                                  # de quién se toman los clips y la pose de reposo
TOPES = dict(plena=dict(piel_cara=15000, piel_cuerpo=8000, dientes=1600, ojo_i=700, ojo_d=700, playera=6000, pantalon=5000, tenis=3400, tenis_suela=900, pestanas=1722, cartilago=400),
             ligera=dict(piel_cara=3600, piel_cuerpo=2800, dientes=420, ojo_i=180, ojo_d=180, playera=1700, pantalon=1200, tenis=700, tenis_suela=200, pestanas=900, cartilago=0)); TOPE = TOPES['plena']   # triángulos de cada parte
MAPA = dict(pelvis='pelvis', spine_02='columna', spine_03='columna1', spine_05='columna2', neck_01='cuello', head='cabeza')
for a, b in (('l', 'i'), ('r', 'd')): MAPA.update({f'clavicle_{a}': f'clavicula_{b}', f'upperarm_{a}': f'brazo_{b}', f'lowerarm_{a}': f'antebrazo_{b}', f'hand_{a}': f'mano_{b}', f'thigh_{a}': f'muslo_{b}', f'calf_{a}': f'pierna_{b}', f'foot_{a}': f'pie_{b}', f'ball_{a}': f'punta_{b}'})
GESTOS = ['parpadeo', 'sonrisa', 'cejas', 'boca', 'mira_x', 'mira_y']; DOCE = np.radians(12)
suave = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - .055)


def rlr5(f):
    b = Path(f).read_bytes(); n = struct.unpack('<I', b[4:8])[0]; j = json.loads(b[8:8 + n]); T = dict(f='<f4', h='<i2', b='i1', H='<u2', B='u1', I='<u4')
    return j, {k: np.frombuffer(b, T[t], c, 8 + n + o) for k, (o, c, t) in j['partes'].items()}


MIA = DATOS if ID in ('v51', 'h1') else DATOS / ID                                      # la 5.1 y el H1 son los moldes: están en la raíz
J, P = rlr5(MIA / 'ella.bin'); JR, R = rlr5(DATOS / 'ropa_diario.bin'); JP, H = rlr5(MIA / 'pelo.bin'); ella = json.loads((MIA / 'ella.json').read_text()) if (MIA / 'ella.json').exists() else dict(pelo=dict(raiz=[.0055, .0030, .0020], punta=[.066, .034, .018], vari=.8), ojo=dict(tinte=[1.38, .82, .56]))   # la 5.1 trae sus colores en web/cinco/persona.js
hu, pa, q0 = J['huesos'], J['padre'], np.array(J['reposo'], float)[:, :3]; G = J['gestos']
T = lambda n, lado=None: (lambda im: np.asarray(im if not lado else im.resize((lado, lado), Image.LANCZOS), np.float32) / 255)(Image.open((MIA / 't' if n in ('cara_u', 'iris') or n == 'pelo' and (MIA / 't/pelo.webp').exists() else DATOS / 't') / (n + '.webp')).convert('RGB'))

# ── El esqueleto de la isla ──
jr, Br = glb.abre(GENTE / (REF + '.glb')); sk = jr['skins'][0]; ju = sk['joints']; nom = [jr['nodes'][k]['name'] for k in ju]; pad = {h: k for k, n in enumerate(jr['nodes']) for h in n.get('children', [])}; padre = [ju.index(pad[k]) if pad.get(k) in ju else -1 for k in ju]


def mq(q): x, y, z, w = np.array(q, float) / np.linalg.norm(q); return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


orden = sorted(range(22), key=lambda i: (lambda f: f(f, i))(lambda f, i: 0 if padre[i] < 0 else 1 + f(f, padre[i])))
Rr, pr = np.zeros((22, 3, 3)), np.zeros((22, 3))
for i in orden:
    n = jr['nodes'][ju[i]]; r, t = mq(n.get('rotation', [0, 0, 0, 1])), np.array(n.get('translation', [0, 0, 0]), float); k = padre[i]
    Rr[i], pr[i] = (r, t) if k < 0 else (Rr[k] @ r, pr[k] + Rr[k] @ t)
suyo = {v: hu.index(k) for k, v in MAPA.items()}                                       # hueso de la isla → el mío


def gira(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v, c = np.cross(a, b), a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)


ABRE = 7.                                                                                # grados que se separan los brazos: su cadera es más ancha y las manos tocaban el muslo
abre = lambda g, s: (lambda a: np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]))(np.radians(g) * s)
HIJO = {f'{a}_{l}': f'{b}_{l}' for l in 'id' for a, b in (('clavicula', 'brazo'), ('brazo', 'antebrazo'), ('antebrazo', 'mano'), ('muslo', 'pierna'), ('pierna', 'pie'))}
Rm, pm = {}, {}                                                                         # cuánto gira cada hueso mío para quedar en la pose de la isla, y dónde queda
for i in orden:
    n = nom[i]; k = padre[i]; b = suyo[n]; Rk = np.eye(3) if k < 0 else Rm[nom[k]]
    pm[n] = q0[b] if k < 0 else pm[nom[k]] + Rk @ (q0[b] - q0[suyo[nom[k]]])
    if n in HIJO: c = suyo[HIJO[n]]; meta = pr[nom.index(HIJO[n])] - pr[i]; meta = (abre(ABRE, np.sign(meta[0])) if n[:6] == 'brazo_' else np.eye(3)) @ meta; Rk = gira(Rk @ (q0[c] - q0[b]), meta) @ Rk
    if n.startswith('pie_'): Rk = np.eye(3)                                             # el pie sigue plano en el piso
    Rm[n] = Rk
aquien = []                                                                             # cada hueso mío, a cuál de los 22 le toca
for b in range(len(hu)):
    k = b
    while k >= 0 and hu[k] not in MAPA: k = pa[k]
    aquien.append(nom.index(MAPA[hu[k]]) if k >= 0 else nom.index('pelvis'))
PARTE = dict(upperarm='brazo', lowerarm='antebrazo', thigh='muslo', calf='pierna'); DEDO = dict(thumb='pulgar', index='indice', middle='medio', ring='anular', pinky='menique')


def extra(n):                                                                           # cómo se llaman aquí los huesos que la isla no traía
    if n in ('spine_01', 'spine_04', 'neck_02', 'jaw'): return dict(spine_01='columna_a', spine_04='columna_b', neck_02='cuello_b', jaw='mandibula')[n]
    l = dict(l='i', r='d')[n[-1]]; q = n[:-2].split('_')
    if q[0] == 'eye': return 'ojo_' + l
    return f'{PARTE[q[0]]}_giro{int(q[2])}_{l}' if 'twist' in q else f"{DEDO[q[0]]}{0 if q[1] == 'metacarpal' else int(q[1])}_{l}"


MAS = [b for b in range(len(hu)) if hu[b] not in MAPA and hu[b] != 'root']; TODOS = nom + [extra(hu[b]) for b in MAS]; suelto = np.array([nom.index(MAPA[n]) if n in MAPA else 0 if n == 'root' else 22 + MAS.index(b) for b, n in enumerate(hu)])
aquien = np.array(aquien); RM = np.array([Rm[n] for n in nom]); PM = np.array([pm[n] for n in nom]); Q = np.array([q0[suyo[n]] for n in nom])
print('se acomoda:', {n: round(float(np.degrees(np.arccos(np.clip((np.trace(Rm[n]) - 1) / 2, -1, 1)))), 1) for n in ('clavicula_i', 'brazo_i', 'antebrazo_i', 'muslo_i', 'pierna_i')})


def junta_pesos(j, w):
    n = len(j); A = np.zeros((n, 22), np.float32); np.add.at(A, (np.arange(n)[:, None].repeat(j.shape[1], 1), aquien[j]), w); return A


def posa(p, A, v=False):                                                                # lleva puntos (o direcciones) a la pose de la isla
    s = np.einsum('kij,nj->nki', RM, p) if v else np.einsum('nkij,nkj->nki', np.broadcast_to(RM, (len(p), 22, 3, 3)), p[:, None] - Q[None]) + (PM0 if 'PM0' in globals() else PM)[None]
    return (s * A[..., None]).sum(1)


def cuatro(A):
    j = np.argsort(-A, 1)[:, :4]; w = np.take_along_axis(A, j, 1); w /= w.sum(1, keepdims=True); j = np.where(w > 0, j, 0); return j.astype(np.uint8), w.astype(np.float32)


def deltas(X, M, n, nv):
    """Los 52 gestos de una malla → {gesto: desplazamiento}."""
    out = {}; k = 0
    for g, c, e in M.get(n, []):
        d = np.zeros((nv, 3), np.float32); i = X[n + '.fi'][k:k + c]; d[i] = X[n + '.fp'][3 * k:3 * (k + c)].reshape(-1, 3) * (e / 32767); k += c
        if g < len(G): out[G[g]] = d
    return out


SEIS = dict(parpadeo=[('EyeBlinkLeft', 1), ('EyeBlinkRight', 1)], sonrisa=[('MouthSmileLeft', .85), ('MouthSmileRight', .85), ('CheekSquintLeft', .35), ('CheekSquintRight', .35), ('MouthDimpleLeft', .2), ('MouthDimpleRight', .2)],
            cejas=[('BrowInnerUp', .7), ('BrowOuterUpLeft', .8), ('BrowOuterUpRight', .8)], boca=[('JawOpen', .85), ('MouthFunnel', .15)], mira_x=[('EyeLookOutLeft', .4), ('EyeLookInRight', .4)], mira_y=[('EyeLookUpLeft', .45), ('EyeLookUpRight', .45)])
reduce = mul.reduce


def adelgaza(p, i, tope, n=None, extra=None, fijo=True):
    """Quita triángulos sin mover ni inventar puntos: así siguen valiendo sus pesos, sus gestos y su textura."""
    if len(i) <= tope: return i
    if not tope: return i[:0]
    at = np.ascontiguousarray(np.concatenate([x for x in (n, extra) if x is not None], 1), np.float32); pe = np.array([.25] * 3 + [1.] * (at.shape[1] - 3), np.float32)
    s, pos, sal = np.ascontiguousarray(i.ravel(), np.uint32), np.ascontiguousarray(p, np.float32), np.zeros(i.size, np.uint32)
    k = reduce(sal, s, s.size, pos, len(pos), 12, at, at.strides[0], pe, at.shape[1], None, tope * 3, .05, 1 if fijo else 0, None); return sal[:k].reshape(-1, 3).astype(np.int64)


PIEZAS = []                                                                             # (material, atributos, índices)


VIVA = .55                                                                              # cuánto rubor le pone la isla a su piel: a los morenos les va entero, en ella salían manchas rojas (debajo de .5 lo toma por boca)


CARA = ('cara', 'dientes', 'pestanas')                                                  # lo que lleva los 52 gestos; los ojos giran con su hueso


def pieza(mat, X, M, n, ver=None, zona=(VIVA, 0, 1), uv=None, franja=False):
    p, nn, u = X[n + '.p'].reshape(-1, 3).astype(float), X[n + '.n'].reshape(-1, 3) / 32767., X[n + '.uv'].reshape(-1, 2)
    i = (ver if ver is not None else X[n + '.i']).reshape(-1, 3).astype(np.int64); A = junta_pesos(X[n + '.j'].reshape(len(p), -1), X[n + '.w'].reshape(len(p), -1) / 255.); A /= A.sum(1, keepdims=True)
    D = deltas(X, M, n, len(p)); D6 = [sum((D[g] * f for g, f in SEIS[k] if g in D), np.zeros_like(p)) for k in GESTOS]
    if n.startswith('ojo'):                                                             # el ojo gira de verdad: doce grados por unidad
        c = q0[hu.index('eye_l' if n == 'ojo_i' else 'eye_r')]; r = p - c; a = DOCE; D6[4] = np.stack([r[:, 0] * (np.cos(a) - 1) + r[:, 2] * np.sin(a), 0 * r[:, 0], r[:, 2] * (np.cos(a) - 1) - r[:, 0] * np.sin(a)], 1); D6[5] = np.stack([0 * r[:, 0], r[:, 1] * (np.cos(a) - 1) + r[:, 2] * np.sin(a), r[:, 2] * (np.cos(a) - 1) - r[:, 1] * np.sin(a)], 1)
    if n == 'tenis_suela': _, uno, inv = np.unique(np.round(np.c_[p * 2e4, nn * (0 if HOMBRE and TOPE is TOPES['ligera'] else 4)]).astype(int), axis=0, return_index=True, return_inverse=True); i = uno[inv.ravel()][i]
    if HOMBRE and n == 'piel_cuerpo': y = de_ella(p[i][:, :, 1]).mean(1); i = i[~((y > .13) & (y < 1.22) & (np.abs(p[i][:, :, 0]).mean(1) < .24))]        # bajo la ropa no lleva piel: así nada se asoma al moverse
    z = np.tile(np.array(zona, np.float32), (len(p), 1)) if isinstance(zona, tuple) else zona(p, nn)
    i = adelgaza(p, i, TOPE[n], nn, np.concatenate([d * 12 for d in D6], 1) if n == 'piel_cara' else z[:, :1] * .6 if franja else None, TOPE is TOPES['plena'] or n[:5] != 'tenis')
    if not len(i): return
    J8, W8 = X[n + '.j'].reshape(len(p), -1), X[n + '.w'].reshape(len(p), -1) / 255.; F_ = np.zeros((len(p), len(TODOS)), np.float32); np.add.at(F_, (np.arange(len(p))[:, None].repeat(J8.shape[1], 1), suelto[J8]), W8); JJ, WW = cuatro(F_)
    q, m = posa(p, A), posa(nn, A, True); m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-9; jj, w = cuatro(A)
    at = dict(p=q, n=m, uv=u if uv is None else uv(p), j=jj, w=w, J=JJ, W=WW, z=z, **{f'g{k}': posa(d, A, True) for k, d in enumerate(D6)}, **({f'G{k}': posa(D[g], A, True) if g in D else np.zeros_like(p) for k, g in enumerate(G)} if mat in CARA else {})); vivos, r = np.unique(i, return_inverse=True)
    PIEZAS.append((mat, {k: v[vivos] for k, v in at.items()}, r.reshape(-1, 3))); print(f'{n:12s} {len(r):6d} triángulos {len(vivos):6d} puntos')


# ── Dónde cae cada punto de la cara en su textura (para pintar cuello y cuero cabelludo) ──
L = 1024; cp, cu = P['piel_cara.p'].reshape(-1, 3), P['piel_cara.uv'].reshape(-1, 2); ci = P['piel_cara.i'].reshape(-1, 3); cuero = P['piel_cara.cu'].reshape(-1)[:len(cp)] / 255.
MAP = np.full((L, L, 5), np.nan, np.float32); dat = np.concatenate([cp, cuero[:, None], np.ones((len(cp), 1))], 1)
for t in ci:                                                                            # cada triángulo, con sus valores repartidos
    a = cu[t] * L; x0, y0 = np.maximum(np.floor(a.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(a.max(0)).astype(int) + 1, L - 1)
    if x1 <= x0 or y1 <= y0: continue
    X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); d = (a[1, 1] - a[2, 1]) * (a[0, 0] - a[2, 0]) + (a[2, 0] - a[1, 0]) * (a[0, 1] - a[2, 1])
    if abs(d) < 1e-9: continue
    w0 = ((a[1, 1] - a[2, 1]) * (X - a[2, 0]) + (a[2, 0] - a[1, 0]) * (Y - a[2, 1])) / d; w1 = ((a[2, 1] - a[0, 1]) * (X - a[2, 0]) + (a[0, 0] - a[2, 0]) * (Y - a[2, 1])) / d; w2 = 1 - w0 - w1; s = (w0 > -.35) & (w1 > -.35) & (w2 > -.35)
    MAP[y0:y1 + 1, x0:x1 + 1][s] = (w0[..., None] * dat[t[0]] + w1[..., None] * dat[t[1]] + w2[..., None] * dat[t[2]])[s]
hay = ~np.isnan(MAP[..., 0]); ix = cv2.distanceTransformWithLabels((~hay).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)[1]; pix = np.zeros((ix.max() + 1, 5), np.float32); pix[ix[hay]] = MAP[hay]; MAP = pix[ix]
alto, cue = de_ella(MAP[..., 1]).astype(np.float32), np.clip(MAP[..., 3], 0, 1); grande = lambda m, n: cv2.resize(m, (n, n), interpolation=cv2.INTER_LINEAR)

# ── Texturas ──
def bordado():                                                                          # el «Isla La Encantada» del pecho: el mismo de los uniformes de siempre
    j, B_ = glb.abre(GENTE / 'p14.glb'); m = next(m for m in j['materials'] if m['name'] == 'bordado'); return np.asarray(mul.imagen(j, B_, m['pbrMetallicRoughness']['baseColorTexture']['index']), np.float32) / 255


TONO_51 = np.array([.855, .812, .709])                                                       # el tono de la 5.1 sobre su molde (el del hombre viene medido contra ella)
F = 1536; foto, molde = lin(T('cara_u', F)), lin(T('cara_c', F)); y = grande(alto, F); anillo = (y > 1.535) & (y < 1.56) & (np.abs(grande(MAP[..., 0], F)) < .06); medio = lambda im, s: np.median(im[s], 0)
cuello = medio(foto, anillo); gan = np.array(ella['tono_cuerpo']) * TONO_51 if HOMBRE else cuello / medio(molde, anillo); base = lin(np.array([0xb7, 0x8b, 0x71]) / 255.) * gan; tela_en = lambda c: cv2.GaussianBlur(cv2.dilate((c[..., 2] > c[..., 0] * .92).astype(np.float32), np.ones((3, 3), np.uint8), iterations=max(1, len(c) // 160)), (0, 0), len(c) / 400)[..., None]
sin_ropa = lambda c: (lambda m: c * (1 - m) + base / gan * m)(tela_en(c))
raiz, punta = np.array(ella['pelo']['raiz']), np.array(ella['pelo']['punta']); tono = np.clip(.45 * raiz + .35 * punta, 0, 1); tono = np.clip(.3 * raiz + .62 * punta, 0, 1) if SIETE and punta.sum() > .5 else tono      # a las rubias se les veía la raya oscura
k = suave(*((1.514, 1.557) if HOMBRE else (1.50, 1.545)), y)[..., None]; cara = foto * k + sin_ropa(molde) * gan * (1 - k); gz = grande(suave(.35, 1, cue) if HOMBRE or JP.get('tarjetas') else np.maximum(suave(.35, 1, cue), suave(1.703, 1.722, alto)), F)[..., None]
x, zz = grande(MAP[..., 0], F), grande(MAP[..., 2], F); raya = np.abs(x * ella.get('raya', 1) - .010 - .015 * (.02 - np.clip(zz, -.05, .09))); raya = 0 * raya if HOMBRE or JP.get('tarjetas') else (1 - suave(.0008, .0030, raya)) * (y > 1.66) * (zz > -.05)
cara = cara * (1 - gz) + (tono * (1 - .5 * raya[..., None]) + cuello * .75 * .5 * raya[..., None]) * gz
nor = lambda n, l, m: (lambda c: np.stack([c[..., 0], 1 - c[..., 1], c[..., 2]], -1) * (1 - m) + np.array([.5, .5, 1.]) * m)(T(n, l))                                  # mis relieves vienen con el verde al revés
rug = T('cara_r', 512); orm_cara = np.stack([grande(np.squeeze(gz).astype(np.float32), 512) * .85, np.clip(rug[..., 1] + .06, .42, .9), np.zeros((512, 512), np.float32)], -1)
Bc = sin_ropa(lin(T('cuerpo_c', 1024))); rb = T('cuerpo_r', 256); orm_cuerpo = np.stack([0 * rb[..., 1], np.clip(rb[..., 1] * .5 + .28, .46, .8), 0 * rb[..., 1]], -1)
O = 768 if ella.get('senas') else 512; e = lin(T('esclera', O)) * .92; e = e.mean(-1, keepdims=True) * .45 + e * .55; yy, xx = np.mgrid[0:O, 0:O]; c = np.stack([xx, yy], -1) / O + .5 / O - .5; r = np.linalg.norm(c, axis=-1); IR = .158; qi = c / IR * .455 + .5; ir = lin(cv2.remap(T('iris', O), (qi[..., 0] * O).astype(np.float32), (qi[..., 1] * O).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)) * 1.7 * np.array(ella['ojo']['tinte']); _an = ir[(r > IR * .45) & (r < IR * .8)].mean(0); _g = _an @ [.21, .72, .07]; _sat = 1 - _an.min() / _an.max(); ir = _g + (ir - _g) * (1 - (0 if ella.get('senas') else .5) * float(suave(.62, .95, _sat) * suave(.10, .20, _g))); ir *= min(1, (.105 if SIETE and HOMBRE else .15 if ella.get('senas') else .08) / _g); ir *= (1 - .78 * suave(.78, 1., r / IR))[..., None];   # ni fosforescente ni más claro que un ojo de verdad: el ámbar y el verde muy vivos se apagan
bo = (1 - suave(IR * .90, IR * 1.07, r))[..., None]; ojo = e * (1 - bo) + ir * bo
at = T('pelo', 1024); pel = (raiz + (punta - raiz) * suave(0, .55, at[..., 1])[..., None]) * (1 + (at[..., 2:3] - .5) * ella['pelo'].get('vari', .85)); PELO = np.concatenate([srgb(np.clip(pel, 0, 1)), at[..., :1]], -1)
pt = T('pestanas', 1024)[..., :1]; PEST = np.concatenate([np.tile(np.array([.05, .032, .024], np.float32), (1024, 1024, 1)), suave(.05, .5, pt)], -1)
TEX = dict(cara=(srgb(np.clip(cara, 0, 1)), 86), cara_n=(nor('cara_n', 1024, tela_en(lin(T('cara_c', 1024))) * (1 - suave(1.50, 1.545, grande(alto, 1024)))[..., None]), 88), cara_o=(orm_cara, 80), cuerpo=(srgb(np.clip(Bc * (1 if COMUN else gan), 0, 1)), 82), cuerpo_n=(nor('cuerpo_n', 1024, tela_en(lin(T('cuerpo_c', 1024)))), 84), cuerpo_o=(orm_cuerpo, 78), ojo=(srgb(np.clip(ojo, 0, 1)), 88), dientes=(T('dientes_c', 512) * .92, 82), bordado=(bordado(), 90), pelo=(PELO, 84), pestanas=(PEST, 80), blanca=(np.ones((8, 8, 3), np.float32), 90), blanda=(np.tile(np.array([0, .62, 0], np.float32), (8, 8, 1)), 90))

# ── Las piezas (los ojos primero: la isla busca ahí a dónde mira) ──
parpado = lambda p, n: np.stack([0 * p[:, 0], 0 * p[:, 0] + 1, 1 - .45 * suave(.002, .0105, p[:, 1] - (p[:, 1].min() + p[:, 1].max()) / 2)], 1).astype(np.float32)
sombra_cuello = lambda p, n: np.stack([0 * p[:, 0] + VIVA, 0 * p[:, 0], 1 - .35 * suave(.2, .8, -n[:, 1]) * suave(1.44, 1.50, de_ella(p[:, 1])) * (1 - suave(1.57, 1.60, de_ella(p[:, 1])))], 1).astype(np.float32)
Mj, Mr = J['mallas'], JR['mallas']; pies = float(P['piel_cuerpo.p'].reshape(-1, 3)[:, 1].min())
cil = lambda p: np.stack([np.arctan2(p[:, 0] - np.where(de_ella(p[:, 1]) < .82, np.sign(p[:, 0]) * .09, 0), p[:, 2] + .01) * .075 + np.where(de_ella(p[:, 1]) < .82, np.sign(p[:, 0]) * .2, 0) + .5, p[:, 1] * .45 + .1], 1)


def orillas():
    """Los puntos de las cuatro orillas de la playera (cuello, mangas y ruedo), con el ancho de su franja."""
    p = R['playera.p'].reshape(-1, 3).astype(float); t = R['playera.i'].reshape(-1, 3).astype(int); _, u, inv = np.unique(np.round(p * 1e5).astype(int), axis=0, return_index=True, return_inverse=True); t = inv.ravel()[t]
    e, c = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0, return_counts=True); a, b = p[u][e[c == 1][:, 0]], p[u][e[c == 1][:, 1]]; q = np.concatenate([a * (1 - k) + b * k for k in (0, .5)])
    y = de_ella(q[:, 1]); return q, np.where(y > 1.33, .017, np.where(np.abs(q[:, 0]) > (.23 if HOMBRE else .19), .017, .024))


def franja(p, n):
    """Uniforme: x = .5 en la raya donde cambia el color (cuello, mangas y ruedo). La isla lo pinta parejo, sin dientes."""
    from scipy.spatial import cKDTree
    q, an = orillas(); x = np.max([np.clip(1 - cKDTree(q[an == w]).query(p)[0] / (2 * w), 0, 1) for w in np.unique(an)], 0); return np.stack([x, 0 * x, 0 * x + 1], 1).astype(np.float32)


def parche(mat, cx, cy, ancho, alto_p, nx, ny, sube, plano=False):
    """Un rectángulo pegado al frente de la playera: el bordado sigue la tela; la placa del nombre es plana."""
    from scipy.interpolate import LinearNDInterpolator
    from scipy.spatial import cKDTree
    p, n = R['playera.p'].reshape(-1, 3).astype(float), R['playera.n'].reshape(-1, 3) / 32767.; k = (n[:, 2] > .15) & (de_ella(p[:, 1]) > 1.1); fz = LinearNDInterpolator(p[k][:, :2], p[k][:, 2]); u, v = [q.ravel() for q in np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny))]
    x, y = cx + (u - .5) * ancho, cy + (.5 - v) * alto_p; h = .004; nn = np.stack([-(fz(x + h, y) - fz(x - h, y)) / (2 * h), -(fz(x, y + h) - fz(x, y - h)) / (2 * h), 0 * x + 1], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    if plano:
        N = nn.mean(0); N /= np.linalg.norm(N); X_ = np.cross([0, 1, 0], N); X_ /= np.linalg.norm(X_); Y_ = np.cross(N, X_); c = np.array([cx, cy, 0]); q = X_ * ((u - .5) * ancho)[:, None] + Y_ * ((.5 - v) * alto_p)[:, None]; z0 = max(fz(cx + a[0], cy + a[1]) - a[2] for a in q); q = q + [cx, cy, z0] + N * sube; nn = np.tile(N, (len(q), 1))
    else: q = np.stack([x, y, fz(x, y)], 1) + nn * sube
    b = cKDTree(p).query(q if not plano else np.tile([[cx, cy, float(fz(cx, cy))]], (len(q), 1)))[1]; J8, W8 = R['playera.j'].reshape(len(p), -1)[b], R['playera.w'].reshape(len(p), -1)[b] / 255.; A = junta_pesos(J8, W8); A /= A.sum(1, keepdims=True); F_ = np.zeros((len(q), len(TODOS)), np.float32); np.add.at(F_, (np.arange(len(q))[:, None].repeat(J8.shape[1], 1), suelto[J8]), W8); JJ, WW = cuatro(F_); jj, w = cuatro(A)
    i = np.array([[a, a + nx, a + 1, a + 1, a + nx, a + nx + 1] for r_ in range(ny - 1) for a in range(r_ * nx, r_ * nx + nx - 1)]).reshape(-1, 3); m = posa(nn, A, True); PIEZAS.append((mat, dict(p=posa(q, A), n=m / np.linalg.norm(m, axis=1, keepdims=True), uv=np.stack([u, v], 1), j=jj, w=w, J=JJ, W=WW, z=np.tile(np.array([0, 0, 1], np.float32), (len(q), 1))), i))


def cabeza():
    pieza('ojo', P, Mj, 'ojo_i', zona=parpado); pieza('ojo', P, Mj, 'ojo_d', zona=parpado); pieza('cara', P, Mj, 'piel_cara', ver=R['ver.piel_cara'], zona=sombra_cuello); pieza('cara', P, Mj, 'cartilago'); pieza('dientes', P, Mj, 'dientes', zona=(0, 0, .85)); pieza('pestanas', P, Mj, 'pestanas', zona=(1, 0, 1))


def vestida(uniforme):
    pieza('cuerpo', P, Mj, 'piel_cuerpo', ver=R['ver.piel_cuerpo']); pieza('camisa', R, Mr, 'playera', zona=franja if uniforme else (0, 0, 1), uv=cil, franja=uniforme); pieza('pantalon', R, Mr, 'pantalon', zona=(0, 0, 1), uv=cil); pieza('tenis', R, Mr, 'tenis', zona=(0, 0, 1), uv=cil); pieza('tenis', R, Mr, 'tenis_suela', zona=(0, 0, 1), uv=cil)
    if uniforme: parche('bordado', .080 if HOMBRE else .066, a_el(1.318), .084, .052, 9, 6, .0016); parche('placa', -.080 if HOMBRE else -.066, a_el(1.322), .058, .0182, 3, 2, .0022, True)


def cuelga(p):
    A = np.zeros((len(p), 22), np.float32); y = p[:, 1]
    if HOMBRE: A[:, nom.index('cabeza')] = 1; return A                                  # pelo corto: va firme con la cabeza
    k1, k2 = 1 - suave(1.50, 1.60, y), 1 - suave(1.36, 1.50, y); A[:, nom.index('cabeza')] = 1 - k1; A[:, nom.index('cuello')] = k1 * (1 - k2); A[:, nom.index('columna2')] = k1 * k2; return A


# ── El pelo: menos mechones, más anchos y con menos dobleces; cuelga de la cabeza, el cuello y la espalda ──
TARJ = bool(HOMBRE or JP.get('tarjetas'))                                             # peinado de tarjetas sueltas (los de Unreal), no de hebras
hp, hn, ht = H['p'].reshape(-1, 3).astype(float), H['n'].reshape(-1, 3) / 32767., H['t'].reshape(-1, 4) / 127.; huv = H['uv'].reshape(-1, 2); N = JP['puntos']; hi = H['i'].reshape(-1, 3); print('pelo:', len(hp), 'puntos, guías de', N)
todo = hp
if not TARJ:
    _, veces = np.unique(np.cumsum(np.r_[0, np.diff(hi.min(1)) > 2]), return_counts=True); m = int(np.median(veces)) // 2 + 1  # escalones de cada mechón (dos puntos por escalón)
    E = m; nm = len(hp) // (E * 2); print('mechones', nm, 'de', E, 'escalones'); assert nm * E * 2 == len(hp)
    hp, hn, huv = (a.reshape(nm, E, 2, -1) for a in (hp, hn, huv)); az = np.random.default_rng(7).random(nm); todo = hp.mean(2).reshape(-1, 3); CRUDO = hp, hn, huv


def pelo_largo(parte, escalones, ancho):
    """`parte`: qué fracción de los mechones se queda; con menos, cada uno va más ancho."""
    hp, hn, huv = CRUDO; E = hp.shape[1]; deja = az < parte; esc = np.unique(np.linspace(0, E - 1, escalones).round().astype(int))
    hp, hn, huv = hp[deja][:, esc], hn[deja][:, esc], huv[deja][:, esc]; cen = hp.mean(2, keepdims=True); hp = cen + (hp - cen) * ancho; nm, E = hp.shape[:2]
    heb = np.gradient(cen[:, :, 0], axis=1); heb /= np.linalg.norm(heb, axis=-1, keepdims=True) + 1e-9; heb = np.repeat(heb[:, :, None], 2, 2)
    s = np.arange(E - 1); q = np.stack([2 * s, 2 * s + 1, 2 * s + 2, 2 * s + 1, 2 * s + 3, 2 * s + 2], 1).reshape(-1, 3); I = (q[None] + (np.arange(nm) * E * 2)[:, None, None]).reshape(-1, 3)
    hp, hn, huv, heb = (a.reshape(-1, a.shape[-1]) for a in (hp, hn, huv, heb))
    remata(hp, hn, huv, heb, I)


def remata(hp, hn, huv, heb, I):
    A = cuelga(hp); y = hp[:, 1]
    cab = np.array([0, a_el(1.64), .01]); d = (hp - cab) * [1, .8, 1]; ang = np.floor(np.arctan2(d[:, 0], d[:, 2]) / np.pi * 14).astype(int) * 100 + np.floor(hp[:, 1] * 40).astype(int); _, inv = np.unique(ang, return_inverse=True); inv = inv.ravel(); ra = np.linalg.norm(d[:, [0, 2]], axis=1); mx = np.zeros(inv.max() + 1); np.maximum.at(mx, inv, ra); hondo = np.clip(1 - (mx[inv] - ra) / .035, 0, 1)
    jj, w = cuatro(A); PIEZAS.append(('pelo', dict(p=posa(hp, A), n=posa(hn, A, True), uv=huv, j=jj, w=w, J=jj, W=w, z=np.stack([0 * y, 0 * y, .45 + .55 * hondo], 1).astype(np.float32), h=posa(heb, A, True)), I)); print('pelo', len(I), 'triángulos')


def pelo_corto(parte, tope, ancho):
    """El de hombre viene en tarjetas sueltas de varios tamaños: se queda una parte, cada una más ancha, y se le quitan dobleces."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n, l = connected_components(coo_matrix((np.ones(2 * len(hi)), (np.r_[hi[:, 0], hi[:, 1]], np.r_[hi[:, 1], hi[:, 2]])), (len(hp), len(hp))), directed=False); az = np.random.default_rng(7).random(n)
    _, f = np.unique(np.c_[l, (huv[:, 1] * 2048).round()], axis=0, return_inverse=True); f = f.ravel(); cen = np.stack([np.bincount(f, hp[:, a]) / np.bincount(f) for a in range(3)], 1)[f]; q = cen + (hp - cen) * ancho
    I = adelgaza(q, hi[az[l[hi[:, 0]]] < parte].astype(np.int64), tope, hn, huv * .5, False); u, r = np.unique(I, return_inverse=True); remata(q[u], hn[u], huv[u], ht[u, :3], r.reshape(-1, 3))


# ── Figuras: el mismo cuerpo con otra silueta. Se mueven igual la piel y la ropa, así nada atraviesa nada ──
#   cadera, cintura y busto (o pecho): cuánto se ensancha · atras: glúteo · pierna: muslo.  '' es la de siempre
FIGURAS = dict(f={'': None, 'b': dict(cadera=.060, cintura=-.045, busto=.10, atras=.11, pierna=.030), 'c': dict(cadera=-.010, cintura=-.035, busto=.0, atras=.07, pierna=.020, espalda=.035), 'd': dict(cadera=-.050, cintura=-.050, busto=-.06, atras=-.02, pierna=-.045)},
               m={'': None, 'b': dict(cadera=.0, cintura=-.01, busto=.09, atras=.05, pierna=.045, espalda=.050), 'c': dict(cadera=-.035, cintura=-.050, busto=-.03, atras=.0, pierna=-.045, espalda=-.015), 'd': dict(cadera=.0, cintura=-.045, busto=.05, atras=.04, pierna=.0, espalda=.030)})
FIG = '' if COMUN else ella.get('figura', '')


def figura(piezas, cual):
    d = FIGURAS['m' if HOMBRE else 'f'][cual]
    if not d: return piezas
    piso_ = min(q['p'][:, 1].min() for _, q, _ in piezas); tronco = [k for k, n in enumerate(nom) if n in ('pelvis', 'columna', 'columna1', 'columna2') or n[:5] == 'muslo']; ca = lambda y, c, s: np.exp(-((y - c) / s) ** 2)
    for i, (m, a, t) in enumerate(piezas):
        if m not in ('cuerpo', 'camisa', 'pantalon', 'vivo', 'bordado', 'placa'): continue
        p = a['p'].copy(); w = (a['w'] * np.isin(a['j'], tronco)).sum(1); y = de_ella(p[:, 1] - piso_); x, z = p[:, 0], p[:, 2]
        kx = d['cadera'] * ca(y, .93, .13) + d['cintura'] * ca(y, 1.09, .085) + d['pierna'] * ca(y, .70, .15) + d.get('espalda', 0) * ca(y, 1.29, .10) + .35 * d['busto'] * ca(y, 1.25, .07); kz = np.where(z > 0, d['busto'] * ca(y, 1.25, .075) + .5 * d['cintura'] * ca(y, 1.09, .085), d['atras'] * ca(y, .92, .085) + .5 * d['cintura'] * ca(y, 1.09, .085)) + .5 * d['pierna'] * ca(y, .70, .15)
        p[:, 0] += x * kx * w; p[:, 2] += z * kz * w; a = dict(a, p=p); piezas[i] = (m, a, t)
    return piezas


def hace(grado, con_cabeza, ropa, fig=''):
    """Arma una lista de piezas. grado: plena | ligera · ropa: None | 'cuerpo' | 'uniforme'"""
    global PIEZAS, TOPE
    PIEZAS, TOPE = [], TOPES[grado]
    if con_cabeza: cabeza(); pelo_corto(*((.80, 22000, 1.15) if grado == 'plena' else (.34, 6000, 1.8))) if TARJ else pelo_largo(*((.70, 11, 1.25) if grado == 'plena' else (.24, 7, 2.1)))
    if ropa: vestida(ropa == 'uniforme'); figura(PIEZAS, fig or FIG)
    return PIEZAS


# ── Escribe el archivo ──
def vista(b, **o): B.extend(b'\0' * (-len(B) % 4)); g['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(b), **o)); B.extend(b); return len(g['bufferViews']) - 1


def acc(a, tipo, comp, destino=34962, **o):
    t = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}[comp]; a = np.ascontiguousarray(a, t); x = dict(bufferView=vista(a.tobytes(), **({'target': destino} if destino else {})), componentType=comp, count=len(a), type=tipo, **o)
    if destino != 34963: b = a.reshape(len(a), -1); x['min'], x['max'] = b.min(0).tolist(), b.max(0).tolist()
    g['accessors'].append(x); return len(g['accessors']) - 1


def gesto(d):
    """Un gesto guarda sólo los puntos que mueve."""
    k = np.nonzero(np.abs(d).max(1) > 4e-5)[0]; x = dict(componentType=5126, count=len(d), type='VEC3', min=np.minimum(d.min(0), 0).tolist(), max=np.maximum(d.max(0), 0).tolist())
    if len(k): x['sparse'] = dict(count=len(k), indices=dict(bufferView=vista(k.astype('<u2').tobytes()), componentType=5123), values=dict(bufferView=vista(d[k].astype('<f4').tobytes())))
    g['accessors'].append(x); return len(g['accessors']) - 1


LADO = dict(cara=640, cara_n=512, cara_o=128, cuerpo=512, cuerpo_n=512, cuerpo_o=128, ojo=192, dientes=192, pelo=512, pestanas=512, bordado=300)                       # tope de cada imagen en la ligera


def tex(n, ligera=False):
    a, cal = TEX[n]; f = io.BytesIO(); im = Image.fromarray((np.clip(a, 0, 1) * 255).round().astype(np.uint8)); L_ = LADO.get(n, 9999) / max(im.size)
    if ligera and L_ < 1: im = im.resize((round(im.width * L_), round(im.height * L_)), Image.LANCZOS); cal -= 6
    im.save(f, 'WEBP', quality=cal, method=5, exact=True, alpha_quality=45 if ligera else 70); g['images'].append({'name': n, 'mimeType': 'image/webp', 'bufferView': vista(f.getvalue())}); g['textures'].append({'sampler': 0, 'extensions': {'EXT_texture_webp': {'source': len(g['images']) - 1}}}); TEX[n] = len(g['textures']) - 1, len(f.getvalue()); return TEX[n][0]


rgb = lambda h: [float(v) for v in lin(np.array([int(h[k:k + 2], 16) for k in (1, 3, 5)]) / 255.)] + [1.]
DE_ARRIBA = '#f3f0e8 #cf6f86 #2f5f6c #dfc7d2 #26262b #9fb59b #b03a48 #a9c6de #7a2f3a #d6a94a #2b3a55 #b8a9d4 #eeeae0 #5fb6b0 #8c3b4a #7c8450 #bcd3c3 #44607e #c9698c #efe3b8 #4d6b57 #6d7fb3 #87a7c7 #a88bb0 #e6d36c'.split()
DE_ABAJO = '#26262b #eeeae0 #34465c #dfe1e0 #413a45 #6f7f8a #f3f0e8 #4a5a4c #50576b #2b3a55'.split()
FIJA = {1: ('#f3f0e8', '#2b3a55')} if HOMBRE else {1: ('#e2d9c8', '#34465c'), 2: ('#9dbbae', '#26262b'), 3: ('#cf6f86', '#efe9dd'), 4: ('#2a2b30', '#dfe1e0'), 5: ('#93b6cc', '#ece6da'), 6: ('#f3f0e8', '#26262b')}


DE_ARRIBA2 = DE_ARRIBA + '#1f3d3a #e8b4a0 #3b2c4d #f1d9b5 #5a7d9a #a34a28 #d8e2dc #6b2d5c #c5d86d #2e4057 #ef8a7b #7fb7be #474350 #f7c59f #355e3b #b5838d #e0fbfc #8d6a9f #c44536 #98c1d9 #54494b #f2e9e4 #4a7c59 #d1495b #edae49 #00798c #30638e #aab7c4'.split()
DE_ABAJO2 = DE_ABAJO + '#1d2a3a #cfc6b4 #5b4636 #3a3a3a #7a8b99 #b9b4a8'.split()


def ropa_serie(k):
    """Para las series largas: 53 de arriba × 16 de abajo, con contraste, sin repetir pareja."""
    claro = lambda h: np.dot(rgb(h)[:3], [.21, .72, .07]) ** (1 / 2.2); T_ = [(a, b) for a in DE_ARRIBA2 for b in DE_ABAJO2 if abs(claro(a) - claro(b)) > .16]; return T_[(k * 233) % len(T_)]


def ropa_de(n):
    """La misma ropa para todas las visitas, en colores que no se repiten (ninguno parecido a la piel): 25 de arriba × 10 de abajo, siempre con contraste entre las dos."""
    if n in FIJA: return FIJA[n]
    claro = lambda h: np.dot(rgb(h)[:3], [.21, .72, .07]) ** (1 / 2.2); usadas = set(FIJA.values()); az_ = np.random.default_rng(50)
    for k in range(2 if HOMBRE else 7, n + 1):
        c = DE_ARRIBA[(k * 7) % 25]; l = [p for p in DE_ABAJO if abs(claro(p) - claro(c)) > .18 and (c, p) not in usadas]; par = c, l[int(az_.integers(len(l)))]; usadas.add(par)
    return par


CAMISA, PANT = ('#f3f0e8', '#26262b') if EQUIPO or COMUN else ropa_serie(700 + NUM) if SIETE and NUM > 1 else ropa_serie(NUM) if VER[0] == 'M' and NUM > 1 or NUM > 100 else ropa_de(100 + NUM if VER[0] == 'M' else NUM); VIVO = '#a8834a'
MAT = dict(ojo=('cabeza', 'ojo', None, 'blanda', None), cara=('cabeza', 'cara', 'cara_n', 'cara_o', None), dientes=('cabeza', 'dientes', None, 'blanda', None), cara_lig=('cabeza', 'cara_lig', 'cara_n_lig', 'cara_o_lig', None), pestanas=('pelo', 'pestanas', None, None, None), pelo=('pelo', 'pelo', None, None, None), cuerpo=('cuerpo', 'cuerpo', 'cuerpo_n', 'cuerpo_o', None), camisa=('camisa', 'blanca', None, None, CAMISA), pantalon=('pantalon', 'blanca', None, None, PANT), tenis=('cuerpo', 'blanca', None, 'blanda', '#e9e6df'), vivo=('vivo', 'blanca', None, None, VIVO), bordado=('bordado', 'bordado', None, None, VIVO), placa=('placa', 'blanca', None, None, None))
TODA = hace('plena', not COMUN, 'uniforme' if EQUIPO else 'cuerpo')                        # completa: da las medidas y la figura de lejos
piso = min(a['p'][:, 1].min() for m, a, _ in TODA); baja = np.array([0, piso, 0])
PM0 = PM; PM = PM - baja; loc = np.array([PM[i] if padre[i] < 0 else Rr[padre[i]].T @ (PM[i] - PM[padre[i]]) for i in range(22)]); assert padre[0] < 0
pi = nom.index('pelvis'); largo = lambda p: p[pi][1] - (p[nom.index('pie_i')][1] + p[nom.index('pie_d')][1]) / 2; raz = float(largo(PM) / largo(pr)); fr = next(p for p in json.loads((GENTE / 'gente.json').read_text())['personas'] if p['id'] == REF)


def cuat(M):
    from scipy.spatial.transform import Rotation
    return Rotation.from_matrix(M).as_quat().tolist()


CRUDAS = dict(TEX)


TIRA = .3                                                                               # en la ligera, ojos y dientes van en una tira abajo de la foto de la cara (alto, respecto al ancho)
PARTE = dict(camisa=0., pantalon=.33, placa=.66, tenis=1.)                               # en la ligera, toda la ropa es una sola pieza: _ZONA.y dice qué es y molde_gente.js le pone su color


def une(piezas, ligera):
    """Junta lo que lleva el mismo material, para dibujar a cada mujer en pocas llamadas. En la ligera junta más: cara, ojos y dientes por un lado; toda la ropa por otro."""
    sal = {}
    for m, a, i in piezas:
        a = dict(a); q = m
        if ligera and m in ('ojo', 'dientes'):
            q = 'cara_lig'; a['uv'] = np.clip(a['uv'], .01, .99) * [TIRA, TIRA / (1 + TIRA)] + [0 if m == 'ojo' else TIRA, 1 / (1 + TIRA)]
        elif ligera and m == 'cara': q = 'cara_lig'; a['uv'] = a['uv'] * [1, 1 / (1 + TIRA)]
        elif ligera and m in PARTE: q = 'camisa'; a['z'] = np.array(a['z']); a['z'][:, 1] = PARTE[m]
        sal.setdefault(q, []).append((a, i))
    for q, l in sal.items():
        n = np.cumsum([0] + [len(a['p']) for a, _ in l]); ks = set().union(*(a for a, _ in l))
        yield q, {k: np.concatenate([a[k] if k in a else np.zeros((len(a['p']), 3), np.float32) for a, _ in l]) for k in ks if k != 'h' or all('h' in a for a, _ in l)}, np.concatenate([i + d for (_, i), d in zip(l, n)])


def fotos_ligeras():
    """La foto de la cara con su tira de ojos y dientes: color, relieve y brillo."""
    chica = lambda n, w, h: cv2.resize(np.asarray(CRUDAS[n][0], np.float32)[..., :3], (w, h), interpolation=cv2.INTER_AREA)
    for n, L_, de in (('cara', 640, ('ojo', 'dientes')), ('cara_n', 512, None), ('cara_o', 128, ('blanda', 'blanda'))):
        b = round(L_ * TIRA); o = np.empty((L_ + b, L_, 3), np.float32); o[:] = [.5, .5, 1.]; o[:L_] = chica(n, L_, L_)
        for k, x in enumerate(de or ()): o[L_:, k * b:(k + 1) * b] = chica(x, b, b)
        CRUDAS[n + '_lig'] = o, CRUDAS[n][1] - 6


def escribe(f, fino, piezas, ligera=False):
    """fino: con todos los huesos y los 52 gestos; si no, con los 22 y los clips (sólo sirve para sacar la figura de lejos)."""
    global g, B, TEX
    if fino: piezas = list(une(piezas, ligera))
    if fino and any(m == 'cara_lig' for m, *_ in piezas): fotos_ligeras()
    g = {'asset': {'version': '2.0', 'generator': 'Avatar · isla.py · ' + _RLR}, 'scene': 0, 'scenes': [{'nodes': []}], 'nodes': [], 'meshes': [], 'materials': [], 'textures': [], 'images': [], 'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497}], 'accessors': [], 'bufferViews': [], 'buffers': [{}], 'skins': [], 'animations': [], 'extensionsUsed': ['EXT_texture_webp'], 'extensionsRequired': ['EXT_texture_webp']}
    B = bytearray()
    TEX = dict(CRUDAS); con_ = {m for m, *_ in piezas}; t_ = {n: tex(n, ligera) for n in sorted({x for m in con_ for x in MAT[m][1:4] if x})}; print('texturas', {n: TEX[n][1] // 1024 for n in t_}, 'KB') if fino else None
    idm = {}
    for k, (n, c, no, o, co) in MAT.items():
        if k not in con_: continue
        m = {'name': n, 'doubleSided': n in ('pelo', 'camisa', 'pantalon'), 'pbrMetallicRoughness': {'metallicFactor': 0., 'roughnessFactor': 1. if n != 'pelo' else .55, 'baseColorTexture': {'index': t_[c]}}}
        if no: m['normalTexture'] = {'index': t_[no]}
        if o: m['pbrMetallicRoughness']['metallicRoughnessTexture'] = {'index': t_[o]}
        if co: m['pbrMetallicRoughness']['baseColorFactor'] = rgb(co)
        if n == 'pelo': m.update(alphaMode='MASK', alphaCutoff=.4)
        if n == 'bordado': m.update(alphaMode='BLEND')
        idm[k] = len(g['materials']); g['materials'].append(m)
    mallas = {}
    for m, a, i in piezas:
        at = dict(POSITION=acc(a['p'] - baja, 'VEC3', 5126), NORMAL=acc(a['n'], 'VEC3', 5126), TEXCOORD_0=acc(a['uv'], 'VEC2', 5126), JOINTS_0=acc(a['J' if fino else 'j'], 'VEC4', 5121), WEIGHTS_0=acc(a['W' if fino else 'w'], 'VEC4', 5126), _ZONA=acc(a['z'], 'VEC3', 5126))
        if 'h' in a: at['_HEBRA'] = acc(a['h'], 'VEC3', 5126)
        con = fino and m in CARA + ('cara_lig',); pr_ = {'attributes': at, 'indices': acc(i.reshape(-1), 'SCALAR', 5123 if len(a['p']) < 65536 else 5125, 34963), 'material': idm[m]}
        if con: pr_['targets'] = [{'POSITION': gesto(a[f'G{k}'])} for k in range(len(G))]
        mallas.setdefault('cara' if con else 'cuerpo', []).append(pr_)
    for n, l in mallas.items(): g['meshes'].append({'name': n, 'primitives': l, **({'extras': {'targetNames': G}} if n == 'cara' else {})})      # aparte: así sólo la cara carga con los gestos
    NJ = len(TODOS) if fino else 22; inv = np.zeros((NJ, 16), np.float32); mundo_ = {}
    for i in range(NJ):
        if i < 22: Rg, pg, k = Rr[i], PM[i], padre[i]
        else: b = MAS[i - 22]; an = aquien[b]; Rg = RM[an]; pg = PM[an] + RM[an] @ (q0[b] - Q[an]); k = suelto[pa[b]] if hu[pa[b]] != 'root' else 0
        mundo_[i] = Rg, pg, k; M4 = np.eye(4); M4[:3, :3] = Rg.T; M4[:3, 3] = -Rg.T @ pg; inv[i] = M4.T.ravel()
    for i in range(NJ):
        Rg, pg, k = mundo_[i]; Rl, tl = (Rg, pg) if k < 0 else (mundo_[k][0].T @ Rg, mundo_[k][0].T @ (pg - mundo_[k][1])); hijos = [h for h in range(NJ) if mundo_[h][2] == i]
        g['nodes'].append({'name': TODOS[i], 'translation': tl.tolist(), 'rotation': jr['nodes'][ju[i]].get('rotation', [0, 0, 0, 1]) if i < 22 else cuat(Rl), **({'children': hijos} if hijos else {})})
    g['nodes'] += [{'name': n, 'mesh': k, 'skin': 0} for k, n in enumerate(mallas)]; g['scenes'][0]['nodes'] = [0, *range(NJ, NJ + len(mallas))]; g['skins'] = [{'joints': list(range(NJ)), 'inverseBindMatrices': acc(inv, 'MAT4', 5126, None), 'skeleton': 0}]
    for a in [] if fino else jr['animations']:
        A_ = {'name': a['name'], 'channels': [], 'samplers': []}
        for c in a['channels']:
            n = jr['nodes'][c['target']['node']]['name']; s = a['samplers'][c['sampler']]
            if n not in nom or c['target']['path'] == 'scale': continue
            t, v = glb.lee(jr, Br, s['input']).ravel(), glb.lee(jr, Br, s['output'])
            if c['target']['path'] == 'translation':
                if n != 'pelvis': continue
                v = loc[pi] + (v - pr[pi]) * raz
            A_['samplers'].append({'input': acc(t[:, None], 'SCALAR', 5126, None), 'output': acc(v, 'VEC4' if v.shape[1] == 4 else 'VEC3', 5126, None), 'interpolation': 'LINEAR'}); A_['channels'].append({'sampler': len(A_['samplers']) - 1, 'target': {'node': nom.index(n), 'path': c['target']['path']}})
        g['animations'].append(A_)
    B.extend(b'\0' * (-len(B) % 4)); g['buffers'][0]['byteLength'] = len(B); js = json.dumps(g, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); f.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(js) + len(B), len(js), 0x4E4F534A) + js + struct.pack('<II', len(B), 0x004E4942) + B); antes = f.stat().st_size; glb.comprime(f); return antes


def franja_aparte(piezas):
    """De lejos no hay sombreador que pinte la franja: sus triángulos se separan."""
    for m, a, i in piezas:
        k = a['z'][i, 0].mean(1) > .42 if m == 'camisa' else np.zeros(len(i), bool)
        if k.any(): yield 'vivo', {**a, 'z': a['z'] * [0, 0, 1]}, i[k]; i = i[~k]
        yield m, a, i


def guarda(n, piezas, ligera=False):
    f = SAL / f'{n}.glb'; escribe(f, True, piezas, ligera); print(f.name, f.stat().st_size // 1024, 'KB ·', sum(len(i) for *_, i in piezas), 'triángulos'); return sum(len(i) for *_, i in piezas)


f22 = SAL / (ID + '.22.glb')
if not COMUN: tri = guarda(ID, hace('plena', True, None)), guarda(ID + '.ligera', hace('ligera', True, None), True)
else: tri = {n: [guarda(n + _H, hace('plena', False, n)), guarda(n + _H + '.ligera', hace('ligera', False, n), True)] for n in ('cuerpo', 'uniforme')}; [guarda(f'cuerpo{_H}_{q}' + s_, hace(g_, False, 'cuerpo', q), bool(s_)) for q in 'bcd' for g_, s_ in (('plena', ''), ('ligera', '.ligera'))]
escribe(f22, False, list(franja_aparte(TODA)))
ip, ik = nom.index('muslo_i'), nom.index('pierna_i'); pan = next(a for m, a, _ in TODA if m == 'pantalon'); me = PM[ip] * .42 + PM[ik] * .58; s_ = np.abs(pan['p'] - baja - me) < [.05, .03, .3]; apoyo = float((pan['p'] - baja - me)[s_.all(1), 2].max()) + .028; alto_ = float(max(a['p'][:, 1].max() for m, a, _ in TODA) - piso)

if COMUN:                                                                                # lo de todas: huesos, clips, a qué paso caminan y cuánto sube el muslo (para apoyar las manos al sentarse)
    j2, B2, _, datos, huesos, padres = mul.cuerpo(f22); f22.unlink(); assert huesos == nom
    (SAL / f'comun{_H}.json').write_text(json.dumps(dict(autor='RLR · Ricardo López Reyero', huesos=huesos, padres=padres, cuerpo=datos, clips=mul.clips(j2, B2), velocidad=round(fr['velocidad'] * raz, 3), zancada=round(fr['zancada'] * raz, 3), apoyo=round(apoyo, 3), triangulos=tri), ensure_ascii=False, separators=(',', ':'))); print(f'comun{_H}.json', (SAL / f'comun{_H}.json').stat().st_size // 1024, 'KB'); sys.exit()

# ── De lejos: la misma receta de la isla (multitud.py), con su propio esqueleto y sus clips ──
def melena(j, B):
    """De lejos los mechones sueltos se pierden al reducir: se cambian por un solo volumen con la misma silueta."""
    from scipy import ndimage as nd
    from skimage import measure
    P_ = .008; o = todo.min(0) - .05; g3 = np.zeros(np.ceil((todo.max(0) + .05 - o) / P_).astype(int), np.float32); np.add.at(g3, tuple(((todo - o) / P_).astype(int).T), 1)
    lleno = nd.gaussian_filter(np.minimum(g3, 2), 1.0); solido = nd.binary_fill_holes(lleno > .30); et, n = nd.label(solido); solido = et == np.bincount(et.ravel())[1:].argmax() + 1
    v, t, nn, _ = measure.marching_cubes(nd.gaussian_filter(solido.astype(np.float32), .8), .5); v = v * P_ + o; t = t[:, ::-1] if np.einsum('ij,ij->i', np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), -nn[t[:, 0]]).mean() > 0 else t
    fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); vol = (v[t[:, 0]] * fn).sum() / 6; t, fn = (t, fn) if vol > 0 else (t[:, ::-1], -fn)
    nn = np.zeros_like(v); [np.add.at(nn, t[:, k], fn) for k in range(3)]; nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9; t = adelgaza(v, t.astype(np.int64), 1700, nn, None, False); u_, r = np.unique(t, return_inverse=True); v, nn, t = v[u_], nn[u_], r.reshape(-1, 3)
    A = cuelga(v); jj, w = cuatro(A); B = bytearray(B); im = io.BytesIO(); a = np.clip(((1.60 if HOMBRE else 1.72) - np.linspace(1.75, 1.2, 64)) / .3, 0, 1); col = srgb(np.clip(raiz + (punta - raiz) * (.62 + .3 * a[:, None]), 0, 1)); Image.fromarray((np.repeat(col[:, None], 8, 1) * 255).astype(np.uint8)).save(im, 'PNG')

    def pon(x, t, comp):
        B.extend(b'\0' * (-len(B) % 4)); x = np.ascontiguousarray(x, {5126: '<f4', 5121: 'u1', 5125: '<u4'}[comp]); j['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=x.nbytes)); B.extend(x.tobytes()); j['accessors'].append(dict(bufferView=len(j['bufferViews']) - 1, componentType=comp, count=len(x), type=t)); return len(j['accessors']) - 1
    j['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(im.getvalue()))); B.extend(im.getvalue()); j['images'].append(dict(mimeType='image/png', bufferView=len(j['bufferViews']) - 1)); j['textures'].append(dict(source=len(j['images']) - 1)); j['materials'].append(dict(name='pelo', pbrMetallicRoughness=dict(baseColorTexture=dict(index=len(j['textures']) - 1))))
    y = de_ella(v[:, 1]); hz = np.stack([0 * y, 0 * y, .62 + .38 * np.clip(nn[:, 1] * .6 + .7, 0, 1)], 1); uv = np.stack([0 * y + .5, np.clip((1.75 - y) / .55, .01, .99)], 1)
    p = next(p for p in j['meshes'][0]['primitives'] if '_HEBRA' in p['attributes']); p['attributes'] = dict(POSITION=pon(posa(v, A) - baja, 'VEC3', 5126), NORMAL=pon(posa(nn, A, True), 'VEC3', 5126), TEXCOORD_0=pon(uv, 'VEC2', 5126), JOINTS_0=pon(jj, 'VEC4', 5121), WEIGHTS_0=pon(w, 'VEC4', 5126), _ZONA=pon(hz, 'VEC3', 5126)); p['indices'] = pon(t.reshape(-1, 1), 'SCALAR', 5125); p['material'] = len(j['materials']) - 1; p.pop('targets', None)
    print('melena de lejos', len(t), 'triángulos'); return j, bytes(B)


mul.TRIS = (2600, 1000); mul.abre = lambda ruta: melena(*glb.abre(ruta))
j2, B2, niv, datos, huesos, padres = mul.cuerpo(f22); f22.unlink(); assert huesos == nom
np.savez_compressed(SAL / (ID + '.npz'), **{f'{q}{k}': v for k, (Q_, i) in enumerate(niv) for q, v in dict(p=Q_['p'].astype('f4'), n=Q_['n'].astype('f4'), c=Q_['c'].astype('f4'), z=Q_['z'].astype('u1'), b=Q_['b'].astype('u1'), w=Q_['w'].astype('f4'), i=i).items()}); print('lejos', [len(i) // 3 for _, i in niv])
ficha = dict(id=ID, archivo=ID + '.glb', sexo='m' if HOMBRE else 'f', rol='staff' if EQUIPO else 'huesped', altura=round(alto_, 3), piel=[round(float(v), 3) for v in gan], tintables=dict(camisa=CAMISA, pantalon=PANT), uniforme=EQUIPO, ropa=('uniforme' if EQUIPO else 'cuerpo') + _H + ('_' + FIG if FIG else ''), **ella.get('senas', {}), **(dict(version=7) if SIETE else {}), triangulos=tri[0], triangulos_ligera=tri[1])
(SAL / (ID + '.json')).write_text(json.dumps(ficha, ensure_ascii=False, separators=(',', ':')))
