# RLR · Arma la V5: 83 huesos, músculos que se corrigen, 52 gestos, ropa que dobla y pelo que se mueve — Ricardo López Reyero
"""python3 cinco.py PIEZAS GESTOS POSTURAS PEINADO.npz SALIDA/
Con CLON=1 no corta la ropa: una persona nueva sobre el mismo molde usa la que ya hay. Con HOMBRE=1 arma el molde de hombre (sus alturas, su ropa y pelo corto de pelo_corto.py).
Todos los huesos descansan sin giro (ejes del cuerpo). Las amarras quedan en 4 huesos por punto; lo que Unreal corrige con otros 262 huesos se guarda como 'formas' que entran según el ángulo."""
import sys, os, json, glob, struct, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/../movimientos']
from comun import *
from ropero import *
from scipy.spatial.transform import Rotation as Ro
import pasa as mv
_RLR = "Ricardo López Reyero"; CLON = bool(os.environ.get('CLON'))
D, GES, POS, PEI, SAL = sys.argv[1:6]; os.makedirs(SAL, exist_ok=True); H, PA = mv.HUESOS, mv.PADRE; IH = mv.I; R0 = mv.desde_glb(D + '/cuerpo.glb', D + '/cara.glb').astype(float); NOM = ['piel_cara', 'dientes', 'saliva', 'ojo_i', 'ojo_d', 'sombra_ojo', 'pestanas', 'lagrimal', 'cartilago']
jc, C, ac = lee(D + '/cara.glb'); jb, B, ab = lee(D + '/cuerpo.glb'); crudo = [c['POSITION'].astype(float).copy() for c in C]; crudo_b = B[0]['POSITION'].astype(float).copy()
if not HOMBRE: retoca([C[i] for i in (0, 5, 6, 7, 8)], [dict(espejo=True, centro=[.032, 1.643, .089], radio=[.026, .0085, .03], mueve=[0, -.0013, 0]), dict(espejo=True, centro=[.032, 1.627, .088], radio=[.024, .008, .03], mueve=[0, .0007, 0])])
if not HOMBRE: retoca(B, json.load(open(AQ + '/retoques.json'))['cuerpo'] + [dict(espejo=True, centro=[.178, 1.365, -.03], radio=[.075, .11, .10], mueve=[-.013, -.004, 0])])


# ---------- amarras: 342 huesos → 83 ----------
def mapa(j):
    s = j['skins'][0]['joints']; N = j['nodes']; pa = {h: i for i, n in enumerate(N) for h in n.get('children', [])}; o = []
    for q in s:
        while q is not None and (N[q].get('name') not in IH or N[q].get('name') in ('jaw', 'eye_l', 'eye_r')): q = pa.get(q)
        o.append(IH[N[q]['name']] if q is not None else 0)
    return np.array(o)


def pesos(p, m):
    J = np.hstack([p[f'JOINTS_{i}'] for i in range(3) if f'JOINTS_{i}' in p]).astype(int); W = np.hstack([p[f'WEIGHTS_{i}'] for i in range(3) if f'WEIGHTS_{i}' in p]).astype(float); o = np.zeros((len(J), 83)); np.add.at(o, (np.arange(len(J))[:, None], m[J]), W); return o / o.sum(1, keepdims=True)


def cuatro(W):
    k = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, k, 1); w /= w.sum(1, keepdims=True); q = np.round(w * 255).astype(int); q[:, 0] += 255 - q.sum(1); o = np.zeros_like(W); np.put_along_axis(o, k, q / 255., 1); return o, k.astype('u1'), q.astype('u1')


mb, mc = mapa(jb), mapa(jc); WB = pesos(B[0], mb); WC = [pesos(c, mc) for c in C]; WC[3] = np.eye(83)[np.full(len(C[3]['POSITION']), IH['eye_l' if C[3]['POSITION'][:, 0].mean() > 0 else 'eye_r'])]; WC[4] = np.eye(83)[np.full(len(C[4]['POSITION']), IH['eye_l' if C[4]['POSITION'][:, 0].mean() > 0 else 'eye_r'])]
for i in (1, 2, 5, 6, 7, 8): WC[i] = np.eye(83)[np.full(len(WC[i]), IH['head'])] if i != 8 else WC[i]
d, q = cKDTree(crudo_b).query(crudo[0]); s = np.where(d < 3e-4)[0]; print('costura cuello', len(s)); m = (WC[0][s] + WB[q[s]]) / 2; WC[0][s] = m; WB[q[s]] = m; C[0]['POSITION'] = C[0]['POSITION'].astype(float); C[0]['POSITION'][s] = B[0]['POSITION'][q[s]]
costura = (s, q[s])


def torso_de_hombre(V, W):
    """Costillas y cintura anchas, abdomen plano y pecho ancho y bajo de volumen: la orilla del pecho no cuelga sobre las costillas."""
    t = 1 - np.clip(W[:, [any(q in h for q in ('upperarm', 'lowerarm', 'hand')) for h in H]].sum(1) * 2.5, 0, 1); x, y, z = V.T.copy(); a = abs(x); g = lambda q, c, r: np.exp(-((q - c) / r) ** 2); al_frente = suave(.0, .07, z)
    V[:, 0] = x * (1 + t * (.13 * np.where(y > 1.205, g(y, 1.205, .10), g(y, 1.205, .075)) - .045 * g(y, 1.00, .07) - .07 * g(y, 1.325, .045)))
    barriga = np.where(y > 1.26, g(y, 1.26, .062), np.where(y < 1.10, g(y, 1.10, .055), 1)) * suave(.155, .06, a); pecho = g(y, 1.425, .058) * np.where(a > .085, g(a, .085, .055), 1)
    V[:, 2] = z + t * al_frente * (.003 * pecho - .008 * g(y, 1.375, .045) * suave(.17, .12, a) - .026 * barriga - .010 * g(y, 1.115, .045) * suave(.12, .04, a) + .012 * g(a, .135, .035) * g(y, 1.29, .06)) + t * suave(.0, -.05, z) * -.008 * g(y, 1.20, .08)
    _, k = np.unique(crudo_b.round(5), axis=0, return_inverse=True); k = k.ravel(); A = vecinos(k[B[0]['I'].reshape(-1, 3)], k.max() + 1); Q = np.zeros((k.max() + 1, 3)); Q[k] = V; K = np.zeros((len(Q), 1)); K[k, 0] = suave(1.26, 1.31, y) * suave(1.43, 1.38, y) * suave(.19, .15, a) * suave(.02, .05, z)
    for _ in range(45): Q += K * .5 * (A @ Q - Q)      # sin pliegue abajo del pecho
    V[:] = Q[k]


