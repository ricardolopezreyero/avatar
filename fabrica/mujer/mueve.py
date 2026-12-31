"""RLR · Le pone la cara y la piel de M1 a una mujer del molde que ya camina, gesticula y entra a la isla — Ricardo López Reyero
    python3 fabrica/mujer/mueve.py BASE PERSONA elegido.json BARBA.png SALIDA
BASE: lo que salió de Unreal de una mujer del molde (cara.glb y gestos/). PERSONA: base.f32 y limpia2.jpg. Deja en SALIDA cara.glb, gestos/ y cara_piel.png, listos para fabrica/web/clona.py.
Hace falta face_landmarker.task en la carpeta donde se corre (lo usa amolda_cara.py para casar ojos, nariz y boca)."""
import glob, json, os, struct, subprocess, sys
import numpy as np
from scipy.spatial import cKDTree; from scipy.sparse import csr_matrix
_RLR = "Ricardo López Reyero"
AQ = os.path.dirname(os.path.abspath(__file__)); H = AQ + '/../hombre/cuerpo'; sys.path[:0] = [AQ + '/../web', H]
from glb import lee; from gnm import a, mj
BA, PE, EL, BAR, SAL = sys.argv[1:6]; FI = json.load(open(EL)); os.makedirs(SAL + '/gestos', exist_ok=True); W = SAL + '/.w'; os.makedirs(W, exist_ok=True); C = lee(BA + '/cara.glb')[1]; crudo = [c['POSITION'].astype(float) for c in C]
# la forma final de la cara: la del retrato más los ajustes elegidos
G = np.fromfile(PE + ('/forma.f32' if os.path.exists(PE + '/forma.f32') else '/base.f32'), 'f4').reshape(-1, 3).astype(float); D = a('faceDelta').astype(float); n = D.shape[1]; f = FI['rasgos'] if 'rasgos' in FI else FI['params']['face']      # en la serie, los de su ficha
for k, nom in enumerate(mj['faceSliders']):
    if f.get(nom): G[:n] += f[nom] * D[k]
G.astype('f4').tofile(W + '/forma.f32'); np.savez(W + '/am.npz', cara=crudo[0])
u = W + '/ue'; os.path.exists(u) or os.symlink(os.path.abspath(BA), u); corre = lambda *x: subprocess.run([sys.executable, *x], check=True)
corre(H + '/amolda_cara.py', u, W + '/am.npz', W + '/forma.f32', W + '/cara.npz'); z = np.load(W + '/cara.npz'); nueva = [z[f'c{i}'].astype(float) for i in range(len(C))]
def normales(P, F):
    N = np.zeros_like(P); q = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); [np.add.at(N, F[:, k], q) for k in range(3)]; return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
def parpados(m=.0165, M=.026):
    """Los párpados tienen que abrazar la bola del ojo: guardan la distancia que tenían en el molde, y de la cara nueva toman lugar, tamaño e inclinación. Se funde con lo demás entre `m` y `M` metros del centro."""
    for e in (3, 4):
        c = crudo[e].mean(0) * [1, 1, 0] + [0, 0, (crudo[e][:, 2].max() + crudo[e][:, 2].min()) / 2]; q = crudo[0] - c; d = np.linalg.norm(q, axis=1); k = (d > .0125) & (d < .022) & (q[:, 2] > .001); X = np.c_[q[k], np.ones(k.sum())]; w = np.ones(k.sum())
        for _ in range(8): A = np.linalg.lstsq(X * w[:, None], (nueva[0][k] - c) * w[:, None], rcond=None)[0]; r = np.linalg.norm(X @ A - (nueva[0][k] - c), axis=1); w = 1 / np.sqrt(1 + (r / (np.median(r) + 1e-6)) ** 2)      # lo que quedó torcido casi no cuenta
        t = A[3]; L = A[:3]; print('ojo', e, 'se mueve mm', (t * 1e3).round(2), 'tamaño', np.linalg.svd(L)[1].round(3), 'error mm', round(np.median(r) * 1e3, 2)); nueva[e] = crudo[e] + t
        for i in range(len(C)):
            if i in (3, 4): continue
            v = crudo[i] - c; d = np.linalg.norm(v, axis=1); k = d < M; u = v[k] @ L; u *= (d[k] / (np.linalg.norm(u, axis=1) + 1e-9))[:, None]; x = np.clip((M - d[k]) / (M - m), 0, 1); x = (x * x * (3 - 2 * x))[:, None]; nueva[i][k] = nueva[i][k] * (1 - x) + (c + t + u) * x


