# RLR · Amolda el cuerpo que se mueve (83 huesos) a la forma nueva de H1 sin tocar sus huesos ni su orden de puntos — Ricardo López Reyero
"""python3 amolda.py UE(cuerpo.glb,cara.glb) fin.npz SALIDA.npz
Lleva cada hueso a la postura del cuerpo nuevo, busca la superficie y trae de regreso sólo la diferencia. Manos y pies se quedan como están (ya traen dedos y amarras)."""
_RLR = "Ricardo López Reyero"
import os, sys, numpy as np, scipy.sparse as sp, trimesh
from scipy.sparse.linalg import factorized
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
A_ = os.path.dirname(os.path.abspath(__file__)) + '/../..'; sys.path[:0] = [A_ + '/web', A_ + '/movimientos']
from glb import lee; import pasa as mv
UE, FIN, SAL = sys.argv[1:4]; H, PA, IH = mv.HUESOS, mv.PADRE, mv.I; R0 = mv.desde_glb(UE + '/cuerpo.glb', UE + '/cara.glb').astype(float)
suave = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def mapa(j):
    s = j['skins'][0]['joints']; N = j['nodes']; pa = {h: i for i, n in enumerate(N) for h in n.get('children', [])}; o = []
    for q in s:
        while q is not None and (N[q].get('name') not in IH or N[q].get('name') in ('jaw', 'eye_l', 'eye_r')): q = pa.get(q)
        o.append(IH[N[q]['name']] if q is not None else 0)
    return np.array(o)
def pesos(p, m):
    J = np.hstack([p[f'JOINTS_{i}'] for i in range(3) if f'JOINTS_{i}' in p]).astype(int); W = np.hstack([p[f'WEIGHTS_{i}'] for i in range(3) if f'WEIGHTS_{i}' in p]).astype(float); o = np.zeros((len(J), 83)); np.add.at(o, (np.arange(len(J))[:, None], m[J]), W); return o / o.sum(1, keepdims=True)
jb, B, _ = lee(UE + '/cuerpo.glb'); jc, C, _ = lee(UE + '/cara.glb'); vb, vc = B[0]['POSITION'].astype(float), C[0]['POSITION'].astype(float); nb = len(vb)
V = np.vstack([vb, vc]); W = np.vstack([pesos(B[0], mapa(jb)), pesos(C[0], mapa(jc))]); F = np.vstack([B[0]['I'].reshape(-1, 3), C[0]['I'].reshape(-1, 3) + nb]).astype(int)
par = cKDTree(V).query_pairs(3e-4, output_type='ndarray'); _, g = sp.csgraph.connected_components(sp.csr_matrix((np.ones(len(par)), (par[:, 0], par[:, 1])), (len(V), len(V))), directed=False); u, i0 = np.unique(g, return_index=True); inv = g
X = V[i0]; WX = W[i0]; FX = inv[F]; FX = FX[(FX[:, 0] != FX[:, 1]) & (FX[:, 1] != FX[:, 2]) & (FX[:, 0] != FX[:, 2])]; n = len(X); print('puntos cosidos', n)
z = np.load(FIN); PT, FG = z['PT'].astype(float), z['FG'].astype(int); FG = FG[(FG < z['GUP']).all(1)]; usa = np.unique(FG); nu = trimesh.Trimesh(PT, FG, process=False); ray = trimesh.ray.ray_pyembree.RayMeshIntersector(nu)
JN = {}
for l, L in (('l', 'left'), ('r', 'right')):
    for a, b in (('upperarm', 'hombro'), ('lowerarm', 'codo'), ('hand', 'muneca'), ('thigh', 'cadera'), ('calf', 'rodilla'), ('foot', 'tobillo')): JN[a + '_' + l] = z[f'o_{L}_{b}']
# ---- torso: a qué altura y cuánto adelante va cada rebanada
dy = (JN['upperarm_l'] - R0[IH['upperarm_l']])[1]; dc = (JN['thigh_l'] - R0[IH['thigh_l']])[1]; ys = np.array([R0[IH['thigh_l']][1], R0[IH['upperarm_l']][1]]); aY = lambda y: y + np.interp(y, ys, [dc, dy]); br = np.array([any(q in h for q in ('upperarm', 'lowerarm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb')) for h in H])
def franjas(P, yy): return np.array([(lambda q: (q.min() + q.max()) / 2 if len(q) > 6 else np.nan)(P[abs(P[:, 1] - y) < .01][:, 2]) for y in yy])
yy = np.linspace(.99, 1.50, 27); a, b = franjas(X[(WX[:, br].sum(1) < .05) & (abs(X[:, 0]) < .11)], yy), franjas(PT[usa][abs(PT[usa][:, 0]) < .11], aY(yy)); dz = b - a; k = ~np.isnan(dz); dz = np.convolve(np.pad(np.interp(yy, yy[k], dz[k]), 2, 'edge'), np.ones(5) / 5, 'valid'); print('corre al frente mm', (dz * 1e3).round(0)[::5]); aZ = lambda y: np.interp(y, yy, dz)
def torso(P): Q = P.copy(); Q[:, 1] = aY(P[:, 1]); Q[:, 2] += aZ(P[:, 1]); return Q
# ---- brazos y piernas: gira y estira a lo largo; el giro sobre sí mismo se busca
uni = lambda v: v / np.linalg.norm(v)
def hacia(a, b): a, b = uni(a), uni(b); c = np.cross(a, b); return Ro.from_rotvec(c / (np.linalg.norm(c) + 1e-12) * np.arctan2(np.linalg.norm(c), a @ b)).as_matrix()
def tramo(a0, a1, b0, b1, giro=0.):
    e = uni(a1 - a0); s = np.linalg.norm(b1 - b0) / np.linalg.norm(a1 - a0); Q = hacia(a1 - a0, b1 - b0) @ Ro.from_rotvec(e * giro).as_matrix(); return Q, Q @ (np.eye(3) + (s - 1) * np.outer(e, e)), a0, b0
