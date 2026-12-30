# RLR · Arma la V3 y la V4: cara, cuerpo, pelo ondulado y su ropero — Ricardo López Reyero
"""python3 tres.py PIEZAS SALIDA.glb [moldes.npz ...]"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *
from ropero import *
from ondas import ondula
from moldea import aplica
_RLR = "Ricardo López Reyero"
AQ = os.path.dirname(os.path.abspath(__file__)); D, SAL = sys.argv[1:3]
jc, C, ac = lee(D + '/cara.glb'); jb, B, ab = lee(D + '/cuerpo.glb'); PELO = {n: lee(f'{D}/{n}.glb')[1][0] for n in ('pelo0', 'pelo1', 'cejas')}
for m in sys.argv[3:]:
    m, f = (m.split('@') + ['1'])[:2]; aplica(C, [PELO['cejas']], np.load(m), float(f))
if os.path.exists(D + '/cara_pelo.glb'):  # el pelo se peinó sobre otra cabeza: se mueve lo mismo que se movió la piel debajo
    from scipy.spatial import cKDTree
    a0 = lee(D + '/cara_pelo.glb')[1][0]; v0 = a0['POSITION'].astype(float); du, k = cKDTree(C[0]['TEXCOORD_0']).query(a0['TEXCOORD_0']); assert du.max() < 1e-3, du.max()
    dv = C[0]['POSITION'].astype(float)[k] - v0; ar = cKDTree(v0); print('la cabeza se movió, mm', abs(dv).max(0) * 1000)
    for p in PELO.values():
        q = p['POSITION'].astype(float); d, i = ar.query(q, 24); w = 1 / (d + .004) ** 2; w /= w.sum(1)[:, None]
        p['POSITION'] = (q + (dv[i] * w[..., None]).sum(1) * np.exp(-(np.maximum(d[:, 0] - .02, 0) / .05) ** 2)[:, None]).astype('f4')
    retoca([C[0]], [dict(espejo=True, centro=[.0275, 1.5775, .092], radio=[.013, .011, .025], mueve=[.0010, .0022, -.0006]), dict(espejo=True, centro=[.040, 1.592, .080], radio=[.018, .016, .03], mueve=[.0004, .0009, .0008])])  # sonrisa leve
retoca([C[i] for i in (0, 5, 6, 7, 8)], [dict(espejo=True, centro=[.032, 1.643, .089], radio=[.026, .0085, .03], mueve=[0, -.0013, 0]), dict(espejo=True, centro=[.032, 1.627, .088], radio=[.024, .008, .03], mueve=[0, .0007, 0])])  # mirada relajada, como en la foto
g = PELO['cejas']['POSITION'].astype(float); c = g[:, 1].mean(); g[:, 1] = c - .001 + (g[:, 1] - c) * .74; PELO['cejas']['POSITION'] = g
retoca(B, json.load(open(AQ + '/retoques.json'))['cuerpo'] + [dict(espejo=True, centro=[.178, 1.365, -.03], radio=[.075, .11, .10], mueve=[-.013, -.004, 0])]); P = Piel(jb, ab, B[0], jc, C[0]); cad = Cadera(P); V = P.V; X, Y, Z = V.T; x = abs(X); mg = P.manga(V)
frente = suave(-.055, .03, Z)


def escote(a, df, db, y0=1.432, potencia=2.):
    """>0 donde hay tela: hueco ovalado visto de frente (df = hondo al frente, db = hondo atrás)."""
    h = db + (df - db) * frente; q = np.maximum(y0 - Y, 0) / h; d = ((x / a) ** potencia + q ** potencia) ** (1 / potencia); return np.where(Y > 1.47, -.05, (d - 1) * a)


manga = lambda largo: np.where((x > .10) & (P.brazo > .03), largo - mg, .1)
tirante = lambda ancho, xc=.085: np.where(Y > 1.33, ancho - abs(x - xc), .1)
def sisa(xa=.128, yb=1.315):
    """Sin mangas: corta por el hombro y baja bajo la axila."""
    return np.minimum(np.where(Y > yb, xa + .03 * suave(1.40, 1.32, Y) - x, .1), np.where(P.brazo > .45, -.02, .1))
talle = lambda q: (lambda W: .0015 + (q - .0015) * suave(1.135, 1.17, W[:, 1])); entra = lambda q: (lambda t: .0036 + (q - .0036) * suave(0, .12, t))  # la blusa se mete bajo la falda sin escalón
todo = lambda *f: np.minimum.reduce(f); R = {}
cinta = lambda y, h, aire=.009: falda(P, cad, y + h / 2, y - h / 2, None, aire, None, 8, .003)
# 1 · vestido azul de la foto: entallado, manga corta, cuello redondo
R['azul_top'] = tela(P, todo(escote(.083, .075, .03), manga(.155), Y - 1.10), talle(.0032), 26, 0, puente=6); R['azul_falda'] = falda(P, cad, 1.150, .53, lambda t: -.012 * suave(.45, 1, t), entra(.0065))
# 2 · diario: vestido crema de flores con cinturón
R['diario_top'] = tela(P, todo(escote(.088, .085, .03), manga(.14), Y - 1.10), talle(.0040), 30, 0, puente=6); R['diario_falda'] = falda(P, cad, 1.150, .50, lambda t: .085 * t ** 1.1, entra(.009), lambda a, t: .011 * t * np.cos(a * 15 + .6 * np.sin(a * 3)) * suave(.05, .5, t)); R['diario_cinto'] = cinta(1.143, .030, .0125)
# 3 · gimnasio: top y mallas de cintura alta
R['gym_top'] = tela(P, todo(escote(.068, .105, .10), sisa(.112), Y - 1.205), .0028, 10, 0, puente=2); R['gym_malla'] = tela(P, todo(1.085 - Y, Y - .115, np.where(P.brazo > .03, -.02, .1)), .0024, 6, 0, puente=1)
# 4 · noche: vestido largo de tirantes
R['noche_top'] = tela(P, todo(escote(.105, .135, .20, potencia=1.35), sisa(.125), Y - 1.10), talle(.0036), 22, 0, puente=5); R['noche_falda'] = falda(P, cad, 1.150, .018, lambda t: .15 * t ** 1.7, entra(.0065), lambda a, t: .020 * t ** 1.4 * np.cos(a * 11 + 1.1 * np.sin(a * 2)), 150)
# 5 · alberca: traje de baño completo y pareo
pierna = Y - (.905 + .105 * np.clip((x - .045) / .12, 0, 1.2) ** 1.15); R['alberca_traje'] = tela(P, todo(escote(.088, .125, .20), sisa(.115), pierna, np.where(P.brazo > .45, -.02, .1)), .0024, 8, 0, puente=2); R['alberca_pareo'] = falda(P, cad, 1.035, .36, lambda t: .05 * t, .0075, lambda a, t: .010 * t * np.cos(a * 13 + np.sin(a * 2)), 90, .002, bajo=lambda a: .16 * np.cos(a - .9))
# calzado
bal = lambda u: np.interp(u, [0, .12, .3, .62, .74, .85, 1], [.060, .056, .036, .027, .034, .06, .08]); ten = lambda u: np.interp(u, [0, .1, .25, .42, .55, 1], [.082, .078, .074, .088, .10, .10])
for n, f, a, s in (('balerina', bal, .003, .006), ('tenis', ten, .006, .020)):
    L = [zapato(P, l, a, s, f, .010) for l in (1, -1)]; R[n] = pega(L[0][0], L[1][0]); R[n + '_suela'] = pega(L[0][1], L[1][1])
ondula(PELO['pelo0'], cad, semilla=3); ondula(PELO['pelo1'], cad, semilla=8)
POSE = json.load(open(AQ + '/postura.json')); L = [(n, lista(p)) for n, p in R.items()]; posa(jc, ac, C, POSE); posa(jb, ab, B, POSE); posa(jb, ab, [p for _, p in L], POSE)
if os.environ.get('MIRA'): np.save(os.environ['MIRA'], np.array([(n, p['POSITION'], p['I'].reshape(-1, 3)) for n, p in L + [('cuerpo', B[0]), ('cara', C[0]), ('pelo0', PELO['pelo0']), ('pelo1', PELO['pelo1'])]], dtype=object), allow_pickle=True)
nombres = ['piel_cara', 'dientes', 'saliva', 'ojo_i', 'ojo_d', 'sombra_ojo', 'pestanas', 'lagrimal', 'cartilago']; escribe([(n, p) for n, p in zip(nombres, C) if n != 'saliva'] + [('piel_cuerpo', B[0])] + L + list(PELO.items()), SAL)