def forma_nueva(f):
    """La forma del cuerpo y la cara que se cuida de cerca (/hombre/), pasada a este molde por amolda.py: mismos puntos, mismas amarras; sólo cambia de lugar la piel."""
    z = np.load(f); B[0]['POSITION'] = z['cuerpo'].astype(float); s, q = costura
    for i in range(len(C)): C[i]['POSITION'] = z[f'c{i}'].astype(float)
    C[0]['POSITION'][s] = B[0]['POSITION'][q]
    for i in (3, 4): v = C[i]['POSITION']; R0[IH['eye_l' if v[:, 0].mean() > 0 else 'eye_r']] += (v - crudo[i]).mean(0)
    for p, c in ((B[0], crudo_b), (C[0], crudo[0])):      # las normales giran lo mismo que giró la superficie (y se conserva el alisado de las costuras)
        _, g = np.unique(c.round(6), axis=0, return_inverse=True); g = g.ravel(); F = g[p['I'].reshape(-1, 3)]; a, b = np.zeros((g.max() + 1, 3)), np.zeros((g.max() + 1, 3)); a[g], b[g] = c, p['POSITION']; n = p['NORMAL'][:, :3].astype(float) + normales(b, F)[g] - normales(a, F)[g]; p['NORMAL'] = (n / np.linalg.norm(n, axis=1, keepdims=True)).astype('f4')
    n = B[0]['NORMAL'][q] + C[0]['NORMAL'][s]; n /= np.linalg.norm(n, axis=1, keepdims=True); B[0]['NORMAL'][q] = n; C[0]['NORMAL'][s] = n


if HOMBRE and os.path.exists(D + '/forma.npz'): forma_nueva(D + '/forma.npz')
elif HOMBRE: B[0]['POSITION'] = B[0]['POSITION'].astype(float); torso_de_hombre(B[0]['POSITION'], WB); C[0]['POSITION'][costura[0]] = B[0]['POSITION'][costura[1]]

