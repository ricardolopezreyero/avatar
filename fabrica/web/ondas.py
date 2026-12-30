# RLR · Ondula, alarga y acomoda el pelo sobre un hombro — Ricardo López Reyero
import numpy as np
from scipy.sparse import csr_matrix
from scipy.ndimage import gaussian_filter
from scipy.sparse.csgraph import connected_components
_RLR = "Ricardo López Reyero"


def ondula(p, cad, largo=1.20, onda=.025, frente=True, semilla=3):
    """Cada mechón lleva su propia onda, más amplia hacia la punta; los del lado izquierdo de ella caen al frente del hombro."""
    V = p['POSITION'].astype(float); T = p['I'].reshape(-1, 3); _, c = np.unique(V.round(5), axis=0, return_inverse=True); c = c.ravel(); t = c[T]; n = c.max() + 1
    _, l = connected_components(csr_matrix((np.ones(2 * len(t)), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (n, n)), directed=False); l = l[c]; r_ = np.random.default_rng(semilla); k = l.max() + 1; an = np.arctan2(np.bincount(l, V[:, 0], k), np.bincount(l, V[:, 2] - .015, k))
    fase, amp, paso = (1.3 * np.sin(an * 3.) + .5 * np.sin(an * 7. + 1) + r_.uniform(-.22, .22, k))[l], r_.uniform(.8, 1.2, k)[l], np.full(len(V), .112)  # mechones vecinos se ondulan juntos
    q = np.clip((1.64 - V[:, 1]) / .22, 0, 1); q = q * q * (3 - 2 * q); y0 = V[:, 1].copy(); a = np.arctan2(V[:, 0], V[:, 2] + .01); ym0 = np.full(k, 9.); np.minimum.at(ym0, l, y0); al = np.where((ym0 < 1.52)[l] & (y0 < 1.56), ((1.56 - np.minimum(largo + .045, ym0)) / np.maximum(1.56 - ym0, .03))[l], 1); w = 2 * np.pi * (.08 + (1.56 - y0) * al) / paso + fase
    w0, q_ = w, q
    rad = np.c_[np.sin(a), np.zeros(len(a)), np.cos(a)]; lat = np.c_[np.cos(a), np.zeros(len(a)), -np.sin(a)]; V += (rad * np.cos(w)[:, None] * .55 + lat * np.sin(w)[:, None]) * (onda * amp * q)[:, None]
    ym = np.full(k, 9.); np.minimum.at(ym, l, y0); meta = np.minimum(largo + r_.uniform(0, .09, k), ym); baja = (ym < 1.52)[l] & (y0 < 1.56); f = ((1.56 - meta) / np.maximum(1.56 - ym, .03))[l]; V[baja, 1] = 1.56 - (1.56 - V[baja, 1]) * f[baja]  # cada mechón llega hasta el pecho
    # al llegar al hombro se acomoda por delante o por detrás, y desde ahí cuelga por fuera del cuerpo
    z0 = .015; x, z = V[:, 0], V[:, 2] - z0; a, r = np.arctan2(x, z), np.hypot(x, z); s = np.sign(a); g = np.abs(a); w = np.clip((1.525 - V[:, 1]) / .085, 0, 1); w = w * w * (3 - 2 * w)
    cen = np.zeros(k); m = np.bincount(l, minlength=k); cen = np.bincount(l, g, k) / np.maximum(m, 1); fr = (cen < 1.62)[l]; g2 = np.where(fr, .26 + g * .36, np.pi - (np.pi - g) * .80); g = g * (1 - w) + g2 * w; a = g * s
    ys = cad.y; R = cad.R.copy(); R[ys > 1.44] = 0; R = np.maximum.accumulate(R[::-1], axis=0)[::-1]; suelo = gaussian_filter(R, (2.5, 4), mode=('nearest', 'wrap')); i = np.clip(V[:, 1] / .01, 0, len(ys) - 1.001); j = (a % (2 * np.pi)) / (2 * np.pi) * cad.n; i0, j0 = i.astype(int), j.astype(int); fi, fj = i - i0, j - j0; q = lambda u, v: suelo[np.minimum(u, len(ys) - 1), v % cad.n]
    pared = (q(i0, j0) * (1 - fj) + q(i0, j0 + 1) * fj) * (1 - fi) + (q(i0 + 1, j0) * (1 - fj) + q(i0 + 1, j0 + 1) * fj) * fi; pared = pared + .010 + r_.uniform(0, .010, k)[l] + onda * .5 * amp * q_ * np.cos(w0); u = np.clip((1.50 - V[:, 1]) / .05, 0, 1); r = np.where(r < pared, r + (pared - r) * u, r)
    V[:, 0] = np.sin(a) * r; V[:, 2] = np.cos(a) * r + z0
    # luz del pelo: dirección de cada hebra y normal, recalculadas con la forma nueva
    U = p['TEXCOORD_0'].astype(float); A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; ua, ub = U[T[:, 1]] - U[T[:, 0]], U[T[:, 2]] - U[T[:, 0]]; d = ua[:, 0] * ub[:, 1] - ub[:, 0] * ua[:, 1]; d = np.where(np.abs(d) < 1e-12, 1e-12, d)[:, None]
    tg = ((B - A) * ub[:, 1:] - (C - A) * ua[:, 1:]) / d; tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9; TT = np.zeros((n, 3)); [np.add.at(TT, t[:, e], tg) for e in range(3)]; TT = TT[c]
    N = p['NORMAL'][:, :3].astype(float); af = np.c_[np.sin(a), np.full(len(a), .12), np.cos(a)]; N = N * (1 - w[:, None]) + (af * .75 + N * .25) * w[:, None]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; TT -= N * (TT * N).sum(1, keepdims=True); L = np.linalg.norm(TT, axis=1, keepdims=True); lado = np.c_[N[:, 2], np.zeros(len(N)), -N[:, 0]]; TT = np.where(L > 1e-3, TT / np.maximum(L, 1e-9), lado / (np.linalg.norm(lado, axis=1, keepdims=True) + 1e-9))
    p['NORMAL'] = N; p['TANGENT'] = np.c_[TT, p['TANGENT'][:, 3:]]; p['POSITION'] = V; return p
