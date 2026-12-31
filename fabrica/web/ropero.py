# RLR · Ropero: prendas hechas a la medida del cuerpo del avatar, con código — Ricardo López Reyero
"""Cada prenda nace de la propia piel (separada unos milímetros, alisada como tela) o de una falda que cuelga de la cadera.
Coordenadas en metros, con el cuerpo de pie: x a los lados, y hacia arriba, z al frente. Hereda las amarras de la piel, así que sigue a la postura."""
import numpy as np
from scipy.spatial import cKDTree, ConvexHull
from scipy.sparse import csr_matrix, diags
from scipy.ndimage import gaussian_filter1d
from comun import a_el
_RLR = "Ricardo López Reyero"
suave = lambda a, b, t: (lambda q: q * q * (3 - 2 * q))(np.clip((np.asarray(t, float) - a) / (b - a), 0, 1))


def normales(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V); [np.add.at(N, F[:, k], n) for k in range(3)]; return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)


def vecinos(F, n):
    a = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); a = np.unique(np.vstack([a, a[:, ::-1]]), axis=0); A = csr_matrix((np.ones(len(a)), (a[:, 0], a[:, 1])), (n, n)); return diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A


def orillas(F):
    a = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); k = np.sort(a, 1); _, i, c = np.unique(k, axis=0, return_index=True, return_counts=True); return a[i[c == 1]]


