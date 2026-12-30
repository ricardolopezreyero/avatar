# RLR · Moldea la cara del avatar a la persona digital de referencia, con puntos medidos — Ricardo López Reyero
"""python3 ajusta_cara.py PIEZAS CARPETA_MEDIDAS SALIDA.npz : pasa los puntos del molde a 3D, los alinea con cada foto y calcula cuánto mover cada uno."""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/avatar/fabrica/web')
from glb import lee
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
PZ, D, SAL = sys.argv[1:4]
MOL = sys.argv[4] if len(sys.argv) > 4 else 'molde'
C = lee(PZ + '/cara.glb')[1]; V, F = C[0]['POSITION'].astype(float), C[0]['I'].reshape(-1, 3)
if len(sys.argv) > 5: V = np.load(sys.argv[5])['piel']
VP = np.array(json.load(open(f'{D}/{MOL}.json'))).reshape(4, 4).T; W, H = 700, 800
h = np.c_[V, np.ones(len(V))] @ VP.T; S = np.c_[(h[:, 0] / h[:, 3] * .5 + .5) * W, (.5 - h[:, 1] / h[:, 3] * .5) * H]; Z = h[:, 2] / h[:, 3]
L = np.load(f'{D}/{MOL}.npy')[:468, :2]
# cada punto medido → lugar exacto en la piel (triángulo más cercano a la cámara)
A, B, Q = S[F[:, 0]], S[F[:, 1]], S[F[:, 2]]; d = (B[:, 0] - A[:, 0]) * (Q[:, 1] - A[:, 1]) - (Q[:, 0] - A[:, 0]) * (B[:, 1] - A[:, 1]); X = np.full((468, 3), np.nan)
for i, p in enumerate(L):
    w1 = ((p[0] - A[:, 0]) * (Q[:, 1] - A[:, 1]) - (Q[:, 0] - A[:, 0]) * (p[1] - A[:, 1])) / d; w2 = ((B[:, 0] - A[:, 0]) * (p[1] - A[:, 1]) - (p[0] - A[:, 0]) * (B[:, 1] - A[:, 1])) / d
    k = np.where((w1 >= 0) & (w2 >= 0) & (w1 + w2 <= 1) & (abs(d) > 1e-9))[0]
    if len(k):
        z = (1 - w1[k] - w2[k]) * Z[F[k, 0]] + w1[k] * Z[F[k, 1]] + w2[k] * Z[F[k, 2]]; t = k[z.argmin()]; X[i] = (1 - w1[t] - w2[t]) * V[F[t, 0]] + w1[t] * V[F[t, 1]] + w2[t] * V[F[t, 2]]
    else: X[i] = V[np.hypot(*(S - p).T).argmin()]
par = np.array([np.hypot(X[:, 0] + X[i, 0], X[:, 1] - X[i, 1]).argmin() for i in range(468)]); e = np.array([-1, 1, 1])
FIJOS = [168, 6, 197, 195, 33, 263, 133, 362, 234, 454, 127, 356, 10, 152, 151, 9, 8, 107, 336, 70, 300, 172, 397, 58, 288, 132, 361, 93, 323, 1, 2, 4]
BOCA = {61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 185, 40, 39, 37, 0, 267, 269, 270, 409, 78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 191, 80, 81, 82, 13, 312, 311, 310, 415}
SX = X.copy(); print('dentro', np.isfinite(X).all())
def pose(X, P, z):
    def f(q): R = Ro.from_rotvec(q[:3]).as_matrix(); Y = (X[FIJOS] @ R.T) * q[3]; return np.r_[(Y[:, :2] * [1, -1] + q[4:6] - P[FIJOS]).ravel()]
    q0 = np.r_[0, 0, 0, np.ptp(P[:, 1]) / np.ptp(X[:, 1]), 0, 0]; q0[4:6] = P[FIJOS].mean(0) - X[FIJOS][:, :2].mean(0) * [1, -1] * q0[3]
    return least_squares(f, q0, loss='soft_l1', f_scale=2).x
DS = []
for n, peso in (('c5', 1.), ('c6', .7), ('c7', .5)):
    M = np.load(f'{D}/{n}.npy')[:468]; P = M[:, :2]; Y = X.copy()
    for _ in range(6):
        q = pose(Y, P, None); R = Ro.from_rotvec(q[:3]).as_matrix(); r = (P - ((Y @ R.T)[:, :2] * q[3] * [1, -1] + q[4:6])) * [1, -1] / q[3]
        m = np.c_[r, np.zeros(468)] @ R; m = (m + m[par] * e) / 2; Y = Y + .8 * m   # la cara queda simétrica; se separa pose de forma
    g = Ro.from_matrix(R).as_euler('YXZ', degrees=True).round(1); err = np.hypot(*((P - ((X @ R.T)[:, :2] * q[3] * [1, -1] + q[4:6])) / q[3]).T) * 1000; print(n, 'giro', g, 'diferencia media mm', err.mean().round(2), 'máx', err.max().round(1)); DS.append((Y - X, peso * np.array([0 if n == 'c7' and (i in BOCA or X[i, 1] < 1.60) else 1 for i in range(468)])))
W_ = sum(w for _, w in DS); MV = sum(m * w[:, None] for m, w in DS) / W_[:, None]
np.savez(SAL, X=X, MV=MV); T = dict(menton=152, quijada=397, boca=291, labio_sup=0, labio_inf=17, ala=358, punta=1, ojo_fuera=263, ojo_dentro=362, parpado=386, parpado_bajo=374, ceja_m=334, ceja_d=336, ceja_f=300, frente=10, pomulo=454, mejilla=425)
for k, i in T.items(): print(k, X[i].round(3), (MV[i] * 1000).round(1))
