# RLR · Peina a la V4 hebra por hebra: raya, ondas y un lado recogido — Ricardo López Reyero
"""python3 peina.py PIEZAS SALIDA.npz [FICHA.json]   Guías (mechones) y hebras, en metros, en el espacio de la cabeza."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import lee
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt, binary_fill_holes, binary_closing, gaussian_filter, map_coordinates
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
_RLR = "Ricardo López Reyero"
suave = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); uni = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
PASO, O = .0025, np.array([-.30, 1.10, -.22]); DIM = (241, 273, 177)


def siembra(V, T, n, r):
    """n puntos al azar repartidos por área."""
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; a = np.linalg.norm(np.cross(B - A, C - A), axis=1); k = r.choice(len(T), n, p=a / a.sum()); u, v = r.random((2, n)); m = u + v > 1; u[m], v[m] = 1 - u[m], 1 - v[m]
    return A[k] + (B - A)[k] * u[:, None] + (C - A)[k] * v[:, None], k


class Bulto:
    """Distancia con signo a cabeza y torso (positiva por fuera)."""
    def __init__(s, mallas, r):
        oc = np.zeros(DIM, bool)
        for V, T in mallas:
            p, _ = siembra(V, T, 1500000, r); i = np.round((p - O) / PASO).astype(int); i = i[((i >= 0) & (i < DIM)).all(1)]; oc[tuple(i.T)] = True
        oc = np.pad(binary_closing(np.pad(oc, 4), iterations=3)[4:-4, 4:-4, 4:-4], ((0, 0), (1, 0), (0, 0)), constant_values=True); oc = binary_fill_holes(oc)
        for k in range(oc.shape[1]): oc[:, k] = binary_fill_holes(oc[:, k])
        oc = oc[:, 1:]; s.d = gaussian_filter((distance_transform_edt(~oc) - distance_transform_edt(oc)) * PASO, 1.2); s.g = np.stack(np.gradient(s.d, PASO))
    def _en(s, c, p): return map_coordinates(c, ((p.reshape(-1, 3) - O) / PASO).T, order=1, mode='nearest').reshape(p.shape[:-1])
    def dist(s, p): return s._en(s.d, p)
    def normal(s, p): return uni(np.stack([s._en(g, p) for g in s.g], -1))
    def saca(s, p, aire, vueltas=2):
        for _ in range(vueltas): d = s.dist(p); p = p + s.normal(p) * np.maximum(aire - d, 0)[..., None]
        return p


def cuero(D):
    """Triángulos de la cabeza donde nace pelo, según el peinado que traía."""
    C = lee(D + '/cara.glb')[1][0]; V = C['POSITION'].astype(float); T = C['I'].reshape(-1, 3); v = C['TEXCOORD_0']; a0 = lee(D + '/cara_pelo.glb')[1][0] if os.path.exists(D + '/cara_pelo.glb') else C; raiz = []
    for n in ('pelo0', 'pelo1'):
        p = lee(f'{D}/{n}.glb')[1][0]; P = p['POSITION'].astype(float); t = p['I'].reshape(-1, 3); _, c = np.unique(P.round(5), axis=0, return_inverse=True); c = c.ravel(); u = c[t]; m = c.max() + 1
        l = connected_components(csr_matrix((np.ones(2 * len(u)), (np.r_[u[:, 0], u[:, 1]], np.r_[u[:, 1], u[:, 2]])), (m, m)), directed=False)[1][c]; k = l.max() + 1; w = p['TEXCOORD_0'][:, 1]; v0 = np.full(k, 9.); np.minimum.at(v0, l, w); raiz.append(P[w < v0[l] + .004])
    raiz = np.concatenate(raiz); A = a0['POSITION'].astype(float); d, i = cKDTree(A).query(raiz); i = i[d < .012]; j = cKDTree(v).query(a0['TEXCOORD_0'][i])[1]
    d, _ = cKDTree(V[j]).query(V); y, z = V[:, 1], V[:, 2]; ok = ((d < .0075) & (y > 1.555) & ~((z > .045) & (y < 1.668))) | ((y > 1.632) & (z < -.03)) | ((y > 1.69) & (z < .045)); ok &= np.linalg.norm(V - [0, 1.66, 0], axis=1) > .06
    e = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); _, c = np.unique(V.round(5), axis=0, return_inverse=True); c = c.ravel(); m = c.max() + 1; A = csr_matrix((np.ones(2 * len(e)), (np.r_[c[e[:, 0]], c[e[:, 1]]], np.r_[c[e[:, 1]], c[e[:, 0]]])), (m, m)); g = np.maximum(np.asarray(A.sum(1)).ravel(), 1); f = np.zeros(m); np.maximum.at(f, c, ok.astype(float)); f0 = f
    for _ in range(5): f = .5 * f + .5 * (A @ f) / g
    return V, T, T[(f0[c][T] > 0).any(1)], f[c]


RAYA = lambda z: .010 + .06 * (.02 - np.clip(z, -.05, .09)) * .25


def peina(D, nh=70000, ng=2600, npt=44, semilla=11, espejo=False, onda=1., largo_mas=0., volumen=1., rizo=.110):
    """espejo: la raya del otro lado · onda: qué tan marcada · rizo: metros entre onda y onda · largo_mas: metros más corto (+) o más largo (-) · volumen: aire entre pelo y cabeza."""
    r = np.random.default_rng(semilla); V, T, S, borde = cuero(D); B = lee(D + '/cuerpo.glb')[1][0]; bv, bt = B['POSITION'].astype(float), B['I'].reshape(-1, 3)
    if espejo: V, T, S, bv, bt = V * [-1, 1, 1], T[:, ::-1], S[:, ::-1], bv * [-1, 1, 1], bt[:, ::-1]
    bul = Bulto([(V, T), (bv, bt)], r)
    X, kt = siembra(V, S, (nh + ng * 8) * 2, r); q = V[S[kt]]; b = 1 / (np.linalg.norm(q - X[:, None], axis=2) + 1e-5); fb = (borde[S[kt]] * b).sum(1) / b.sum(1); X = X[fb > .46 + r.uniform(-.10, .10, len(X))][:nh + ng * 8]; assert len(X) == nh + ng * 8; G = X[nh:]; X = X[:nh]; q = [0]; d = np.full(len(G), 9.)  # guías bien repartidas
    for _ in range(ng - 1): d = np.minimum(d, ((G - G[q[-1]]) ** 2).sum(1)); q.append(int(d.argmax()))
    G = G[q]; raya = RAYA(G[:, 2]); lado = np.where(G[:, 0] > raya, 1., -1.); abre = suave(-.062, -.02, G[:, 2]); arriba = suave(1.60, 1.735, G[:, 1]); az = np.degrees(np.arctan2(G[:, 0] - .0, G[:, 2] + .005))  # 0 = cara, ±180 = nuca
    frente = suave(105, 55, abs(az)); capa = np.clip(.15 + .75 * arriba + r.uniform(-.12, .12, ng), 0, 1); aire = (.003 + .015 * capa) * volumen; suelto = lado < 0
    delante = np.where(suelto, (az > -128) & (az < 60), abs(az) < 0)  # el lado de la onda cae al frente; el otro queda atrás de la oreja
    largo = np.where(delante, 1.30, 1.27) + .045 * r.beta(1.3, 2.2, ng) + .05 * frente * r.random(ng) + largo_mas; h = .007; n = 95; P = np.zeros((n, ng, 3)); P[0] = G; N0 = bul.normal(G); dr = uni(N0 * .55 + np.c_[lado * .7 * abre, np.zeros(ng), -.55 * frente - .5 * (1 - abre)]); z0 = G[:, 2]
    for i in range(1, n):
        p = P[i - 1]; N = bul.normal(p); y = p[:, 1]; libre = suave(1.62, 1.55, y)
        cam = np.c_[lado * 1.0 * suave(1.66, 1.74, y) * abre, -1.05 * np.ones(ng), -(frente * np.where(suelto, .55, 1.15)) * suave(1.56, 1.70, y) - .9 * (1 - abre) * suave(1.69, 1.745, y)]
        recoge = (~suelto) & (y < 1.70) & (p[:, 2] > -.045); cam[:, 2] -= np.where(recoge, 1.1 * suave(1.70, 1.655, y), 0)  # pasa por encima de la oreja hacia atrás
        meta = np.where(delante[:, None], np.c_[-.088 + .034 * np.sin(z0 * 60), y, .070 + .018 * np.cos(z0 * 45)], np.c_[np.clip(G[:, 0] * 1.05, -.09, .085), y, np.full(ng, -.085)]); cam += (meta - p) * np.array([7., 0, 7.]) * (libre * suave(1.60, 1.50, y))[:, None]
        cam -= N * np.minimum((cam * N).sum(1), 0)[:, None] * (bul.dist(p) < .03)[:, None]; dr = uni(dr * .62 + uni(cam) * .38); s = i * h
        q = p + dr * h; a = aire * suave(0, .035, s) + .004 * libre + .003 * suave(1.52, 1.46, y); q = bul.saca(q, a, 1)
        dd = bul.dist(q); lejos = np.maximum(dd - (aire + .010), 0) * suave(1.60, 1.68, q[:, 1]); q = q - bul.normal(q) * (lejos * .5)[:, None]; P[i] = p + uni(q - p) * h
    # corta a su largo y reparte puntos parejos
    y = P[:, :, 1]; fin = np.where((y < largo).any(0), (y < largo).argmax(0), n - 1).astype(float); fin = np.minimum(fin, (fin * 1.)); t = np.linspace(0, 1, npt)[:, None] * fin; i = np.minimum(t.astype(int), n - 2); f = (t - i)[..., None]; j = np.arange(ng); L = P[i, j] * (1 - f) + P[i + 1, j] * f; arco = t * h
    K = np.array([.25, .5, .25])
    for _ in range(3): L[1:-1] = K[0] * L[:-2] + K[1] * L[1:-1] + K[2] * L[2:]
    # marco que acompaña a cada guía
    Tg = uni(np.gradient(L, axis=0)); N = np.zeros_like(L); m = N0
    for i in range(npt): m = uni(m - Tg[i] * (m * Tg[i]).sum(1, keepdims=True)); N[i] = m
    fuera = bul.normal(L); fuera = uni(fuera - Tg * (fuera * Tg).sum(-1, keepdims=True)); Bi = np.cross(Tg, fuera)
    # ondas: los mechones vecinos se ondulan juntos, más amplias hacia la punta
    centros = L[npt // 2]; cs = [0]; d = np.full(ng, 9.)
    for _ in range(46): d = np.minimum(d, ((centros - centros[cs[-1]]) ** 2).sum(1)); cs.append(int(d.argmax()))
    me = cKDTree(centros[cs]).query(centros + r.normal(0, .004, centros.shape))[1]; fa = r.uniform(-.9, .9, len(cs))[me] + r.normal(0, .22, ng) + centros[:, 0] * 14; am = r.uniform(.75, 1.25, len(cs))[me] * r.uniform(.85, 1.15, ng); lam = r.uniform(.89, 1.11, len(cs))[me] * rizo
    q = suave(1.655, 1.47, L[:, :, 1]); w = 2 * np.pi * (1.66 - L[:, :, 1]) / lam + fa; A = .0135 * onda * am * q * np.where(suelto, 1, .7); L = L + Bi * (np.sin(w) * A)[..., None] + fuera * ((np.cos(w) * .55 + .45) * A)[..., None]
    c = L[:, :, :]; cen = np.stack([[np.bincount(me, c[i, :, e], len(cs)) / np.bincount(me, minlength=len(cs)) for e in range(3)] for i in range(npt)]).transpose(0, 2, 1); L += (cen[:, me] - L) * (.38 * suave(.55, 1., np.linspace(0, 1, npt))[:, None, None])  # puntas juntas
    L = bul.saca(L, .0025 + .5 * aire * suave(0, .03, arco) + .003 * suave(1.52, 1.46, L[:, :, 1])); Tg = uni(np.gradient(L, axis=0)); fuera = uni(fuera - Tg * (fuera * Tg).sum(-1, keepdims=True)); Bi = np.cross(Tg, fuera)
    # cara despejada: la guía que cruza la cara toma la caída de la vecina que no la cruza
    tapa = ((L[:, :, 2] > .045) & (abs(L[:, :, 0]) < .066) & (L[:, :, 1] > 1.50) & (L[:, :, 1] < 1.68)).any(0)
    if tapa.any():
        bien = np.flatnonzero(~tapa); mal = np.flatnonzero(tapa); v = bien[cKDTree(np.c_[G, lado * .05][bien]).query(np.c_[G, lado * .05][mal])[1]]; L[:, mal] = L[:, v] + (G[mal] - G[v]) * (1 - suave(0, .5, np.linspace(0, 1, npt)))[:, None, None]; Tg[:, mal], fuera[:, mal], Bi[:, mal] = Tg[:, v], fuera[:, v], Bi[:, v]; print('guías que tapaban la cara:', len(mal))
    # hebras: cada una sigue a su guía y se junta hacia la punta
    kd = cKDTree(np.c_[G, lado * .05 * abre]); lh = np.where(X[:, 0] > RAYA(X[:, 2]), 1., -1.) * suave(-.062, -.02, X[:, 2]); k = kd.query(np.c_[X, lh * .05], 3)[1][np.arange(nh), r.choice(3, nh, p=[.72, .2, .08])]; de = X - G[k]
    marco = lambda i: np.stack([Tg[i][k], fuera[i][k], Bi[i][k]], 1); loc = np.einsum('nij,nj->ni', marco(0), de); s = np.linspace(0, 1, npt); H = np.zeros((npt, nh, 3), 'f4'); fu = r.normal(0, 1, (nh, 2)); fz = r.uniform(0, 6.28, (nh, 3)); vu = (r.random(nh) < .035) * r.uniform(1, 5, nh); re = r.uniform(.80, 1., nh)
    for i in range(npt):
        a = suave(0, .22, s[i]); e = s[i]; an = (1 - a) + a * (.95 - .72 * e ** 1.6); l2 = np.c_[loc[:, 0] * (1 - a), loc[:, 1] * an * .8 + fu[:, 0] * .0011 * a, loc[:, 2] * an + fu[:, 1] * .0022 * a * (1 - .5 * e)]
        fr = .00055 * a * (1 + vu * 1.6); l2[:, 1] += np.sin(e * 23 + fz[:, 0]) * fr + vu * .0013 * a * e; l2[:, 2] += np.sin(e * 17 + fz[:, 1]) * fr + np.sin(e * 6 + fz[:, 2]) * .0016 * a; H[i] = L[i][k] + np.einsum('nij,ni->nj', marco(i), l2)
    H = bul.saca(H.astype(float), .0008 + .0016 * suave(0, .1, s)[:, None], 2); H[0] = X - bul.normal(X) * .0008; t = s[:, None] * re * (npt - 1); i = np.minimum(t.astype(int), npt - 2); f = (t - i)[..., None]; j = np.arange(nh); H = H[i, j] * (1 - f) + H[i + 1, j] * f
    if espejo: H, L, fuera = (q * [-1., 1, 1] for q in (H, L, fuera))
    return dict(hebras=H.transpose(1, 0, 2).astype('f4'), guias=L.transpose(1, 0, 2).astype('f4'), fuera=fuera.transpose(1, 0, 2).astype('f4'), arriba=arriba.astype('f4'), de=k.astype('i4'), capa=capa.astype('f4'), mecha=me.astype('i4'), suelto=suelto)


if __name__ == '__main__':
    import json; F = json.load(open(sys.argv[3])).get('peinado', {}) if len(sys.argv) > 3 else {}; R = peina(sys.argv[1], **{'nh': 2000, **F}); np.savez(sys.argv[2], **R); H = R['hebras']; print('hebras', H.shape, 'caja', H.min((0, 1)).round(3), H.max((0, 1)).round(3), 'raíces', H[:, 0].min(0).round(3), H[:, 0].max(0).round(3), 'nan', np.isnan(H).sum())