kn = cKDTree(PT[usa]); MAT = {}
for l in 'lr':
    for a, b in (('upperarm', 'lowerarm'), ('lowerarm', 'hand'), ('thigh', 'calf'), ('calf', 'foot')):
        a0, a1, b0, b1 = R0[IH[a + '_' + l]], R0[IH[b + '_' + l]], JN[a + '_' + l], JN[b + '_' + l]; hs = [i for i, h in enumerate(H) if h.startswith(a) and h.endswith('_' + l)]; m = WX[:, hs].sum(1) > .85; mejor = (9, 0)
        if a in ('lowerarm', 'upperarm'):
            for t in np.radians(np.arange(-90, 91, 6)): Q, M, p, q = tramo(a0, a1, b0, b1, t); d = np.minimum(kn.query((X[m] - p) @ M.T + q)[0], .02).mean() + 1e-3 * abs(t); mejor = min(mejor, (d, t))
        MAT[(a, l)] = tramo(a0, a1, b0, b1, mejor[1]); print(a, l, 'giro', round(np.degrees(mejor[1])), 'largo x', round(np.linalg.norm(b1 - b0) / np.linalg.norm(a1 - a0), 3))
QB = np.tile(np.eye(3), (83, 1, 1)); Y = np.zeros((n, 3)); T0 = torso(X)
for i, h in enumerate(H):
    w = WX[:, i:i + 1]; l = h[-1]; par_ = next((MAT[(a, l)] for a, pre in (('upperarm', ('upperarm',)), ('lowerarm', ('lowerarm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb')), ('thigh', ('thigh',)), ('calf', ('calf', 'foot', 'ball', 'bigtoe', 'indextoe', 'middletoe', 'ringtoe', 'littletoe'))) if h.startswith(pre)), None)
    if par_ is None: Y += w * T0
    else: Q, M, p, q = par_; QB[i] = Q; Y += w * ((X - p) @ M.T + q)
# ---- acercarse a la superficie, de tieso a suave
sel = np.array([any(h.startswith(q) for q in ('hand', 'index', 'middle', 'ring', 'pinky', 'thumb', 'ball')) or 'toe' in h for h in H]); mano = WX[:, sel].sum(1); pie = WX[:, [i for i, h in enumerate(H) if h.startswith('foot')]].sum(1); alto = X[:, 1]
cu = 1 - (1 - suave(1.575, 1.44, alto)) * suave(.150, .075, abs(X[:, 0])); fuerza = suave(.6, .0, mano) * suave(.085, .21, alto) * cu; fuerza *= np.where(WX[:, [IH['head'], IH['neck_02']]].sum(1) > .5, 0, 1)
E = np.unique(np.sort(np.vstack([FX[:, [0, 1]], FX[:, [1, 2]], FX[:, [2, 0]]]), 1), axis=0); Ad = sp.csr_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)); L = sp.diags(np.asarray(Ad.sum(1)).ravel()) - Ad
def normales(P, F): N = np.zeros_like(P); q = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); [np.add.at(N, F[:, k], q) for k in range(3)]; return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
NG = nu.face_normals; Z = Y.copy(); pasos = [(60, .06), (30, .05), (15, .04), (6, .03), (2, .025), (.6, .02), (.25, .015), (.12, .012)]
for lam, tope in pasos:
    q, d, ti = trimesh.proximity.closest_point(nu, Z); N = normales(Z, FX); ok = (N * NG[ti]).sum(1) > (.35 if lam > 1 else .5); w = fuerza * ok * (d < tope * 2) + (fuerza < .02) * 5. + 1e-4; meta = (q - Y) * (fuerza[:, None] > .02); D = factorized((lam * L + sp.diags(w)).tocsc()); De = np.c_[[D(w * meta[:, k]) for k in range(3)]].T; Z = Y + De
    d = trimesh.proximity.closest_point(nu, Z)[1]; print('tieso', lam, 'mm med %.2f p95 %.2f' % (np.median(d[fuerza > .9]) * 1e3, np.percentile(d[fuerza > .9], 95) * 1e3), 'sin pareja', (~ok & (fuerza > .5)).sum())
De = Z - Y; loc = np.zeros((n, 3))
for i in range(83): loc += WX[:, i:i + 1] * (De @ QB[i])      # Q^-1 · d
# donde el cuerpo nuevo se junta con las manos, los pies y el cuello, el cambio se reparte parejo
MD = sp.diags(1 / np.maximum(np.asarray(Ad.sum(1)).ravel(), 1)) @ Ad; loc *= suave(.0, .4, fuerza)[:, None]; borde = suave(1., .9, fuerza)[:, None]; borde[fuerza < 1e-3] = .5
for _ in range(60): loc += borde * .6 * (MD @ loc - loc)
for _ in range(3): loc = .5 * loc + .5 * (MD @ loc)
loc[(fuerza < 1e-3) & (alto > 1.585)] = 0
O = X + loc; print('cambio máx mm', np.linalg.norm(O - X, axis=1).max() * 1e3)
np.savez(SAL, cuerpo=O[inv[:nb]], cara=O[inv[nb:]], pose=Z[inv[:nb]], fuerza=fuerza[inv[:nb]]); trimesh.Trimesh(O, FX, process=False).export(SAL.replace('.npz', '.ply')); trimesh.Trimesh(X, FX, process=False).export(SAL.replace('.npz', '_antes.ply'))
