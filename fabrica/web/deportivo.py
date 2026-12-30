# RLR · Abdomen marcado y conjunto de gimnasio pintados sobre la misma piel — Ricardo López Reyero
"""python3 deportivo.py GUIA.glb ORIGINALES SALIDA · Usa la posición 3D de cada punto de la textura: el top termina bajo el busto y el abdomen queda a la vista."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import lee
from PIL import Image
from scipy.ndimage import gaussian_filter, binary_dilation, binary_erosion, binary_closing
_RLR = "Ricardo López Reyero"
GUIA, S, T = sys.argv[1:4]; N = 4096; n = 2048
BAJO, OMBLIGO, FUERZA = 1.225, 1.055, 1.0  # altura (m) del borde del top, del ombligo, y qué tanto se marca
AZUL = np.array([44, 58, 88.])


def mapa(p):
    """Para cada pixel de la textura, en qué punto del cuerpo cae (sólo torso)."""
    V, U, I = p['POSITION'], (p['TEXCOORD_0'] % 1) * n, p['I'].reshape(-1, 3); M = np.full((n, n, 3), np.nan, 'f4'); c = V[I]; ok = (c[..., 1].min(1) > .88) & (c[..., 1].max(1) < 1.46) & (np.abs(c[..., 0]).max(1) < .2)
    for t in I[ok]:
        a, b, d = U[t]; lo = np.floor(U[t].min(0)).astype(int).clip(0, n - 1); hi = np.ceil(U[t].max(0)).astype(int).clip(0, n - 1)
        if (hi - lo).max() > 200: continue
        X, Y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)); D = (b[0] - a[0]) * (d[1] - a[1]) - (d[0] - a[0]) * (b[1] - a[1])
        if abs(D) < 1e-9: continue
        w1 = ((X - a[0]) * (d[1] - a[1]) - (d[0] - a[0]) * (Y - a[1])) / D; w2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / D; k = (w1 >= -.02) & (w2 >= -.02) & (w1 + w2 <= 1.02)
        M[Y[k], X[k]] = V[t[0]] * (1 - w1 - w2)[k][:, None] + V[t[1]] * w1[k][:, None] + V[t[2]] * w2[k][:, None]
    return M


P = mapa(lee(GUIA)[1][0]); hay = np.isfinite(P[..., 0]); x, y, z = [np.nan_to_num(P[..., i]) for i in range(3)]; frente = hay & (z > .02)
g = lambda d, s: np.exp(-(d / s) ** 2)
# relieve en metros: surco central, tres surcos a lo ancho por lado y la orilla del recto
arco = np.abs(x) * .16; alto = np.clip((y - .985) / .05, 0, 1) * np.clip((1.24 - y) / .03, 0, 1); lado = np.clip((.078 - np.abs(x)) / .022, 0, 1); d = np.zeros_like(x)
d -= g(x, .011) * .0021 * np.clip((y - 1.02) / .07, 0, 1)  # línea suave al centro
d -= g(np.abs(x) - (.062 + .10 * np.clip(y - 1.10, 0, .1)), .018) * .0012
for h in (OMBLIGO + .062, OMBLIGO + .110): d -= g(y - (h + arco), .011) * .00035 * lado  # los cuadros apenas se insinúan
d = gaussian_filter(d * alto * frente * FUERZA, 4)
mpp = np.nanmedian(np.abs(np.diff(np.where(frente, P[..., 1], np.nan), axis=0))); dy, dx = np.gradient(d); grande = lambda a, m=Image.BICUBIC: np.asarray(Image.fromarray(a.astype('f4')).resize((N, N), m)); nx, ny = grande(-dx / mpp), grande(-dy / mpp); hondo = grande(d)

abre = lambda q, t=N: np.asarray(Image.open(f'{S}/{q}.webp').convert('RGB').resize((t, t), Image.LANCZOS), float)
O, C, R, Nm = abre('T_Body_BC'), np.asarray(Image.open(f'{T}/cuerpo_c.webp').convert('RGB'), float).copy(), np.asarray(Image.open(f'{T}/cuerpo_r.webp').convert('RGB'), float).copy(), abre('T_Body_N').copy()
srmf = abre('T_Body_SRMF'); tela = binary_closing(srmf[..., 1] > 235, iterations=2); Y = grande(np.where(hay, y, 0), Image.NEAREST); hayg = grande(hay * 1., Image.NEAREST) > .5  # sin interpolar: en las costuras inventaba alturas
fv = np.mgrid[0:N, 0:N][0] / N; short = tela & ((hayg & (Y < 1.07)) | (fv > .74))  # el short jamás se toca
quita = tela & ~short & hayg & (Y < BAJO); quita = binary_dilation(quita, iterations=10) & ~(hayg & (Y >= BAJO)) & ~binary_dilation(short, iterations=2)
piel = np.median(C[(~tela) & hayg & (Y > 1.08) & (Y < 1.2)] if ((~tela) & hayg & (Y > 1.08) & (Y < 1.2)).any() else C[~tela], 0); print('piel', piel, 'mm por pixel', mpp * 1000)
borde = tela & hayg & (Y >= BAJO) & (Y < BAJO + .012)
q = gaussian_filter(quita * 1., 2)[..., None]; queda = gaussian_filter((tela & ~quita) * 1., .8)[..., None]
base = O / np.maximum(1, 128) * AZUL; base[borde] *= .72
C = C * (1 - q) + piel * q; C = C * (1 - queda) + base * queda; C *= 1 + np.clip(hondo * 30, -.05, 0)[..., None] * np.array([.7, 1, 1.15])
R[..., 1] = R[..., 1] * (1 - q[..., 0]) + 138 * q[..., 0]
Nm = Nm * (1 - q) + np.array([128, 128, 255.]) * q; Nm[..., 0] += nx * 127 * (1 - queda[..., 0]); Nm[..., 1] += ny * 127 * (1 - queda[..., 0])
sv = lambda a, o, c: Image.fromarray(a.clip(0, 255).astype('uint8')).save(f'{T}/{o}.webp', quality=c, method=4); sv(C, 'cuerpo_c', 91); sv(R, 'cuerpo_r', 80); sv(Nm, 'cuerpo_n', 89)
c = np.asarray(Image.open(f'{T}/cara_c.webp').convert('RGB'), float).copy(); h = c.shape[0]; k = np.ptp(c, axis=2) < 26; k[:int(h * .87)] = False; m = gaussian_filter(binary_closing(k, iterations=2) * 1., .8)[..., None]; sv(c * (1 - m) + c.mean(2, keepdims=True) / 128 * AZUL * m, 'cara_c', 95)  # tirantes, que van en la pieza del cuello