def alisa(vueltas=8):
    """El ajuste fino deja arruguitas de medio milímetro (barbilla, mejillas): se alisa cuánto se movió cada punto, no la forma, y así se conserva la piel limpia del molde."""
    _, g = np.unique(crudo[0].round(6), axis=0, return_inverse=True); g = g.ravel(); F = g[C[0]['I'].reshape(-1, 3)]; e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); m = g.max() + 1
    A = csr_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (m, m)); gr = np.maximum(np.asarray(A.sum(1)), 1); D = np.zeros((m, 3)); D[g] = nueva[0] - crudo[0]
    for _ in range(vueltas): D = .4 * D + .6 * (A @ D) / gr
    nueva[0] = crudo[0] + D[g]


def gesto(n): return np.fromfile(BA + f'/gestos/{[x for x in os.listdir(BA + "/gestos") if x.endswith(n + ".bin")][0]}', '<f4').reshape(-1, 3)
kg = cKDTree(gesto('Default')[:, [0, 2, 1]] / 100.).query(np.vstack(crudo))[1]; CIERRA = .13; corta = np.cumsum([0] + [len(c) for c in crudo])
def entorna():
    """La mirada en reposo, un poco menos abierta: un pedacito del parpadeo se queda puesto (y al parpadeo se le descuenta)."""
    for n in ('EyeBlinkLeft', 'EyeBlinkRight'):
        d = (gesto(n) - gesto('Default'))[kg][:, [0, 2, 1]] / 100. * CIERRA
        for i in range(len(C)): nueva[i] = nueva[i] + d[corta[i]:corta[i + 1]] * (i not in (3, 4))


ALEGRE = {k: v for l in ('Left', 'Right') for k, v in (('MouthSmile' + l, .09), ('CheekSquint' + l, .06))} if 'rasgos' in FI or FI.get('alegre') else {}
def alegra():
    """La boca del retrato, seria, se ve triste en 3D: se queda puesta una sonrisa apenas (y a ese gesto se le descuenta)."""
    for n, k in ALEGRE.items():
        d = (gesto(n) - gesto('Default'))[kg][:, [0, 2, 1]] / 100. * k
        for i in range(len(C)): nueva[i] = nueva[i] + d[corta[i]:corta[i + 1]] * (i not in (3, 4))


alisa(); parpados(); entorna(); alegra(); np.savez(W + '/cara.npz', **{**{k: z[k] for k in z.files}, **{f'c{i}': v for i, v in enumerate(nueva)}})
corre(H + '/amolda_piel.py', u, W + '/cara.npz', W + '/forma.f32', PE + '/limpia2.jpg', BAR, SAL + '/cara_piel.png', '0')