# ---------- la piel como una sola superficie, para cortar la ropa ----------
class Entera(Piel):
    def __init__(s):
        V = np.vstack([B[0]['POSITION'], C[0]['POSITION']]).astype(float); W = np.vstack([WB, WC[0]]); F = np.vstack([B[0]['I'].reshape(-1, 3), C[0]['I'].reshape(-1, 3) + len(B[0]['POSITION'])]).astype(int); par = cKDTree(V).query_pairs(3e-4, output_type='ndarray')
        _, g = connected_components(csr_matrix((np.ones(len(par)), (par[:, 0], par[:, 1])), (len(V), len(V))), directed=False); u, i = np.unique(g, return_index=True); F = g[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; s.g, s.i = g, i
        s.V, s.W, s.F, s.nombres, s.hueso = V[i], W[i], F, H, {h: R0[k] for h, k in IH.items()}; s.N = normales(s.V, F); s.kd = cKDTree(s.V); br = np.array([any(w in n for w in ('upperarm', 'lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky')) for n in H]); s.br = br; s.brazo = s.W[:, br].sum(1); s.S, s.E = s.hueso['upperarm_l'], s.hueso['lowerarm_l']; s.pelvis = IH['pelvis']


P = Entera(); cad = Cadera(P); V = P.V; X, Y, Z = V.T; Y = de_ella(Y); x = abs(X); mg = P.manga(V); frente = suave(-.055, .03, Z)
def escote(a, df, db, y0=1.432, potencia=2., tope=1.47):
    h = db + (df - db) * frente; q = np.maximum(y0 - Y, 0) / h; d = ((x / a) ** potencia + q ** potencia) ** (1 / potencia); return np.where(Y > tope, -.05, (d - 1) * a)      # tope: de ahí para arriba ya es cuello
manga = lambda largo: np.where((x > .10) & (P.brazo > .03), largo - mg, .1)
def sisa(xa=.128, yb=1.315): return np.minimum(np.where(Y > yb, xa + .03 * suave(1.40, 1.32, Y) - x, .1), np.where(P.brazo > .45, -.02, .1))
talle = lambda q: (lambda W: .0015 + (q - .0015) * suave(1.135, 1.17, W[:, 1])); entra = lambda q: (lambda t: .0036 + (q - .0036) * suave(0, .12, t)); todo = lambda *f: np.minimum.reduce(f); R = {}
sin_brazo = np.where(P.brazo > .03, -.02, .1)
if HOMBRE and not CLON:
    tam = lambda W: de_ella(W[:, 1]); cuello = lambda a, df, db, y0=1.468: np.minimum((np.hypot(x / a, np.maximum(y0 - Y, 0) / (db + (df - db) * frente)) - 1) * a, 1.505 - Y); axila = lambda W: .35 + .65 * suave(.03, .09, np.linalg.norm(np.c_[abs(W[:, 0]) - .168, tam(W) - 1.315, W[:, 2] + .02], axis=1))
    R['playera'] = tela(P, todo(cuello(.082, .048, .020), np.where((x > .13) & (P.brazo > .03), .185 - mg, .1), Y - .955), lambda W: (.0055 + .0095 * suave(1.12, 1.03, tam(W))) * axila(W), 40, 0, .0026, puente=8)
    R['pantalon'] = tela(P, todo(1.030 - Y, Y - .062, sin_brazo), lambda W: .0035 + .0190 * suave(.66, .26, tam(W)) + .0085 * suave(.95, .84, tam(W)), 60, 0, .0026, puente=10)
    R['gym_camiseta'] = tela(P, todo(cuello(.092, .085, .050), sisa(.150, 1.300), Y - .965), lambda W: (.0045 + .0105 * suave(1.12, 1.03, tam(W))) * axila(W), 36, 0, .0026, puente=8)
    R['gym_short'] = tela(P, todo(1.030 - Y, Y - .585, sin_brazo), lambda W: .0035 + .0130 * suave(.95, .66, tam(W)), 26, 0, .0026, puente=9)
    ten = lambda u: np.interp(u, [0, .1, .25, .42, .55, 1], [.088, .084, .080, .094, .108, .108]); L = [zapato(P, l, .006, .020, ten, .010) for l in (1, -1)]; R['tenis'] = pega(L[0][0], L[1][0]); R['tenis_suela'] = pega(L[0][1], L[1][1])
elif not CLON:
    # playera suelta y pantalón: lo de todos los días, hecho para moverse
    R['playera'] = tela(P, todo(escote(.083, .072, .028, tope=1.53), manga(.165), Y - .988), lambda W: .0042 + .0085 * suave(1.20, 1.02, W[:, 1]), 34, 0, .0026, puente=7)
    R['pantalon'] = tela(P, todo(1.045 - Y, Y - .075, sin_brazo), lambda W: .0032 + .0045 * suave(.62, .30, W[:, 1]), 16, 0, .0026, puente=2)
    R['gym_top'] = tela(P, todo(escote(.068, .105, .10), sisa(.112), Y - 1.205), .0028, 10, 0, puente=2); R['gym_malla'] = tela(P, todo(1.085 - Y, Y - .115, sin_brazo), .0024, 6, 0, puente=1)
    R['azul_top'] = tela(P, todo(escote(.083, .075, .03), manga(.155), Y - 1.10), talle(.0032), 26, 0, puente=6); R['azul_falda'] = falda(P, cad, 1.150, .56, lambda t: -.004 * suave(.45, 1, t), entra(.0075), filas=70)
    R['noche_top'] = tela(P, todo(escote(.105, .135, .20, potencia=1.35), sisa(.125), Y - 1.10), talle(.0036), 22, 0, puente=5); R['noche_falda'] = falda(P, cad, 1.150, .030, lambda t: .15 * t ** 1.7, entra(.0075), lambda a, t: .020 * t ** 1.4 * np.cos(a * 11 + 1.1 * np.sin(a * 2)), 110)
    pierna = Y - (.905 + .105 * np.clip((x - .045) / .12, 0, 1.2) ** 1.15); R['alberca_traje'] = tela(P, todo(escote(.088, .125, .20), sisa(.115), pierna, np.where(P.brazo > .45, -.02, .1)), .0024, 8, 0, puente=2)
    bal = lambda u: np.interp(u, [0, .12, .3, .62, .74, .85, 1], [.060, .056, .036, .027, .034, .06, .08]); ten = lambda u: np.interp(u, [0, .1, .25, .42, .55, 1], [.082, .078, .074, .088, .10, .10])
    for n, f, a, su in (('balerina', bal, .003, .006), ('tenis', ten, .006, .020)):
        L = [zapato(P, l, a, su, f, .010) for l in (1, -1)]; R[n] = pega(L[0][0], L[1][0]); R[n + '_suela'] = pega(L[0][1], L[1][1])


def cuelga(p, aire=.006, caida=.10, desde=1.375):
    """La tela cuelga del pecho y de los omóplatos: cae casi derecha hasta la orilla en vez de pegarse abajo del pecho y en la cintura. Sólo empuja hacia afuera."""
    v = p['POSITION'].astype(float); W = p['W']; b = W[:, P.br].sum(1); y = de_ella(v[:, 1]); yy = np.arange(0, 1.46, .005); Q = np.zeros((len(yy), cad.n)); T = cad.t; pecho = suave(.185, .165, abs(v[:, 0])); q = (b < .06) | (pecho > .5); an = np.arctan2(v[:, 0], v[:, 2] - cad.zc) % (2 * np.pi); r0 = np.hypot(v[:, 0], v[:, 2] - cad.zc)
    for i, h in enumerate(yy):      # el contorno de la misma prenda a cada altura, sin mangas
        m = q & (abs(v[:, 1] - h) < .008)
        if m.sum() < 40: continue
        o = np.argsort(an[m]); a = an[m][o]; Q[i] = np.hypot(*[np.interp(T, a, w[m][o], period=2 * np.pi) for w in (v[:, 0], v[:, 2] - cad.zc)])
    k = np.where((yy <= a_el(desde)) & (yy > .8))[0]; Q += aire * suave(a_el(desde), a_el(desde - .12), yy)[:, None]
    lado = np.sin(cad.t) ** 2
    for i in k[::-1]: Q[i] = np.maximum(Q[i], Q[i + 1] - (caida + (.34 - caida) * lado) * .005)      # de los lados entra más: el pecho ancho y la cintura menos
    Q = gaussian_filter1d(gaussian_filter1d(Q, 4, axis=0), 6, axis=1, mode='wrap'); x, z = v[:, 0], v[:, 2] - cad.zc; an = np.arctan2(x, z) % (2 * np.pi); r0 = np.hypot(x, z); j = np.clip(v[:, 1] / .005, 0, len(yy) - 1.001); i = j.astype(int); f = j - i; q = an / (2 * np.pi) * cad.n; m = q.astype(int) % cad.n; n = (m + 1) % cad.n; h = q - q.astype(int)
    R1 = (Q[i, m] * (1 - h) + Q[i, n] * h) * (1 - f) + (Q[i + 1, m] * (1 - h) + Q[i + 1, n] * h) * f; t = suave(a_el(desde), a_el(1.02), v[:, 1]); R1 = R1 + .0035 * t * (np.cos(an * 7 + 9 * v[:, 1] + 1.3 * np.sin(an * 2)) + .6 * np.cos(an * 12 - 6 * v[:, 1]))      # pliegues suaves que crecen hacia la orilla
    c = suave(a_el(desde + .02), a_el(desde - .03), v[:, 1]) * np.maximum(pecho, suave(.35, .05, b)); d = np.maximum(R1 - r0, 0) * c; v[:, 0] += np.sin(an) * d; v[:, 2] += np.cos(an) * d
    _, g = np.unique(p['POSITION'].round(4), axis=0, return_inverse=True); g = g.ravel(); F = g[np.asarray(p['I']).reshape(-1, 3)]; A = vecinos(F, g.max() + 1); Z = np.zeros((g.max() + 1, 3)); Z[g] = v; K = np.zeros(len(Z)); K[g] = suave(.125, .05, np.linalg.norm(np.c_[abs(v[:, 0]) - .185, y - 1.31, v[:, 2] + .01], axis=1)) * suave(.085, .03, P.manga(v)); K[g] = np.maximum(K[g], pecho * suave(-.02, .03, v[:, 2]) * suave(1.44, 1.38, y) * suave(1.20, 1.26, y)); K[np.unique(orillas(F))] = 0
    piel = K * (abs(Z[:, 0]) < .165) * (Z[:, 2] > 0) > .02
    for n in range(60):
        Z += K[:, None] * .5 * (A @ Z - Z)
        if n % 6 == 5: d, i = P.kd.query(Z[piel]); N = P.N[i]; Z[piel] += N * np.maximum(aire - ((Z[piel] - P.V[i]) * N).sum(1), 0)[:, None] * np.minimum(K[piel] * 3, 1)[:, None]      # la axila y el pecho, lisos: sin tela arrugada adentro ni rayas
    v = Z[g]; N = normales(Z, F)[g]; s_ = np.where(np.linalg.norm(p['NORMAL'], axis=1, keepdims=True) > .5, 1, np.sign((N * p['NORMAL']).sum(1, keepdims=True) + 1e-9)); m = np.linalg.norm(v - p['POSITION'], axis=1) > 1e-4; p['NORMAL'][m] = (N * s_)[m]; p['POSITION'] = v


def recta(p, caida=.075, adentro=.17, desde=.80, orla=.004):
    """El pantalón cae: sigue el muslo y de ahí baja casi derecho, sin pegarse a la rodilla ni a la pantorrilla. Sólo empuja hacia afuera."""
    v = p['POSITION'].astype(float); n = 72; T = np.arange(n) / n * 2 * np.pi; yy = np.arange(0, 1.0, .005); y0, y1 = a_el(desde), a_el(desde - .14)
    for l, sg in (('l', 1), ('r', -1)):
        k = (v[:, 0] * sg > 0) & (v[:, 1] < y0 + .06); hs = np.array([R0[IH[h + '_' + l]] for h in ('foot', 'calf', 'thigh')]); c = np.c_[np.interp(v[:, 1], hs[:, 1], hs[:, 0]), np.interp(v[:, 1], hs[:, 1], hs[:, 2] + [.012, .0, .0])]; d = v[:, [0, 2]] - c; an = np.arctan2(d[:, 0], d[:, 1]) % (2 * np.pi); r0 = np.hypot(*d.T); Q = np.zeros((len(yy), n))
        for i, h in enumerate(yy):
            m = k & (abs(v[:, 1] - h) < .008)
            if m.sum() < 24: continue
            o = np.argsort(an[m]); Q[i] = np.interp(T, an[m][o], r0[m][o], period=2 * np.pi)
        hay = np.where(Q.max(1) > 0)[0]; cae = adentro + (caida - adentro) * suave(-.55, .15, np.sin(T) * sg)      # por dentro entra más: las dos piernas no se estorban
        for i in range(hay.max() - 1, hay.min() - 1, -1): Q[i] = np.maximum(Q[i], Q[i + 1] - cae * .005)
        Q[:hay.min()] = Q[hay.min()]; Q[hay.max() + 1:] = Q[hay.max()]; Q = gaussian_filter1d(gaussian_filter1d(Q, 5, axis=0, mode='nearest'), 3, axis=1, mode='wrap'); j = np.clip(v[:, 1] / .005, 0, len(yy) - 1.001); i = j.astype(int); f = j - i; q = an / (2 * np.pi) * n; a = q.astype(int) % n; b = (a + 1) % n; h = q - q.astype(int); R1 = (Q[i, a] * (1 - h) + Q[i, b] * h) * (1 - f) + (Q[i + 1, a] * (1 - h) + Q[i + 1, b] * h) * f
        rod = np.exp(-((v[:, 1] - hs[1, 1] + .03) / .10) ** 2) * suave(.2, -.6, np.cos(an)); baja_ = suave(a_el(.26), a_el(.10), v[:, 1]); R1 += .0030 * rod * np.sin(v[:, 1] * 105 + 1.4 * np.sin(an * 2)) + .0036 * baja_ * np.sin(v[:, 1] * 88 + 2.2 * np.cos(an + .6)) * (.6 + .4 * np.cos(an * 2 + 1)) + .0022 * suave(.80, .55, v[:, 1]) * np.cos(an * 5 + 5 * v[:, 1])      # arrugas atrás de la rodilla y donde la tela descansa en el zapato
        w = k * suave(y0, y1, v[:, 1]); q = np.maximum(R1 - r0, 0) * w; v[:, 0] += np.sin(an) * q; v[:, 2] += np.cos(an) * q
    _, g = np.unique(p['POSITION'].round(4), axis=0, return_inverse=True); g = g.ravel(); F = g[np.asarray(p['I']).reshape(-1, 3)]; Z = np.zeros((g.max() + 1, 3)); Z[g] = v; A = vecinos(F, len(Z))
    for _ in range(3): Z += .4 * suave(y0, y1, Z[:, 1])[:, None] * (A @ Z - Z)
    v = Z[g]; N = normales(Z, F)[g]; m = np.linalg.norm(v - p['POSITION'], axis=1) > 1e-4; s_ = np.sign((N * p['NORMAL']).sum(1, keepdims=True) + 1e-9); p['NORMAL'][m] = (N * s_)[m]; p['POSITION'] = v


def lejos_de_orilla(P, QV, QF, cerca=.045, margen=.05):
    """¿Este punto de piel está bajo una prenda y lejos de sus orillas? (las axilas y la entrepierna, donde la tela hace pliegues y desde afuera no se ve si está tapado). La de tirantes no entra: su axila va abierta."""
    r = np.zeros(len(P), bool)
    for V, F in zip(QV, QF):
        F = np.asarray(F).reshape(-1, 3).astype(int); _, g = np.unique(np.round(V, 5), axis=0, return_inverse=True); g = g.ravel(); e, k = np.unique(np.sort(np.vstack([g[F][:, [0, 1]], g[F][:, [1, 2]], g[F][:, [2, 0]]]), 1), axis=0, return_counts=True)
        o = np.isin(g, e[k == 1].ravel())
        if o.any(): r |= (cKDTree(V).query(P)[0] < cerca) & (cKDTree(V[o]).query(P)[0] > margen)
    return r


def suelta(p, veces=14):
    """La tela no jala punto por punto con la piel: sus amarras se reparten parejo (así no se arruga en la axila)."""
    _, g = np.unique(p['POSITION'].round(4), axis=0, return_inverse=True); g = g.ravel(); n = g.max() + 1; Y = np.zeros((n, 83)); Y[g] = p['W']; A = vecinos(g[np.asarray(p['I']).reshape(-1, 3)], n)
    for _ in range(veces): Y = .5 * Y + .5 * (A @ Y)
    Y = np.maximum(Y - np.sort(Y, 1)[:, -5:-4], 0); p['W'] = Y[g] / Y[g].sum(1, keepdims=True)   # se queda con cuatro huesos sin brincos entre un punto y el de junto
    # y al frente de la cadera la tela pasa derecha, sin marcar el cuerpo
    v = p['POSITION']; y = de_ella(v[:, 1]); k = suave(.10, .055, abs(v[:, 0])) * suave(.80, .86, y) * suave(1.10, 1.02, y) * suave(.0, .04, v[:, 2]); Z = np.zeros((n, 3)); Z[g] = v; K = np.zeros(n); K[g] = k; Q = Z.copy()
    for _ in range(140): L = A @ Q - Q; M = normales(Q, g[np.asarray(p['I']).reshape(-1, 3)]); Q += K[:, None] * .8 * M * np.maximum((L * M).sum(1, keepdims=True), 0)   # sólo se tensa hacia afuera
    p['POSITION'] = v + (Q - Z)[g]; F = g[np.asarray(p['I']).reshape(-1, 3)]; N = normales(Q, F); m = k > .01; p['NORMAL'][m] = N[g][m] * np.sign((N[g][m] * p['NORMAL'][m]).sum(1, keepdims=True) + 1e-9)


def pie(p):
    """El zapato dobla donde doblan los dedos."""
    v = p['POSITION']; W = np.zeros((len(v), 83))
    for l, sg in (('l', 1), ('r', -1)): k = v[:, 0] * sg > 0; b = R0[IH['ball_' + l]]; f = R0[IH['foot_' + l]]; e = (b - f) * [1, 0, 1]; e /= np.linalg.norm(e); t = suave(-.022, .022, (v - b) @ e); W[k, IH['ball_' + l]] = t[k]; W[k, IH['foot_' + l]] = 1 - t[k]
    p['W'] = W


def falda_piernas(p):
    """La falda sigue a la cadera arriba y a cada muslo abajo, repartida con suavidad al centro."""
    v = p['POSITION']; W = np.zeros((len(v), 83)); t = suave(1.0, .74, v[:, 1]) * .92; i = suave(-.085, .085, v[:, 0]); k = suave(.62, .36, v[:, 1]) * .55
    for l, s in (('l', i), ('r', 1 - i)): W[:, IH['thigh_' + l]] = t * s * (1 - k); W[:, IH['calf_' + l]] = t * s * k
    W[:, IH['pelvis']] = 1 - t; alto = suave(1.03, 1.13, v[:, 1]) * .8; W *= (1 - alto)[:, None]; W[:, IH['spine_01']] += alto; p['W'] = W


for n in R:
    if n.startswith(('balerina', 'tenis')): pie(R[n])
    elif HOMBRE:
        if n in ('playera', 'gym_camiseta'): cuelga(R[n], .005 if n == 'playera' else .0035, .15 if n == 'playera' else .20)
        if HOMBRE and n == 'pantalon': recta(R[n])
        if n == 'gym_camiseta': R[n]['W'] = R[n]['W'] * np.where(P.br, suave(1.325, 1.375, de_ella(R[n]['POSITION'][:, 1]))[:, None], 1) + 1e-6 * (np.arange(83) == IH['spine_04']); R[n]['W'] /= R[n]['W'].sum(1, keepdims=True)      # abajo de la axila, la de tirantes sigue al pecho y no al brazo: no se jala al levantarlo
        suelta(R[n], 45 if n == 'playera' else 14)
    elif n.endswith('falda'): falda_piernas(R[n])
CONJ = {'diario': ['playera', 'pantalon', 'tenis', 'tenis_suela'], 'gym': ['gym_top', 'gym_malla', 'tenis', 'tenis_suela'], 'vestido': ['azul_top', 'azul_falda', 'balerina', 'balerina_suela'], 'noche': ['noche_top', 'noche_falda', 'balerina', 'balerina_suela'], 'alberca': ['alberca_traje'], 'deportivo': []}
if HOMBRE: CONJ = {'diario': ['playera', 'pantalon', 'tenis', 'tenis_suela'], 'gym': ['gym_camiseta', 'gym_short', 'tenis', 'tenis_suela'], 'sol': ['gym_short']}

# ---------- mallas finales ----------
MA = {}
for n, c, w in list(zip(NOM, C, WC)) + [('piel_cuerpo', B[0], WB)]:
    if n != 'saliva': MA[n] = dict(p=c['POSITION'].astype(float), n=c['NORMAL'][:, :3].astype(float), t=c['TANGENT'], uv=c['TEXCOORD_0'], i=c['I'].astype('u4'), W=w)
for n, p in R.items(): MA[n] = dict(p=p['POSITION'], n=p['NORMAL'], t=None, uv=p['TEXCOORD_0'], i=np.asarray(p['I'], 'u4'), W=p['W'].astype(float))
for m in MA.values(): m['W'], m['j'], m['w'] = cuatro(m['W'])
C2 = MA['piel_cara']; C2['W'][costura[0]] = MA['piel_cuerpo']['W'][costura[1]]; C2['j'][costura[0]] = MA['piel_cuerpo']['j'][costura[1]]; C2['w'][costura[0]] = MA['piel_cuerpo']['w'][costura[1]]

# ---------- normales con la malla cosida ----------
def suelda(p, i): _, g = np.unique(p.round(6), axis=0, return_inverse=True); g = g.ravel(); return g, g[i.reshape(-1, 3)]
def norm_de(p, g, F): Q = np.zeros((g.max() + 1, 3)); Q[g] = p; return normales(Q, F)[g]


FORMAS = {}  # malla → [(clave, puntos, dp, dn)]
def guarda(malla, clave, dp, dn, umbral=1.2e-4):
    k = np.where((np.linalg.norm(dp, axis=1) > umbral) | (np.linalg.norm(dn, axis=1) > .035))[0]
    if len(k): FORMAS.setdefault(malla, []).append((clave, k.astype('u2' if len(dp) < 65536 else 'u4'), dp[k], dn[k]))


# ---------- 52 gestos ----------
GE = {os.path.basename(f)[3:-4]: np.fromfile(f, '<f4').reshape(-1, 3)[:, [0, 2, 1]] / 100. for f in sorted(glob.glob(GES + '/*.bin'))}; base = GE.pop('Default').astype(float); kd = cKDTree(base); DEL = {n: g - base for n, g in GE.items()}
# MouthClose no viene: es cerrar los labios con la quijada abierta. Se deshace la apertura sólo alrededor de la boca.
cara0 = crudo[0]; jo = DEL['JawOpen']; labio = np.abs(DEL['MouthRollLower'][:, 1]) + np.abs(DEL['MouthRollUpper'][:, 1]); lb = base[labio > .003]; c0 = lb.mean(0); rx = np.abs(lb[:, 0] - c0[0]).max(); q = np.hypot((base[:, 0] - c0[0]) / (rx * 1.35), (base[:, 1] - c0[1]) / .021); boca = suave(1.25, .45, q) * (base[:, 2] > c0[2] - .03); DEL['MouthClose'] = -jo * boca[:, None]
ORDEN = ['EyeBlinkLeft', 'EyeLookDownLeft', 'EyeLookInLeft', 'EyeLookOutLeft', 'EyeLookUpLeft', 'EyeSquintLeft', 'EyeWideLeft', 'EyeBlinkRight', 'EyeLookDownRight', 'EyeLookInRight', 'EyeLookOutRight', 'EyeLookUpRight', 'EyeSquintRight', 'EyeWideRight', 'JawForward', 'JawLeft', 'JawRight', 'JawOpen', 'MouthClose', 'MouthFunnel', 'MouthPucker', 'MouthLeft', 'MouthRight', 'MouthSmileLeft', 'MouthSmileRight', 'MouthFrownLeft', 'MouthFrownRight', 'MouthDimpleLeft', 'MouthDimpleRight', 'MouthStretchLeft', 'MouthStretchRight', 'MouthRollLower', 'MouthRollUpper', 'MouthShrugLower', 'MouthShrugUpper', 'MouthPressLeft', 'MouthPressRight', 'MouthLowerDownLeft', 'MouthLowerDownRight', 'MouthUpperUpLeft', 'MouthUpperUpRight', 'BrowDownLeft', 'BrowDownRight', 'BrowInnerUp', 'BrowOuterUpLeft', 'BrowOuterUpRight', 'CheekPuff', 'CheekSquintLeft', 'CheekSquintRight', 'NoseSneerLeft', 'NoseSneerRight', 'TongueOut']; assert sorted(ORDEN) == sorted(DEL) and len(ORDEN) == 52, set(ORDEN) ^ set(DEL)
for i, n in enumerate(NOM):
    if n in ('saliva', 'ojo_i', 'ojo_d'): continue
    m = MA[n]; dd, q = kd.query(crudo[i]); assert dd.max() < 1e-5; g, F = suelda(m['p'], m['i']); n0 = norm_de(m['p'], g, F)
    borde = np.ones(len(q)); 
    if n == 'piel_cara': borde = suave(.0, .03, cKDTree(m['p'][costura[0]]).query(m['p'])[0])  # el cuello pegado al cuerpo no se mueve con la cara
    for k, o in enumerate(ORDEN): dp = DEL[o][q] * borde[:, None]; guarda(n, k, dp, norm_de(m['p'] + dp, g, F) - n0)

# ---------- músculos: diferencia entre lo que hace Unreal y lo que hacen los 83 huesos ----------
U = lambda n: np.fromfile(f'{POS}/{n}.bin', '<f4').reshape(-1, 3)[:, [0, 2, 1]] / 100.
uni = lambda v: v / np.linalg.norm(v); p_ = lambda h: R0[IH[h]]
def giro(e, g): return Ro.from_rotvec(uni(np.asarray(e, float)) * np.radians(g))
def hacia(a, b): a, b = uni(a), uni(b); c = np.cross(a, b); return giro(c, np.degrees(np.arctan2(np.linalg.norm(c), a @ b)))
def eje(a, b, c): return uni(np.cross(p_(b) - p_(a), p_(c) - p_(b)))  # doblar alrededor de este eje dobla más
VP, CORR = {}, []
def pose(n, giros, tipo, dato):
    """giros = [(hueso sin lado, f(lado, signo) → giro)]"""
    VP[n] = {h + '_' + l: f(l, s) for h, f in giros for l, s in (('l', 1), ('r', -1))}
    for l in 'lr': CORR.append(dict(k=n + '_' + l, pose=n, lado=l, tipo=tipo, hueso=giros[0][0] + '_' + l, dato=dato))
for n, g in (('codo75', 75), ('codo140', 140)): pose(n, [('lowerarm', lambda l, s, g=g: giro(eje('upperarm_' + l, 'lowerarm_' + l, 'hand_' + l), g))], 'angulo', g)
for n, g in (('rodilla70', 70), ('rodilla135', 135)): pose(n, [('calf', lambda l, s, g=g: giro(eje('thigh_' + l, 'calf_' + l, 'foot_' + l), g))], 'angulo', g)
UE = lambda v, s: np.array([v[0] * s, v[2], v[1]], float)
for n, v in dict(brazoAbajo=(.06, 0, -1), brazoT=(1, 0, 0), brazoArriba=(.12, 0, 1), brazoFrente=(.05, 1, 0), brazoAtras=(.3, -.8, -.7), brazoCruza=(-.6, .8, -.1), brazoArribaFrente=(.3, .75, .75)).items(): pose(n, [('upperarm', lambda l, s, v=v: hacia(p_('lowerarm_' + l) - p_('upperarm_' + l), UE(v, s)))], 'rumbo', [float(q) for q in uni(UE(v, 1))])
for n, v in dict(piernaFrente60=(.1, .87, -.5), piernaFrente110=(.12, .94, .34), piernaAtras=(.1, -.45, -.9), piernaLado=(.75, 0, -.66), piernaCruza=(-.35, .25, -.9), piernaSentadoAbierta=(.6, .8, .05)).items(): pose(n, [('thigh', lambda l, s, v=v: hacia(p_('calf_' + l) - p_('thigh_' + l), UE(v, s)))], 'rumbo', [float(q) for q in uni(UE(v, 1))])
# en Unreal el giro positivo va al revés que aquí (ejes en espejo)
for n, g in (('mano_a', 65), ('mano_b', -60)): pose(n, [('hand', lambda l, s, g=g: giro(uni((p_('index_metacarpal_' + l) - p_('pinky_metacarpal_' + l))) * s, -g))], 'firma', -g)
for n, g in (('pie_a', 40), ('pie_b', -25)): pose(n, [('foot', lambda l, s, g=g: giro([1, 0, 0], -g))], 'firma', -g)
pose('punta', [('ball', lambda l, s: giro([1, 0, 0], -45))], 'firma', -45)
for n, e, g in (('espalda_a', (1, 0, 0), -15), ('espalda_b', (1, 0, 0), 10), ('espalda_lado', (0, 0, 1), -9), ('espalda_giro', (0, 1, 0), -12)):
    VP[n] = {f'spine_0{i}': giro(e, g) for i in range(1, 6)}; CORR.append(dict(k=n, pose=n, lado='', tipo='espalda', hueso='spine_03', dato=[list(map(float, e)), g]))


def mundo(gir):
    G = [None] * 83; T = np.zeros((83, 3))
    for i, h in enumerate(H):
        a = gir.get(h, Ro.identity()); q = PA[i]
        if q < 0: G[i] = a; T[i] = R0[i]
        else: G[i] = G[q] * a; T[i] = T[q] + G[q].apply(R0[i] - R0[q])
    A = np.array([g.as_matrix() for g in G]); return A, T - np.einsum('kab,kb->ka', A, R0)


mp = MA['piel_cuerpo']; kb = cKDTree(U('reposo')); dd, qb = kb.query(crudo_b); print('cuerpo igual al de Unreal, mm', dd.max() * 1000); g, F = suelda(crudo_b, mp['i']); vb0 = U('reposo')[qb]; nb0 = norm_de(vb0, g, F); HU = {json.loads(l)['n']: json.loads(l)['h'] for l in open(POS + '/huesos.jsonl')}
dcos, icos = cKDTree(mp['p'][costura[1]]).query(C2['p']); caeC = suave(.06, 0, dcos)
PV = np.vstack([mp['p'], C2['p']]); kdP = cKDTree(PV); med = {}
for n, gir in VP.items():
    A, T = mundo(gir)
    for h in ('hand_l', 'foot_r', 'spine_05', 'middle_01_l'):  # la postura reconstruida tiene que ser la misma que midió Unreal
        e = np.linalg.norm(A[IH[h]] @ R0[IH[h]] + T[IH[h]] - np.array(HU[n][h][:3])[[0, 2, 1]] / 100); assert e < 2e-3, (n, h, e)
    M = np.einsum('vk,kab->vab', mp['W'], A); t = mp['W'] @ T; pu = U(n)[qb]; lineal = np.einsum('vab,vb->va', M, vb0) + t; inv = np.linalg.inv(M); dp = np.einsum('vab,vb->va', inv, pu - t) - vb0; med[n] = (np.linalg.norm(pu - lineal, axis=1).max() * 1000, np.linalg.norm(pu - lineal, axis=1).mean() * 1000)
    largo = np.linalg.norm(dp, axis=1); dp *= np.minimum(1, .09 / np.maximum(largo, 1e-9))[:, None]; nn = np.einsum('vab,vb->va', inv, norm_de(pu, g, F)); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9; dn = nn - nb0
    for l, sg in (('l', 1), ('r', -1), ('', 0)):
        k = [c for c in CORR if c['pose'] == n and c['lado'] == l]
        if not k: continue
        w = suave(-.02, .02, crudo_b[:, 0] * sg) if sg else np.ones(len(dp)); a, b = dp * w[:, None], dn * w[:, None]; i = CORR.index(k[0]); guarda('piel_cuerpo', i, a, b, 3e-4)
        cp, cn = a[costura[1]][icos] * caeC[:, None], b[costura[1]][icos] * caeC[:, None]; guarda('piel_cara', 100 + i, cp, cn, 1e-5)
        TD = np.vstack([a, cp])
        for q in R:
            if q.startswith(('tenis', 'balerina')): continue
            v = MA[q]
            if 'kq' not in v: dq, v['kq'] = kdP.query(v['p'], 8); z = 1 / (dq + .002); v['zq'] = z / z.sum(1, keepdims=True) * suave(.06, .02, dq[:, :1]); v['g'], v['F'] = suelda(v['p'], v['i']); v['A'] = vecinos(v['F'], v['g'].max() + 1); v['n0'] = norm_de(v['p'], v['g'], v['F'])
            e = (TD[v['kq']] * v['zq'][..., None]).sum(1)
            if np.abs(e).max() < 3e-4: continue
            E = np.zeros((v['g'].max() + 1, 3)); E[v['g']] = e
            for _ in range(40 if q == 'playera' and HOMBRE else 16 if HOMBRE else 4): E = .5 * E + .5 * (v['A'] @ E)
            e = E[v['g']]; guarda(q, i, e, norm_de(v['p'] + e, v['g'], v['F']) - v['n0'], 3e-4)
print('sin corregir, mm (máx, media):', {k: (round(a), round(b, 1)) for k, (a, b) in med.items()})
FORMAS['piel_cara'] = [(k - 100 + 52 if k >= 100 else k, *r) for k, *r in FORMAS['piel_cara']]  # 0-51 gestos; 52+ músculos
for q in list(FORMAS):
    if q in R or q == 'piel_cuerpo': FORMAS[q] = [(k + 52, *r) for k, *r in FORMAS[q]]

# ---------- pelo en tarjetas que siguen a hebras guía ----------
TARJ = HOMBRE or PEI.endswith('tarjetas.npz')      # peinado de tarjetas (los de Unreal) o de hebras (peina.py)
if TARJ: import pelo_corto; PO, NO, UV, TA, GI, FP, GU_, ncl, G9, CUERO = pelo_corto.tarjetas(PEI, MA['piel_cara'], crudo[0])
else:
    z = np.load(PEI); GU = z['guias'].astype(float); FU = z['fuera'].astype(float); capa = z['capa']; suel = z['suelto']; rg = np.random.default_rng(5); ns = 22; t0 = 43 * np.linspace(0, 1, ns) ** 1.18; a0 = np.floor(t0).astype(int).clip(0, 42); fr = (t0 - a0)[None, :, None]
    L = GU[:, a0] * (1 - fr) + GU[:, a0 + 1] * fr; N = FU[:, a0] * (1 - fr) + FU[:, a0 + 1] * fr; tg = np.gradient(L, axis=1); tg /= np.linalg.norm(tg, axis=2, keepdims=True) + 1e-9; N -= tg * (N * tg).sum(2, keepdims=True); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9
    for _ in range(3): N[:, 1:-1] = (N[:, :-2] + 2 * N[:, 1:-1] + N[:, 2:]); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9
    S = np.cross(tg, N); COL = [(8, 230, 8, 1016), (260, 500, 8, 1020), (532, 738, 8, 1010), (800, 996, 40, 1010)]; FINA = [(1060, 1256, 14, 766), (1305, 1510, 12, 760), (1575, 1785, 14, 764), (24, 236, 1036, 2020)]; n = len(L); u = np.linspace(0, 1, ns) ** 1.18
    ancho = np.where(suel, .010, .0165) * rg.uniform(.85, 1.2, n); prof = ancho[:, None] * (1 - .25 * u[None] ** 2); gi = rg.normal(0, .16, n)[:, None, None]; SG = S * np.cos(gi) + N * np.sin(gi); PO = np.stack([L - SG * prof[..., None] / 2, L + SG * prof[..., None] / 2], 2) ; comba = N * .0012; NO = np.stack([N - S * .45, N + S * .45], 2); NO /= np.linalg.norm(NO, axis=3, keepdims=True)
    UV = np.zeros((n, ns, 2, 2))
    for i in range(n): a, b, c, d = (FINA if suel[i] or capa[i] > .86 else COL)[rg.integers(4)]; e = (a, b) if rg.random() < .5 else (b, a); UV[i, :, 0, 0], UV[i, :, 1, 0] = np.array(e) / 2048; UV[i, :, :, 1] = (c + (d - c) * u)[:, None] / 2048
    # hebras guía: pocas, repartidas; cada tarjeta copia a sus dos más cercanas
    G9 = 10; tg9 = np.linspace(0, 43, G9); a9 = np.floor(tg9).astype(int).clip(0, 42); f9 = (tg9 - a9)[None, :, None]; L9 = GU[:, a9] * (1 - f9) + GU[:, a9 + 1] * f9; ncl = 110; cz = L9[:, [1, 4, 7, 9]].reshape(n, -1); ce = [int(rg.integers(n))]
    dm = np.linalg.norm(cz - cz[ce[0]], axis=1)
    while len(ce) < ncl: ce.append(int(dm.argmax())); dm = np.minimum(dm, np.linalg.norm(cz - cz[ce[-1]], axis=1))
    dg, kg = cKDTree(cz[ce]).query(cz, 2); wg = dg[:, 1] / (dg.sum(1) + 1e-9); GI = np.zeros((n, ns, 2, 4), 'f4'); GI[..., 0] = kg[:, 0, None, None]; GI[..., 1] = kg[:, 1, None, None]; GI[..., 2] = wg[:, None, None]; GI[..., 3] = u[None, :, None]
    i0 = np.arange(n)[:, None] * ns * 2 + np.arange(ns - 1)[None] * 2; FP = np.stack([i0, i0 + 1, i0 + 2, i0 + 1, i0 + 3, i0 + 2], -1); orden = np.argsort(capa); FP = FP[orden].reshape(-1); TA = np.concatenate([np.repeat(SG[:, :, None], 2, 2), np.ones((n, ns, 2, 1))], -1)
    GU_ = L9[ce]

# ---------- escribe ----------
class Paquete:
    def __init__(s): s.b, s.h = bytearray(), {}
    def pon(s, n, a): a = np.ascontiguousarray(a); s.b += b'\0' * (-len(s.b) % 4); s.h[n] = [len(s.b), a.size, {'f4': 'f', 'u4': 'I', 'u2': 'H', 'i2': 'h', 'i1': 'b', 'u1': 'B'}[a.dtype.str[1:]]]; s.b += a.tobytes()
    def cierra(s, f, meta):
        h = json.dumps(dict(meta, partes=s.h), ensure_ascii=False, separators=(',', ':')).encode(); h += b' ' * (-(len(h) + 8) % 4); open(f, 'wb').write(b'RLR5' + struct.pack('<I', len(h)) + h + s.b); print(os.path.basename(f), round(os.path.getsize(f) / 1e6, 2), 'MB')


def mete(q, n, m):
    q.pon(n + '.p', m['p'].astype('f4')); nn = m['n'] / (np.linalg.norm(m['n'], axis=1, keepdims=True) + 1e-9); q.pon(n + '.n', np.round(nn * 32767).astype('i2')); q.pon(n + '.uv', m['uv'].astype('f4')); q.pon(n + '.i', m['i'] if len(m['p']) > 65535 else m['i'].astype('u2')); q.pon(n + '.j', m['j']); q.pon(n + '.w', m['w'])
    if m['t'] is not None: q.pon(n + '.t', np.round(m['t'] * 127).astype('i1'))
    if n == 'piel_cara':  # el cuero cabelludo se pinta del tono del pelo
        if TARJ: q.pon(n + '.cu', np.round(255 * CUERO).astype('u1'))
        else: import peina; CV, _, _, CB = peina.cuero(D); q.pon(n + '.cu', np.round(255 * suave(.62, 1., CB[cKDTree(CV).query(m['p'])[1]])).astype('u1'))
    F = FORMAS.get(n, []); L = []
    if F:
        for k, ix, dp, dn in F: e = float(np.abs(dp).max()) or 1.; L.append([k, len(ix), e]); 
        q.pon(n + '.fi', np.concatenate([f[1] for f in F])); q.pon(n + '.fp', np.concatenate([np.round(f[2] / l[2] * 32767).astype('i2') for f, l in zip(F, L)])); q.pon(n + '.fn', np.concatenate([np.clip(np.round(f[3] * 63), -127, 127).astype('i1') for f in F]))
    return L


def bajo_falda(m, c):
    """Las piernas dentro de la falda tampoco se dibujan: la falda es suelta y al caminar el muslo la atravesaría."""
    y = m['p'][:, 1]; pierna = m['W'][:, [i for i, h in enumerate(H) if h.startswith(('thigh', 'calf', 'pelvis', 'spine_01'))]].sum(1) > .5; borde = {'vestido': .575, 'noche': .20}.get(c); return pierna & (y > borde) & (y < 1.13) if borde else np.zeros(len(y), bool)


meta = dict(autor='RLR · Ricardo López Reyero', huesos=H, padre=PA, reposo=np.round(R0, 5).tolist(), gestos=ORDEN, musculos=[{k: c[k] for k in ('k', 'tipo', 'hueso', 'dato')} for c in CORR], **(dict(alturas=ALTURAS) if HOMBRE else {})); q = Paquete(); meta['mallas'] = {n: mete(q, n, m) for n, m in MA.items() if n not in R}; q.cierra(SAL + '/ella.bin', meta)
for c, L_ in ({} if CLON else CONJ).items():
    q = Paquete(); me = {n: mete(q, n, MA[n]) for n in L_}
    if L_:  # la piel tapada no se dibuja: así nunca atraviesa la tela
        QV, QF, o = [], [], 0
        for n in L_: QV.append(MA[n]['p']); QF.append(MA[n]['i'].reshape(-1, 3).astype(int) + o); o += len(MA[n]['p'])
        for n in ('piel_cuerpo', 'piel_cara'):
            r = recorta(dict(POSITION=MA[n]['p'].copy(), NORMAL=MA[n]['n'].copy(), I=MA[n]['i'].astype(int).copy()), np.vstack(QV), np.vstack(QF), 3 if n == 'piel_cuerpo' else 5); k = np.setdiff1d(np.arange(0), []); tap = {tuple(t) for t in r['I'].reshape(-1, 3).tolist()}; ver = np.array([t for t in MA[n]['i'].reshape(-1, 3).tolist() if tuple(t) not in tap]); ver = ver[~bajo_falda(MA[n], c)[ver].all(1)]; ver = ver[~lejos_de_orilla(MA[n]['p'][ver].mean(1), [MA[x]['p'] for x in L_ if x != 'gym_camiseta'], [MA[x]['i'] for x in L_ if x != 'gym_camiseta'])] if HOMBRE else ver
            if HOMBRE and c == 'gym' and n == 'piel_cuerpo': m = MA[n]['p']; T = MA[n]['i'].reshape(-1, 3); ce = m[T].mean(1); ver = np.unique(np.vstack([ver, T[np.linalg.norm(np.c_[abs(ce[:, 0]) - .185, de_ella(ce[:, 1]) - 1.30, ce[:, 2] + .01], axis=1) < .068]]), axis=0)      # en la camiseta de tirantes la axila sigue completa hacia adentro
            q.pon('ver.' + n, ver.astype('u2').ravel())
    q.cierra(f'{SAL}/ropa_{c}.bin', dict(mallas=me))
q = Paquete(); q.pon('p', PO.reshape(-1, 3).astype('f4')); q.pon('n', np.round(NO.reshape(-1, 3) * 32767).astype('i2')); q.pon('uv', UV.reshape(-1, 2).astype('f4')); q.pon('t', np.round(TA.reshape(-1, 4) * 127).astype('i1')); q.pon('g', GI.reshape(-1, 4)); q.pon('i', FP.astype('u4')); q.pon('guia', GU_.astype('f4')); q.cierra(SAL + '/pelo.bin', dict(guias=ncl, puntos=G9, **(dict(tarjetas=True) if TARJ else {})))
