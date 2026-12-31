# RLR · Amolda la cara que hace los 52 gestos a la cara aprobada de H1, sin cambiar su orden de puntos — Ricardo López Reyero
"""python3 amolda_cara.py UE amolda.npz PERSONA(base.f32) SALIDA.npz   (usa face_landmarker.task para encontrar ojos, nariz y boca en las dos)"""
_RLR = "Ricardo López Reyero"
import os, sys, json, numpy as np, scipy.sparse as sp, trimesh, mediapipe as mp
from PIL import Image
from scipy.sparse.linalg import factorized
from scipy.spatial import cKDTree
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + '/../../web']; from glb import lee; from gnm import a, mj
UE, AM, PER, SAL = sys.argv[1:5]; suave = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
C = lee(UE + '/cara.glb')[1]; crudo = [c['POSITION'].astype(float) for c in C]; V0 = np.load(AM)['cara'].astype(float); F0 = C[0]['I'].reshape(-1, 3).astype(int)
nb = 37105; G = np.fromfile(PER, 'f4').reshape(-1, 3)[:nb].astype(float); tri = lambda n: a('rGeo')[a(n)].reshape(-1, 3).astype(int); FP, FO = tri('idx_skinHead'), np.vstack([tri('idx_eyeInL'), tri('idx_eyeInR')])
from mediapipe.tasks.python import vision, BaseOptions
det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='face_landmarker.task'), num_faces=1, min_face_detection_confidence=.1, min_face_presence_confidence=.1))
def mira(piel, fp, ojos, n):
    """Foto en gris de frente y, de cada punto encontrado, dónde queda en la malla."""
    P = np.vstack([piel, *[o for o, _ in ojos]]); F = [fp]; k = len(piel); quien = [np.zeros(len(fp), int)]
    for o, f in ojos: F.append(f + k); k += len(o); quien.append(np.ones(len(f), int))
    F = np.vstack(F); quien = np.concatenate(quien); m = trimesh.Trimesh(P, F, process=False); r = trimesh.ray.ray_pyembree.RayMeshIntersector(m); ce = [(o[np.unique(f)].min(0) + o[np.unique(f)].max(0)) / 2 for o, f in ojos]; cy = np.mean([c[1] for c in ce]) - .02; N = 900; L = .30; x, y = np.meshgrid((np.arange(N) + .5) / N * L - L / 2, cy + L / 2 - (np.arange(N) + .5) / N * L); og = np.c_[x.ravel(), y.ravel(), np.full(N * N, .5)]; t, i, loc = r.intersects_id(og, np.tile([0, 0, -1.], (N * N, 1)), multiple_hits=False, return_locations=True)
    nn = m.face_normals[t]; vn = m.vertex_normals; bc = trimesh.triangles.points_to_barycentric(m.triangles[t], loc); nn = np.einsum('ij,ijk->ik', bc, vn[F[t]]); luz = np.clip(nn @ np.array([.35, .45, .82]), 0, 1) * .75 + .25; col = np.tile([205, 160, 135.], (len(t), 1)) * luz[:, None]; e = quien[t] == 1
    for c in ce:
        d = np.hypot(loc[:, 0] - c[0], loc[:, 1] - c[1]); col[e & (d < .02)] = [225, 220, 215]; col[e & (d < .0062)] = [70, 50, 35]; col[e & (d < .0025)] = [10, 10, 10]
    im = np.full((N * N, 3), 60.); im[i] = col; im = im.reshape(N, N, 3).clip(0, 255).astype('u1').copy(); Image.fromarray(im).save(n); R = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=im)).face_landmarks; assert R, 'no vio la cara en ' + n
    q = np.array([[p.x * N, p.y * N] for p in R[0]]); T = np.full(N * N, -1); T[i] = np.arange(len(t)); xi = np.clip(q.astype(int), 0, N - 1); h = T[xi[:, 1] * N + xi[:, 0]]; ok = (h >= 0); ok &= quien[t[h]] == 0; return q, ok, loc[h], F[t[h]], nn[h, 2]
