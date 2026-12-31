"""RLR · Le pone la cara y la piel de M1 a una mujer del molde que ya camina, gesticula y entra a la isla — Ricardo López Reyero
    python3 fabrica/mujer/mueve.py BASE PERSONA elegido.json BARBA.png SALIDA
BASE: lo que salió de Unreal de una mujer del molde (cara.glb y gestos/). PERSONA: base.f32 y limpia2.jpg. Deja en SALIDA cara.glb, gestos/ y cara_piel.png, listos para fabrica/web/clona.py.
Hace falta face_landmarker.task en la carpeta donde se corre (lo usa amolda_cara.py para casar ojos, nariz y boca)."""
import glob, json, os, struct, subprocess, sys
import numpy as np
from scipy.spatial import cKDTree
_RLR = "Ricardo López Reyero"
AQ = os.path.dirname(os.path.abspath(__file__)); H = AQ + '/../hombre/cuerpo'; sys.path[:0] = [AQ + '/../web', H]
from glb import lee; from gnm import a, mj
BA, PE, EL, BAR, SAL = sys.argv[1:6]; os.makedirs(SAL + '/gestos', exist_ok=True); W = SAL + '/.w'; os.makedirs(W, exist_ok=True); C = lee(BA + '/cara.glb')[1]; crudo = [c['POSITION'].astype(float) for c in C]
# la forma final de la cara: la del retrato más los ajustes elegidos
G = np.fromfile(PE + '/base.f32', 'f4').reshape(-1, 3).astype(float); D = a('faceDelta').astype(float); n = D.shape[1]; f = json.load(open(EL))['params']['face']
for k, nom in enumerate(mj['faceSliders']):
    if f.get(nom): G[:n] += f[nom] * D[k]
G.astype('f4').tofile(W + '/forma.f32'); np.savez(W + '/am.npz', cara=crudo[0])
u = W + '/ue'; os.path.exists(u) or os.symlink(os.path.abspath(BA), u); corre = lambda *x: subprocess.run([sys.executable, *x], check=True)
corre(H + '/amolda_cara.py', u, W + '/am.npz', W + '/forma.f32', W + '/cara.npz'); z = np.load(W + '/cara.npz'); nueva = [z[f'c{i}'].astype(float) for i in range(len(C))]
corre(H + '/amolda_piel.py', u, W + '/cara.npz', W + '/forma.f32', PE + '/limpia2.jpg', BAR, SAL + '/cara_piel.png', '0')
def normales(P, F):
    N = np.zeros_like(P); q = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); [np.add.at(N, F[:, k], q) for k in range(3)]; return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
b = bytearray(open(BA + '/cara.glb', 'rb').read()); m = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + m]); o = 28 + m; P = [p for q in j['meshes'] for p in q['primitives']]
for p, c, v, w in zip(P, C, crudo, nueva):
    _, g = np.unique(v.round(6), axis=0, return_inverse=True); g = g.ravel(); F = g[c['I'].reshape(-1, 3)]; A, B = np.zeros((g.max() + 1, 3)), np.zeros((g.max() + 1, 3)); A[g], B[g] = v, w      # las normales giran lo mismo que giró la piel
    N = c['NORMAL'][:, :3].astype(float) + normales(B, F)[g] - normales(A, F)[g]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    for q, x in (('POSITION', w), ('NORMAL', N)):
        acc = j['accessors'][p['attributes'][q]]; e = j['bufferViews'][acc['bufferView']]; np.ndarray((acc['count'], 3), '<f4', b, o + e.get('byteOffset', 0) + acc.get('byteOffset', 0), (e.get('byteStride') or 12, 4))[:] = x
        if 'min' in acc: acc['min'], acc['max'] = x.min(0).tolist(), x.max(0).tolist()
s = json.dumps(j, separators=(',', ':')).encode(); s = s + b' ' * (m - len(s)) if len(s) <= m else bytes(b[20:20 + m]); b[20:20 + m] = s; open(SAL + '/cara.glb', 'wb').write(b)
# los 52 gestos: cada punto se mueve lo mismo que antes, desde su lugar nuevo
L = sorted(glob.glob(BA + '/gestos/*.bin')); base = np.fromfile([x for x in L if x.endswith('Default.bin')][0], '<f4').reshape(-1, 3); d, k = cKDTree(np.vstack(crudo)).query(base[:, [0, 2, 1]] / 100.); print('gestos: punto más lejano (mm)', d.max() * 1e3)
mueve = ((np.vstack(nueva) - np.vstack(crudo))[k] * 100.)[:, [0, 2, 1]]
for x in L: (np.fromfile(x, '<f4').reshape(-1, 3) + mueve).astype('<f4').tofile(SAL + '/gestos/' + os.path.basename(x))
print('lista', len(L), 'gestos; la cara se movió hasta', round(np.linalg.norm(nueva[0] - crudo[0], axis=1).max() * 1e3, 1), 'mm')