class Piel:
    """Cuerpo y cuello cosidos en una sola superficie."""
    def __init__(s, jb, ab, B, jc, C):
        nb = [jb['nodes'][q]['name'] for q in jb['skins'][0]['joints']]; idx = {n: i for i, n in enumerate(nb)}; s.nombres = nb; inv = ab(jb['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); s.hueso = {n: np.linalg.inv(m)[:3, 3] for n, m in zip(nb, inv)}
        def pesos(p, mapa):
            J = np.hstack([p[f'JOINTS_{i}'] for i in range(3) if f'JOINTS_{i}' in p]).astype(int); W = np.hstack([p[f'WEIGHTS_{i}'] for i in range(3) if f'WEIGHTS_{i}' in p]).astype(float); W /= W.sum(1, keepdims=True) + 1e-12
            return csr_matrix((W.ravel(), (np.repeat(np.arange(len(J)), J.shape[1]), np.array(mapa)[J].ravel())), (len(J), len(nb))).toarray().astype('f4')
        nc = [jc['nodes'][q]['name'] for q in jc['skins'][0]['joints']]; V = np.vstack([B['POSITION'], C['POSITION']]).astype(float); W = np.vstack([pesos(B, range(len(nb))), pesos(C, [idx.get(n, idx['head']) for n in nc])]); F = np.vstack([B['I'].reshape(-1, 3), C['I'].reshape(-1, 3) + len(B['POSITION'])])
        par = cKDTree(V).query_pairs(3e-4, output_type='ndarray')
        from scipy.sparse.csgraph import connected_components
        _, g = connected_components(csr_matrix((np.ones(len(par)), (par[:, 0], par[:, 1])), (len(V), len(V))), directed=False); u, i = np.unique(g, return_index=True); F = g[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
        s.V, s.W, s.F = V[i], W[i], F; s.N = normales(s.V, F); s.kd = cKDTree(s.V)
        br = np.array([any(w in n for w in ('upperarm', 'lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky', 'wrist')) for n in nb]); s.br = br; s.brazo = s.W[:, br].sum(1); s.S, s.E = s.hueso['upperarm_l'], s.hueso['lowerarm_l']; s.pelvis = idx['pelvis']

    def manga(s, V):
        """Avance a lo largo del brazo, en metros desde el hombro."""
        P = V * [1, 1, 1]; P = np.c_[abs(P[:, 0]), P[:, 1:]]; e = (s.E - s.S) / np.linalg.norm(s.E - s.S); return (P - s.S) @ e

    def cuello(s, V, a, b, baja=.0, incl=.55, y0=1.445):
        """>0 fuera del escote redondo: cilindro ovalado alrededor del cuello, inclinado hacia el frente. a = medio ancho, b = medio fondo."""
        eje = np.array([0, np.cos(incl), np.sin(incl)]); fr = np.array([0, -np.sin(incl), np.cos(incl)]); q = V - [0, y0 - baja, .0]; d = np.hypot(V[:, 0] / a, (q @ fr) / b); return np.where(q @ eje > -.09, (d - 1) * min(a, b), .1)


def corta(V, F, W, f):
    """Recorta la malla justo por f = 0, para que el borde salga limpio."""
    s = f > 0; k = s[F].sum(1); ent = F[k == 3]; mix = F[(k == 1) | (k == 2)]; e = []; nv, nw = [], []
    if len(mix):
        a = np.vstack([mix[:, [0, 1]], mix[:, [1, 2]], mix[:, [2, 0]]]); m = s[a[:, 0]] != s[a[:, 1]]; q = np.unique(np.sort(a[m], 1), axis=0); t = f[q[:, 0]] / (f[q[:, 0]] - f[q[:, 1]]); t = np.clip(t, .02, .98)[:, None]; nv = V[q[:, 0]] * (1 - t) + V[q[:, 1]] * t; nw = W[q[:, 0]] * (1 - t) + W[q[:, 1]] * t; D = {tuple(x): i + len(V) for i, x in enumerate(q.tolist())}; c = lambda x, y: D[(x, y) if x < y else (y, x)]
        for T in mix.tolist():
            for _ in range(3):
                if s[T[0]] and not s[T[2]]: break
                T = T[1:] + T[:1]
            A, B, C = T
            if s[B]: x, y = c(B, C), c(C, A); e += [[A, B, x], [A, x, y]]
            else: e += [[A, c(A, B), c(C, A)]]
        V, W = np.vstack([V, nv]), np.vstack([W, nw]); ent = np.vstack([ent, np.array(e)])
    u, i = np.unique(ent, return_inverse=True); return V[u], i.reshape(-1, 3), W[u]


def parte(V, F, W):
    a = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); q, i = np.unique(np.sort(a, 1), axis=0, return_inverse=True); i = i.ravel() + len(V); n = len(F); x, y, z = i[:n], i[n:2 * n], i[2 * n:]
    return np.vstack([V, V[q].mean(1)]), np.vstack([np.c_[F[:, 0], x, z], np.c_[x, F[:, 1], y], np.c_[z, y, F[:, 2]], np.c_[x, y, z]]), np.vstack([W, W[q].mean(1)])


def alisa_orilla(V, F, veces=30):
    b = orillas(F); n = len(V); A = csr_matrix((np.ones(2 * len(b)), (np.r_[b[:, 0], b[:, 1]], np.r_[b[:, 1], b[:, 0]])), (n, n)); g = np.asarray(A.sum(1)).ravel(); k = g == 2; A = diags(1 / np.maximum(g, 1)) @ A
    for i in range(veces):
        for l in (.5, -.52): V[k] += l * ((A @ V)[k] - V[k])
    return k


def tela(piel, f, aire=.004, alisa=12, sub=1, grueso=.0022, puente=0):
    """Prenda pegada al cuerpo: piel recortada por f, separada 'aire' y alisada. puente = cuánto brinca los huecos (busto, espalda, glúteos)."""
    V, F, W = corta(piel.V, piel.F, piel.W, f)
    from scipy.sparse.csgraph import connected_components
    _, l = connected_components(csr_matrix((np.ones(len(F) * 2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (len(V), len(V))), directed=False); c = np.bincount(l); F = F[c[l[F[:, 0]]] > 150]; u, i = np.unique(F, return_inverse=True); V, W, F = V[u], W[u], i.reshape(-1, 3)
    alisa_orilla(V, F, 25)
    for _ in range(sub): V, F, W = parte(V, F, W)
    or_ = np.unique(orillas(F)); A = vecinos(F, len(V)); aire = aire(V) if callable(aire) else np.full(len(V), aire); fijo = np.zeros(len(V), bool); fijo[or_] = True; torso = 1 - suave(.02, .25, W[:, piel.br].sum(1))[:, None]
    def fuera(V, m):
        d, i = piel.kd.query(V, 4); w = 1 / (d + 1e-4); w /= w.sum(1, keepdims=True); p = (piel.V[i] * w[..., None]).sum(1); n = (piel.N[i] * w[..., None]).sum(1); n /= np.linalg.norm(n, axis=1, keepdims=True); h = ((V - p) * n).sum(1); return V + n * np.maximum(m - h, 0)[:, None]
    V = fuera(V + normales(V, F) * aire[:, None] * .6, aire)
    for v in range(alisa + puente * 6):
        L = A @ V - V
        if v < puente * 6: n = normales(V, F); L = n * np.maximum((L * n).sum(1), 0)[:, None] * 1.6 * torso * suave(a_el(1.38), a_el(1.33), V[:, 1:2]) + L * .3   # la tela se tensa: sólo rellena huecos
        L[fijo] = 0; V = V + .5 * L
        if v % 3 == 2: V = fuera(V, aire)
    V = fuera(V, aire * .9); alisa_orilla(V, F, 12); V = fuera(V, aire * .8); return remata(dict(V=V, F=F, W=W), grueso)


def remata(p, grueso=.0022):
    """Dobla la orilla hacia adentro para que la tela tenga cuerpo. UV = (distancia a la orilla, 0)."""
    V, F, W = p['V'], p['F'], p['W']; b = orillas(F); N = normales(V, F); u, i = np.unique(b, return_inverse=True); i = i.reshape(-1, 2); d = cKDTree(V[u]).query(V)[0]; n0 = len(V); A1 = V[u] - N[u] * grueso; Q = np.c_[b[:, 1], b[:, 0], n0 + i[:, 0]], np.c_[b[:, 1], n0 + i[:, 0], n0 + i[:, 1]]
    return dict(POSITION=np.vstack([V, A1]), NORMAL=np.vstack([N, N[u] * .3 + 0]), TEXCOORD_0=np.vstack([np.c_[d, np.zeros(n0)], np.zeros((len(u), 2))]), I=np.vstack([F, *Q]).ravel(), W=np.vstack([W, W[u]]))


class Cadera:
    """Contorno del cuerpo (sin brazos) a cada altura, como si lo rodeara una cinta."""
    def __init__(s, piel, n=288, zc=.015):
        k = piel.brazo < .25; V = piel.V[k]; s.n, s.zc = n, zc; s.t = np.linspace(0, 2 * np.pi, n, endpoint=False); s.y = np.arange(.0, 1.46, .01); R = []
        for y in s.y:
            q = V[abs(V[:, 1] - max(y, .02)) < .009][:, [0, 2]] - [0, zc]; h = q[ConvexHull(q).vertices]; e = np.roll(h, -1, 0) - h; D = np.c_[np.sin(s.t), np.cos(s.t)]; den = D[:, :1] * e[None, :, 1] - D[:, 1:] * e[None, :, 0]; r = (h[None, :, 0] * e[None, :, 1] - h[None, :, 1] * e[None, :, 0]) / np.where(abs(den) < 1e-12, 1e-12, den); r = np.where((r > 0), r, 9); m = ((r[..., None] * D[:, None] - h[None]) * e[None]).sum(2) / (e * e).sum(1)[None]; r = np.where((m > -1e-6) & (m < 1 + 1e-6), r, 9).min(1); R.append(r)
        s.R = gaussian_filter1d(gaussian_filter1d(np.array(R), 1.2, axis=0), 2, axis=1, mode='wrap')
    def radio(s, y): y = np.clip(np.asarray(y) / .01, 0, len(s.y) - 1.001); i = y.astype(int); f = (y - i)[:, None]; return s.R[i] * (1 - f) + s.R[i + 1] * f


def falda(piel, cad, arriba, abajo, vuelo, aire=.005, pliegues=None, filas=90, grueso=.0025, bajo=None):
    """Falda que cuelga: sigue la cadera y cae desde lo más ancho. vuelo(t) = metros extra, t de 0 arriba a 1 abajo. pliegues(theta, t) = relieve en metros."""
    t = np.linspace(0, 1, filas); y = arriba + (abajo - arriba) * t; r = cad.radio(y) + (aire(t)[:, None] if callable(aire) else aire); c = r.copy()
    for i in range(1, filas): c[i] = np.maximum(r[i], c[i - 1] * (1 - 0) - 0) if vuelo is not None and y[i] < .97 else r[i]
    base = c if vuelo is not None else r; ex = vuelo(t)[:, None] if vuelo is not None else 0; R = base + ex; R = np.maximum(R, r)
    if pliegues is not None: R = np.maximum(R + pliegues(cad.t[None], t[:, None]), r)
    for i in range(filas - 2, -1, -1):
        if y[i] < .95 and vuelo is not None and abajo < .1: R[i] = np.maximum(R[i], R[i + 1] - (y[i] - y[i + 1]) * .30)  # se abre poco a poco, sin escalón sobre los pies
    Y = np.repeat(y[:, None], cad.n, 1)
    if bajo is not None: Y = Y + bajo(cad.t)[None] * t[:, None] ** 2
    X = np.stack([np.sin(cad.t)[None] * R, Y, np.cos(cad.t)[None] * R + cad.zc], 2).reshape(-1, 3); a = np.arange(filas - 1)[:, None] * cad.n + np.arange(cad.n)[None]; b = np.arange(filas - 1)[:, None] * cad.n + (np.arange(cad.n)[None] + 1) % cad.n; F = np.vstack([np.c_[a.ravel(), a.ravel() + cad.n, b.ravel()], np.c_[b.ravel(), a.ravel() + cad.n, b.ravel() + cad.n]])
    W = np.zeros((len(X), len(piel.nombres)), 'f4'); W[:, piel.pelvis] = 1; return remata(dict(V=X, F=F, W=W), grueso)


def zapato(piel, lado, aire=.0035, suela=.008, tobillo=None, punta=.012, ancho=1., nz=64, nt=72):
    """Horma por rebanadas del pie: empeine (con boca abierta) y suela. tobillo(u) = altura de la boca a lo largo del pie, u de 0 talón a 1 punta."""
    k = (piel.V[:, 0] * lado > 0) & (piel.V[:, 1] < .15); V = piel.V[k]; f, b = piel.hueso['foot_l'].copy(), piel.hueso['ball_l'].copy(); f[0] *= lado; b[0] *= lado; e = (b - f) * [1, 0, 1]; e /= np.linalg.norm(e); l = np.array([e[2], 0, -e[0]]); Q = np.c_[(V - f) @ l, V[:, 1], (V - f) @ e]; z0, z1 = Q[Q[:, 1] < .06][:, 2].min() - aire, Q[:, 2].max() + punta; u = np.linspace(0, 1, nz) ** 1.0; t = np.linspace(0, 2 * np.pi, nt, endpoint=False); X = []
    D = np.c_[np.sin(t), np.cos(t)]; sec = []
    for w in u:
        z = z0 + (z1 - z0) * w; zz = np.clip(z, Q[Q[:, 1] < .06][:, 2].min() + .006, Q[:, 2].max() - .012); alto = (tobillo(w) if tobillo else .2) + .015; q = Q[(abs(Q[:, 2] - zz) < .007) & (Q[:, 1] < alto)][:, :2]; c = np.array([(q[:, 0].min() + q[:, 0].max()) / 2, .022]); h = q - c; s = (D @ h.T).max(1); sec.append(np.r_[c, s])
    sec = gaussian_filter1d(np.array(sec), 2.2, axis=0); C, s = sec[:, :2], sec[:, 2:]; s = gaussian_filter1d(s, 1.5, axis=1, mode='wrap') + aire
    red = np.sqrt(np.clip(1 - np.clip((u - .84) / .16, 0, 1) ** 2.4, 0, 1)) * np.sqrt(np.clip(1 - np.clip((.075 - u) / .075, 0, 1) ** 2.2, 0, 1)); red = np.maximum(red, .02)
    # del soporte (cinta) al contorno: punto = c + s·d + s'·d⊥
    ds = (np.roll(s, -1, 1) - np.roll(s, 1, 1)) / (2 * (t[1] - t[0])); P = s[..., None] * D[None] + ds[..., None] * np.c_[np.cos(t), -np.sin(t)][None]; P[..., 0] *= ancho * red[:, None]; P[..., 1] = np.where(P[..., 1] > 0, P[..., 1] * np.maximum(red[:, None], .35) , P[..., 1]); P += C[:, None]; P[..., 1] = np.maximum(P[..., 1], -.0005)
    T = f * [1, 0, 1] + P[..., :1] * l + P[..., 1:] * [0, 1, 0] + (z0 + (z1 - z0) * u)[:, None, None] * e; V = T.reshape(-1, 3); a = np.arange(nz - 1)[:, None] * nt + np.arange(nt)[None]; b_ = np.arange(nz - 1)[:, None] * nt + (np.arange(nt)[None] + 1) % nt; F = np.vstack([np.c_[a.ravel(), a.ravel() + nt, b_.ravel()], np.c_[b_.ravel(), a.ravel() + nt, b_.ravel() + nt]]); v = V[F]; n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); cen = V.mean(0)
    if ((v.mean(1) - cen) * n).sum() < 0: F = F[:, ::-1]
    ii = piel.pelvis; W = np.zeros((len(V), len(piel.nombres)), 'f4'); W[:, ii] = 1; al = np.array([tobillo(w) for w in u]); g = np.repeat(al, nt) - V[:, 1]; V2, F2, W2 = corta(V, F, W, g); alisa_orilla(V2, F2, 15); emp = remata(dict(V=V2, F=F2, W=W2), .002)
    # suela: contorno visto desde abajo, extruido
    w = np.abs(P[..., 0] - C[:, None, 0]).max(1); m = nz; bor = np.vstack([np.c_[C[:, 0] + w + .0012, u], np.c_[C[::-1, 0] - w[::-1] - .0012, u[::-1]]]); zz = z0 - .0012 + (z1 - z0 + .0024) * bor[:, 1]; O = f * [1, 0, 1] + bor[:, :1] * l + zz[:, None] * e; nb = len(O); alt = [0.004, 0.0, -suela + .0015, -suela]; enc = [0, 0, 0, .0015]; cc = O.mean(0); A = np.vstack([O + (cc - O) * (q / .05) + [0, y, 0] for y, q in zip(alt, enc)] + [cc[None] + [0, -suela, 0], cc[None] + [0, .004, 0]]); Fs = []
    for r in range(3): i = np.arange(nb); j = (i + 1) % nb; Fs += [np.c_[r * nb + i, r * nb + j, (r + 1) * nb + i], np.c_[r * nb + j, (r + 1) * nb + j, (r + 1) * nb + i]]
    i = np.arange(nb); j = (i + 1) % nb; Fs += [np.c_[3 * nb + i, 3 * nb + j, np.full(nb, 4 * nb)], np.c_[j, i, np.full(nb, 4 * nb + 1)]]; Fs = np.vstack(Fs); v = A[Fs]; n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    if ((v.mean(1) - A.mean(0)) * n).sum() < 0: Fs = Fs[:, ::-1]
    v = A[Fs].reshape(-1, 3); I = np.arange(len(v)); _, h = np.unique(np.c_[v.round(5), np.repeat((abs(normales(v, I.reshape(-1, 3))[::3][:, 1]) > .8), 3)], axis=0, return_inverse=True); h = h.ravel(); N = np.zeros((h.max() + 1, 3)); np.add.at(N, h, np.repeat(np.cross(v[1::3] - v[::3], v[2::3] - v[::3]), 3, 0)); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    W = np.zeros((len(v), len(piel.nombres)), 'f4'); W[:, ii] = 1; return emp, dict(POSITION=v, NORMAL=N[h], TEXCOORD_0=np.full((len(v), 2), .05), I=I, W=W)


def pega(*L):
    o, S = 0, {k: [] for k in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'W', 'I')}
    for p in L:
        for k in S: S[k].append(p[k] + o if k == 'I' else p[k])
        o += len(p['POSITION'])
    return {k: np.concatenate(v) for k, v in S.items()}


def lista(p):
    """Deja las amarras como las pide el GLB (12 huesos más fuertes)."""
    W = p.pop('W'); k = np.argsort(-W, 1)[:, :12]; v = np.take_along_axis(W, k, 1); v = v / v.sum(1, keepdims=True); p.update({f'JOINTS_{q}': k[:, q * 4:q * 4 + 4] for q in range(3)}); p.update({f'WEIGHTS_{q}': v[:, q * 4:q * 4 + 4] for q in range(3)}); return p
