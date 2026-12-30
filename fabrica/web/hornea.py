# RLR · Pasa a la textura de la cara las fotos de Unreal tomadas alrededor (piel, cejas y luz ya resueltas) — Ricardo López Reyero
"""python3 hornea.py CARA.glb CARPETA_FOTOS SALIDA.webp [lado]   (cada foto b_N.jpg trae su b_N.json con la cámara)"""
import sys, os, json, glob, numpy as np
from PIL import Image
from numba import njit, prange
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import lee
_RLR = "Ricardo López Reyero"


@njit
def pinta(T, P2, D, W, H, z, idx):
    """Rasteriza triángulos: z guarda lo más cercano, idx (tri, b0, b1) por píxel."""
    for t in range(len(T)):
        a, b, c = T[t]; x0, y0 = P2[a]; x1, y1 = P2[b]; x2, y2 = P2[c]; ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(ar) < 1e-12: continue
        for y in range(max(0, int(np.floor(min(y0, y1, y2)))), min(H - 1, int(np.ceil(max(y0, y1, y2)))) + 1):
            for x in range(max(0, int(np.floor(min(x0, x1, x2)))), min(W - 1, int(np.ceil(max(x0, x1, x2)))) + 1):
                px, py = x + .5, y + .5; w1 = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / ar; w2 = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / ar; w0 = 1 - w1 - w2
                if w0 < -1e-4 or w1 < -1e-4 or w2 < -1e-4: continue
                d = w0 * D[a] + w1 * D[b] + w2 * D[c]
                if d < z[y, x]: z[y, x] = d; idx[y, x, 0] = t; idx[y, x, 1] = w0; idx[y, x, 2] = w1


def proyecta(V, k, W, H):
    c, f, r, u = (np.array(v, float) for v in k['cam']); q = V - c; d = q @ f; return np.c_[(q @ r / d * 2 * k['focal'] / k['sensor'] + 1) / 2 * W, (1 - q @ u / d * 2 * k['focal'] / k['alto']) / 2 * H], d


def muestra(I, p):
    x, y = p[:, 0] - .5, p[:, 1] - .5; i, j = np.clip(x.astype(int), 0, I.shape[1] - 2), np.clip(y.astype(int), 0, I.shape[0] - 2); a, b = np.clip(x - i, 0, 1)[:, None], np.clip(y - j, 0, 1)[:, None]
    return (I[j, i] * (1 - a) + I[j, i + 1] * a) * (1 - b) + (I[j + 1, i] * (1 - a) + I[j + 1, i + 1] * a) * b


def main():
    cara, dirf, sal = sys.argv[1:4]; L = int(sys.argv[4]) if len(sys.argv) > 4 else 2048
    C = lee(cara)[1]; g = lambda p: p['POSITION'].astype(float)[:, [0, 2, 1]] * 100; piel = C[0]; V = g(piel); T = piel['I'].reshape(-1, 3).astype(np.int64); N = piel['NORMAL'].astype(float)[:, [0, 2, 1]]
    uv = piel['TEXCOORD_0'].astype(float) * L; z = np.full((L, L), 1e9); idx = np.zeros((L, L, 3)); idx[..., 0] = -1; pinta(T, uv, np.zeros(len(uv)), L, L, z, idx)
    m = idx[..., 0] >= 0; t = T[idx[m][:, 0].astype(int)]; w = np.c_[idx[m][:, 1], idx[m][:, 2], 1 - idx[m][:, 1] - idx[m][:, 2]]; P = (V[t] * w[..., None]).sum(1); n = (N[t] * w[..., None]).sum(1); n /= np.linalg.norm(n, axis=1)[:, None]
    # lo que puede tapar: la piel y los globos de los ojos
    O = [piel, C[3], C[4]]; Vo = np.concatenate([g(p) for p in O]); des = np.cumsum([0] + [len(p['POSITION']) for p in O]); To = np.concatenate([p['I'].reshape(-1, 3).astype(np.int64) + d for p, d in zip(O, des)])
    S = np.zeros((len(P), 3)); Wt = np.zeros(len(P)); mejor = np.zeros(len(P))
    for f in sorted(glob.glob(dirf + '/b_*.json')):
        k = json.load(open(f)); I = np.asarray(Image.open(f[:-5] + '.jpg').convert('RGB'), float) / 255; H, W = I.shape[:2]; p2, d = proyecta(Vo, k, W, H); zb = np.full((H, W), 1e9); ii = np.zeros((H, W, 3)); pinta(To, p2, d, W, H, zb, ii)
        q, dq = proyecta(P, k, W, H); a = np.array(k['cam'][0]) - P; a /= np.linalg.norm(a, axis=1)[:, None]; cs = (a * n).sum(1); ok = (q[:, 0] > 2) & (q[:, 0] < W - 3) & (q[:, 1] > 2) & (q[:, 1] < H - 3); x, y = np.clip(q[:, 0].astype(int), 0, W - 1), np.clip(q[:, 1].astype(int), 0, H - 1)
        ve = np.max([zb[np.clip(y + j, 0, H - 1), np.clip(x + i, 0, W - 1)] * (zb[np.clip(y + j, 0, H - 1), np.clip(x + i, 0, W - 1)] < 1e8) for i in (0, 1) for j in (0, 1)], 0); ok &= dq < ve + .25
        incl = abs(k['cam'][1][2]); wt = np.where(ok, np.clip(cs - .12, 0, 1) ** 7, 0) * (1 if incl < .2 else .12); S += muestra(I, q) ** 2.2 * wt[:, None]; Wt += wt
    R = np.zeros((L, L, 3)); lleno = np.zeros((L, L), bool); R[m] = (S / np.maximum(Wt, 1e-9)[:, None]) ** (1 / 2.2); lleno[m] = Wt > 1e-7; print('cubierto %.1f %%' % (100 * lleno[m].mean()))
    from scipy.ndimage import distance_transform_edt as edt
    i = edt(~lleno, return_distances=False, return_indices=True); R = R[tuple(i)]; Image.fromarray((R.clip(0, 1) * 255 + .5).astype('u1')).save(sal, quality=90, method=6)


if __name__ == '__main__': main()
