# RLR · Pone los doce peinados en la cabeza de H1: vienen de Unreal en el lugar de otra cabeza — Ricardo López Reyero
"""python3 acomoda_pelo.py CARPETA       lee CARPETA/pelo/*.glb y escribe CARPETA/pelo/ok/*.glb
El de H1 (Messy) está de las dos formas, suelto y ya puesto en él: de ahí sale el cambio, que sirve para todos los de la misma cabeza.
BrushCut y Coil se hicieron en cabezas de otra talla: antes se arriman hasta que sus raíces tocan la piel."""
import glob, json, os, struct, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'web'))
from glb import lee
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from pelo_corto import islas
_RLR = "Ricardo López Reyero"
D = sys.argv[1]; os.makedirs(D + '/pelo/ok', exist_ok=True); pos = lambda f: lee(f)[1][0]['POSITION'].astype(float); c = lee(D + '/base/molde_h/ue/cara.glb')[1][0]; C, CN = c['POSITION'].astype(float), c['NORMAL'][:, :3].astype(float); piel = cKDTree(C)
a, b = pos(D + '/pelo/Messy.glb'), pos(glob.glob(D + '/base/molde_h/Hair*LOD0.glb')[0]); u = lambda P: np.c_[P, np.ones(len(P))]; A = np.linalg.lstsq(u(a), b, rcond=None)[0]; resto = b - u(a) @ A; ka = cKDTree(a)


def puesto(P): d, i = ka.query(P, 40); w = 1 / (d + .006) ** 2; return u(P) @ A + (resto[i] * (w / w.sum(1, keepdims=True))[..., None]).sum(1) * np.exp(-(d[:, :1] / .03) ** 2)


def raices(f):
    p = lee(f)[1][0]; V = p['POSITION'].astype(float); v = p['TEXCOORD_0'][:, 1]; n, l = islas(p); v0, v1 = np.full(n, 9.), np.full(n, -9.); np.minimum.at(v0, l, v); np.maximum.at(v1, l, v); m = lambda q: np.stack([np.bincount(l[q], V[q, j], n) / np.maximum(np.bincount(l[q], minlength=n), 1) for j in range(3)], 1); r = np.stack([m(v <= v0[l] + 1e-4), m(v >= v1[l] - 1e-4)]); return r


def sep(P): d, i = piel.query(P); return ((P - C[i]) * CN[i]).sum(1)


for f in sorted(glob.glob(D + '/pelo/*.glb')):
    n = os.path.basename(f); g = lambda P: P
    if n in ('BrushCut.glb', 'Coil.glb'):
        R = raices(f); m = pos(f).mean(0); mov = lambda x, P: (P - m) * [1 + x[2], 1 + x[3], 1 + x[4]] + m + [0, x[0], x[1]]; e = lambda x: np.min([abs(sep(u(mov(x, r)) @ A)) for r in R], 0) * 1e3
        x = min((least_squares(lambda x: np.r_[e(x), np.array(x[2:]) * 60], [y, z, .04, .04, .04], loss='soft_l1', f_scale=2., diff_step=1e-3) for y in (.13, .15, .17) for z in (-.01, .01)), key=lambda s: s.cost).x; print(n, 'se arrima', x.round(3)); g = lambda P: mov(x, P)
    V = puesto(g(pos(f))); r = [sep(puesto(g(q))) for q in raices(f)]; s = np.where(abs(r[0]) < abs(r[1]), *r) * 1e3; print(n, 'raíz a la piel, mm', np.percentile(s, [5, 50, 95]).round(1), 'alto', V.min(0).round(3)[1], V.max(0).round(3)[1])
    B = bytearray(open(f, 'rb').read()); h = struct.unpack('<I', B[12:16])[0]; j = json.loads(B[20:20 + h]); q = j['accessors'][j['meshes'][0]['primitives'][0]['attributes']['POSITION']]; w = j['bufferViews'][q['bufferView']]; i = 28 + h + w.get('byteOffset', 0) + q.get('byteOffset', 0)
    np.ndarray((q['count'], 3), '<f4', B, i, (w.get('byteStride') or 12, 4))[:] = V; assert abs(pos(f) - lee(f)[1][0]['POSITION']).max() == 0; open(D + '/pelo/ok/' + n, 'wb').write(B); assert abs(pos(D + '/pelo/ok/' + n) - V).max() < 1e-6