def maquilla(f, V, uv):
    """La piel viene de un retrato con luz pareja: un poco de rubor, labio con más color y la línea de las pestañas, para que de lejos la cara no se vea plana. Todo se mide en metros sobre la cara."""
    from PIL import Image; from scipy.interpolate import LinearNDInterpolator as Li; from scipy.ndimage import gaussian_filter
    I = np.asarray(Image.open(f).convert('RGB'), 'f4') / 255; L = 512; yy, xx = np.mgrid[0:L, 0:L] / (L - 1.); k = V[:, 2] > .02; Q = Li(uv[k], V[k])(xx, yy); Q = np.nan_to_num(Q, nan=9.); sv = lambda x: x * x * (3 - 2 * x)
    ojos = [c.mean(0) for c in nueva[3:5]]; oy = np.mean([o[1] for o in ojos]); caso = lambda d, r: sv(np.clip(1 - d / r, 0, 1)); X, Y = abs(Q[..., 0]), Q[..., 1]
    rubor = caso(np.hypot((X - .047) / 1.35, (Y - oy + .036 - (X - .047) * .55) / .85), .026); hueso = caso(np.hypot(X - .046, (Y - oy + .016) * 1.6), .017); nariz = caso(np.hypot(X * 2.2, (Y - oy + .02) * .55), .018)
    otra = lambda m: np.asarray(Image.fromarray(gaussian_filter(m, 2).astype('f4')).resize(I.shape[1::-1], Image.BICUBIC))[..., None]
    ru = 1 if 'rasgos' not in FI else .35 + .35 * np.clip((np.median(I[I.shape[0] // 3:I.shape[0] // 2]) - .35) / .3, 0, 1); I = I * (1 - ru * otra(rubor) * np.array([.015, .085, .07])) ; I = I * (1 + .035 * otra(np.maximum(hueso, nariz * .7)))
    # lo hondo (fosas de la nariz, comisuras, pliegues) recibe poca luz: el retrato no lo trae y sin eso se ve relleno
    import trimesh; F = C[0]['I'].reshape(-1, 3); m3 = trimesh.Trimesh(V, F, process=False); ry = trimesh.ray.ray_pyembree.RayMeshIntersector(m3); zona = np.where((V[:, 2] > .05) & (V[:, 1] > oy - .085) & (V[:, 1] < oy + .03))[0]; N = normales(V, F)[zona]; r = np.random.default_rng(5); tapa = np.zeros(len(zona))
    for _ in range(96):
        d = r.normal(size=N.shape); d /= np.linalg.norm(d, axis=1, keepdims=True); d = d + N; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; o = V[zona] + N * 2e-4; t, i = ry.intersects_id(o, d, multiple_hits=False, return_locations=False); tapa[i] += 1 / 96
    hondo = np.zeros(len(V)); hondo[zona] = np.clip((tapa - .45) / .45, 0, 1); lejos = np.minimum(*[np.linalg.norm(V - c, axis=1) for c in ojos]); hondo *= np.clip((lejos - .016) / .006, 0, 1); H = np.nan_to_num(Li(uv, hondo)(xx, yy)); H = np.asarray(Image.fromarray(gaussian_filter(H, .8).astype('f4')).resize(I.shape[1::-1], Image.BILINEAR))[..., None]; print('hondo', round(float(hondo.max()), 2), (hondo > .5).sum())
    I = I * (1 - H * np.array([.72, .84, .86]))
    m = np.asarray(Image.open(AQ + '/../web/labios.png').resize(I.shape[1::-1], Image.BICUBIC), 'f4')[..., None] / 255; Mq = FI.get('maquillaje')
    if not Mq: I = I * (1 - m * np.array([.05, .20, .15]))
    else:      # su propio labial y su sombra de ojos
        l = I.mean(2, keepdims=True); t = np.array(Mq['labio']); I = I * (1 - m * Mq['fuerza']) + (t / t.mean() * l * Mq.get('hondo', .92)).clip(0, 1) * m * Mq['fuerza']
        s = otra(caso(np.hypot((X - .034) / 1.7, (Y - oy - .010) / .62), .017)); I = I * (1 - s * Mq['sombra'] * (1 - np.array(Mq['tono'])))
    ceja = otra(sv(np.clip(1 - np.maximum(abs(X - .032) / .030, abs(Y - oy - .020) / .013), 0, 1) * 2 ** .5 / 1.5).clip(0, 1)); g = I.mean(2, keepdims=True); osc = np.clip((np.median(g) * .86 - g) / .15, 0, 1); I = I * (1 + ceja.clip(0, 1) * osc * np.array([.16, -.06, -.22]) * FI.get('ceja', 1))      # ceja del color de su pelo, no gris
    Image.fromarray((I.clip(0, 1) * 255).round().astype('u1')).save(f)


maquilla(SAL + '/cara_piel.png', nueva[0], C[0]['TEXCOORD_0'])
b = bytearray(open(BA + '/cara.glb', 'rb').read()); m = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + m]); o = 28 + m; P = [p for q in j['meshes'] for p in q['primitives']]
for p, c, v, w in zip(P, C, crudo, nueva):
    _, g = np.unique(v.round(6), axis=0, return_inverse=True); g = g.ravel(); F = g[c['I'].reshape(-1, 3)]; A, B = np.zeros((g.max() + 1, 3)), np.zeros((g.max() + 1, 3)); A[g], B[g] = v, w      # las normales giran lo mismo que giró la piel
    N = c['NORMAL'][:, :3].astype(float) + normales(B, F)[g] - normales(A, F)[g]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    for q, x in (('POSITION', w), ('NORMAL', N)):
        acc = j['accessors'][p['attributes'][q]]; e = j['bufferViews'][acc['bufferView']]; np.ndarray((acc['count'], 3), '<f4', b, o + e.get('byteOffset', 0) + acc.get('byteOffset', 0), (e.get('byteStride') or 12, 4))[:] = x
        if 'min' in acc: acc['min'], acc['max'] = x.min(0).tolist(), x.max(0).tolist()
s = json.dumps(j, separators=(',', ':')).encode(); s = s + b' ' * (m - len(s)) if len(s) <= m else bytes(b[20:20 + m]); b[20:20 + m] = s; open(SAL + '/cara.glb', 'wb').write(b)
# los 52 gestos: cada punto de la cara se mueve lo mismo que antes, desde su lugar nuevo
L = sorted(glob.glob(BA + '/gestos/*.bin')); en = lambda x: np.fromfile(x, '<f4').reshape(-1, 3); base = en([x for x in L if x.endswith('Default.bin')][0]); d, k = cKDTree(base[:, [0, 2, 1]] / 100.).query(np.vstack(crudo)); print('gestos: punto más lejano (mm)', d.max() * 1e3)
N0 = (np.vstack(nueva) * 100.)[:, [0, 2, 1]]
for x in L: (N0 + (en(x) - base)[k] * (1 - CIERRA if 'EyeBlink' in x else 1 - next((v for n, v in ALEGRE.items() if x.endswith(n + '.bin')), 0))).astype('<f4').tofile(SAL + '/gestos/' + os.path.basename(x))
print('lista', len(L), 'gestos; la cara se movió hasta', round(np.linalg.norm(nueva[0] - crudo[0], axis=1).max() * 1e3, 1), 'mm')
