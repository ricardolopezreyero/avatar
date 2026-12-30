# RLR · Aplica el moldeado de la cara a todas sus piezas (piel, ojos, pestañas, cejas) — Ricardo López Reyero
import numpy as np
from scipy.interpolate import RBFInterpolator
def campo(z):
    """Interpola los movimientos medidos; nuca, orejas, cuello y cráneo quedan quietos."""
    X, M = z['X'], z['MV'].copy(); u, i = np.unique(X.round(4), axis=0, return_index=True); X, M = X[i], M[i]
    fijo = np.array([[s * .078, y, zz] for s in (-1, 1) for y in (1.72, 1.66, 1.62, 1.58) for zz in (-.01, -.05)] + [[s * .055, 1.50, zz] for s in (-1, 1) for zz in (.05, 0, -.05)] + [[0, 1.50, .06], [0, 1.47, .07], [0, 1.755, 0], [0, 1.74, .05], [0, 1.68, -.1], [0, 1.60, -.1], [s_ := .05, 1.735, .03], [-.05, 1.735, .03], [.035, 1.53, .05], [-.035, 1.53, .05]])
    return RBFInterpolator(np.vstack([X, fijo]), np.vstack([M, np.zeros_like(fijo)]), kernel='thin_plate_spline', smoothing=2e-6, neighbors=None)
def cae(V):
    """Peso: todo en la cara, nada en la nuca ni en el cuello."""
    s = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    return (s((V[:, 2] + .01) / .045) * s((V[:, 1] - 1.505) / .03) * s((1.745 - V[:, 1]) / .03))[:, None]
def normales(V, I):
    _, c = np.unique(np.round(V, 5), axis=0, return_inverse=True); c = c.ravel(); F = I.reshape(-1, 3); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros((c.max() + 1, 3)); [np.add.at(N, c[F[:, k]], n) for k in range(3)]; N = N[c]; return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
def aplica(C, cejas, z, fuerza=1.):
    f = campo(z)
    for n, p in enumerate(C):
        V = p['POSITION'].astype(float); D = f(V) * cae(V) * fuerza
        if n in (3, 4): D[:] = D.mean(0) * [1, 1, 0]                       # el ojo se mueve entero, sigue redondo
        if n in (1, 2): D *= .35                                            # dientes y saliva casi quietos
        if n in (0, 5, 7, 8):
            q = p['NORMAL'][:, :3] + normales(V + D, p['I']) - normales(V, p['I']); p['NORMAL'][:, :3] = q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-9)
        p['POSITION'] = V + D
    for p in cejas: V = p['POSITION'].astype(float); p['POSITION'] = V + f(V) * cae(V) * fuerza