Vg = np.vstack([G]); qa, oa, la, fa, za = mira(G, FP, [(G, tri('idx_eyeInL')), (G, tri('idx_eyeInR'))], 'cara_g.png'); qb, ob, lb, fb, zb = mira(V0, F0, [(crudo[3], C[3]['I'].reshape(-1, 3).astype(int)), (crudo[4], C[4]['I'].reshape(-1, 3).astype(int))], 'cara_m.png')
ok = oa & ob & (za > .35) & (zb > .35); print('puntos de la cara en las dos', ok.sum())
co = lambda i: (crudo[i].min(0) + crudo[i].max(0)) / 2; eg = np.array([e[:3] for e in mj['eyes']]); ig = [np.unique(tri('idx_eyeInL')), np.unique(tri('idx_eyeInR'))]; eg = np.array([(G[k].min(0) + G[k].max(0)) / 2 for k in ig]); em = np.array([co(3), co(4)]); eg = eg[np.argsort(-eg[:, 0])]; orden = np.argsort(-em[:, 0]); em = em[orden]
t = np.r_[-G[FP].reshape(-1, 3)[:, 0].mean() * 0, (lb[ok] - la[ok]).mean(0)[1:]]; print('mueve la cabeza nueva', t.round(4), 'ojos nueva', (eg + t).round(4).tolist(), 'ojos antes', em.round(4).tolist()); G = G + t; la = la + t
par = cKDTree(crudo[0]).query_pairs(1e-5, output_type='ndarray'); _, inv = sp.csgraph.connected_components(sp.csr_matrix((np.ones(len(par)), (par[:, 0], par[:, 1])), (len(V0), len(V0))), directed=False); _, i0 = np.unique(inv, return_index=True); X = V0[i0]; FX = inv[F0]; FX = FX[(FX[:, 0] != FX[:, 1]) & (FX[:, 1] != FX[:, 2]) & (FX[:, 0] != FX[:, 2])]; n = len(X)
E = np.unique(np.sort(np.vstack([FX[:, [0, 1]], FX[:, [1, 2]], FX[:, [2, 0]]]), 1), axis=0); Ad = sp.csr_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)); L = sp.diags(np.asarray(Ad.sum(1)).ravel()) - Ad
def normales(P, F): N = np.zeros_like(P); q = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); [np.add.at(N, F[:, k], q) for k in range(3)]; return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
# sólo la piel de afuera busca pareja: la bolsa de la boca, el hueco del ojo y adentro de la oreja la siguen
reg = np.array(a('region')); fuera_g = (reg[:, 2] < 40) & (reg[:, 3] < 40); FE = FP[fuera_g[FP].all(1)]; nu = trimesh.Trimesh(G, FE, process=False); NG = nu.face_normals
lib = trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(X, FX, process=False)); N0 = normales(X, FX); cen = np.array([0, 1.69, .0]); fu = ~lib.intersects_any(X + N0 * 1e-4, N0) ; fu |= (N0[:, 2] > .2) & ~lib.intersects_any(X + N0 * 1e-4, np.tile([0, 0, 1.], (n, 1))); fuerza = suave(1.545, 1.60, X[:, 1]) * fu; print('piel de afuera', fu.mean().round(2))
kv = inv[fb[ok]]; bb = trimesh.triangles.points_to_barycentric(X[kv], np.where(np.isfinite(lb[ok]), lb[ok], 0)); S = sp.csr_matrix((bb.ravel(), (np.repeat(np.arange(len(kv)), 3), kv.ravel())), (len(kv), n)); dl = la[ok] - S @ X; fijo = (X[:, 1] < 1.535) * 50.
Z = X.copy()
for lam, tope, pl in ((40, .05, 30), (20, .04, 30), (8, .03, 20), (3, .02, 12), (1, .012, 6), (.35, .008, 3), (.12, .006, 1.5), (.05, .004, 1.)):
    q, d, ti = trimesh.proximity.closest_point(nu, Z); N = normales(Z, FX); oj = (N * NG[ti]).sum(1) > .55; w = fuerza * oj * (d < tope); M = (lam * L + sp.diags(w + fijo + 1e-5) + pl * S.T @ S).tocsc(); D = factorized(M); Z = X + np.c_[[D(w * (q - X)[:, k] + pl * (S.T @ dl[:, k])) for k in range(3)]].T
    d = trimesh.proximity.closest_point(nu, Z)[1]; print('tieso', lam, 'mm med %.2f p95 %.2f' % (np.median(d[fuerza > .9]) * 1e3, np.percentile(d[fuerza > .9], 95) * 1e3), 'puntos cara %.2f' % (np.linalg.norm(S @ Z - la[ok], axis=1).mean() * 1e3))
sal = {'0': Z[inv]}; De = Z - X; kd = cKDTree(crudo[0]); D0 = (Z[inv] - crudo[0])
for i in range(1, 9):
    if i in (3, 4): k = list(orden).index(i - 3); s = 1.0; sal[str(i)] = (crudo[i] - em[k]) * s + eg[k] + t; print('ojo', i, 'mueve mm', ((eg[k] + t - em[k]) * 1e3).round(1)); continue
    if i == 1: m = np.linalg.norm(crudo[0] - np.r_[0, crudo[1].mean(0)[1:]], axis=1); lab = np.array([0, 11, 12, 13, 14, 15, 16, 17, 61, 291]); sal['1'] = crudo[1] + (la[lab] - lb[lab])[np.isfinite(la[lab]).all(1)].mean(0) * [0, 1, 1]; continue
    dq, q = kd.query(crudo[i], 12); w = 1 / (dq + 5e-4) ** 2; w /= w.sum(1, keepdims=True); sal[str(i)] = crudo[i] + (D0[q] * w[..., None]).sum(1)
np.savez(SAL, t=t, **{'c' + k: v for k, v in sal.items()}); trimesh.Trimesh(Z, FX, process=False).export('amolda_cara.ply'); nu.export('cara_g.ply')
