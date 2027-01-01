# RLR · Pasa la piel de la cara aprobada (/hombre/) a la malla que hace gestos, y el tono del cuerpo — Ricardo López Reyero
"""python3 amolda_piel.py UE amolda_cara.npz PERSONA COLOR.jpg BARBA.png(cara_bc horneada de antes) SALIDA.png [cuánta barba, 0 a 1]
Con el último número es uno de la serie: conserva su propio color de piel, con el mismo ajuste de luz que se midió en H1 (a las pieles claras, un poco más cálido: si no, salen rosadas).
Con SIETE=1 (versión 7) la piel conserva más de su rojo: en la isla se veía ceniza."""
_RLR = "Ricardo López Reyero"
import os, sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt as edt
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + '/../../web']; from glb import lee; from gnm import a; from hornea import pinta, muestra
UE, AM, PER, COL, BAR, SAL = sys.argv[1:7]; SERIE = len(sys.argv) > 7; CUANTA = float(sys.argv[7]) if SERIE else 1.; L = 2048; z = np.load(AM); C = lee(UE + '/cara.glb')[1][0]; V = z['c0']; T = C['I'].reshape(-1, 3).astype(np.int64); G = np.fromfile(PER, 'f4').reshape(-1, 3)[:37105].astype(float) + z['t']
uv = C['TEXCOORD_0'].astype(float) * L; zb = np.full((L, L), 1e9); idx = np.zeros((L, L, 3)); idx[..., 0] = -1; pinta(T, uv, np.zeros(len(uv)), L, L, zb, idx); m = idx[..., 0] >= 0
rg, ruv = a('rGeo').astype(int), a('rUV').astype(float); FR = np.vstack([a('idx_skinHead').reshape(-1, 3), a('idx_skinBody').reshape(-1, 3)]).astype(int); nh = len(a('idx_skinHead')) // 3; reg = np.array(a('region')); ok = (reg[rg[FR[:nh]]][..., 2:4] < 40).all((1, 2)); FH = FR[:nh][ok]
from numba import njit, prange
from scipy.spatial import cKDTree
@njit(parallel=True, fastmath=True)
def pega(P, K, V, F, ini, caras):      # el triángulo más cercano entre los que tocan a los tres puntos más cercanos
    n = len(P); o = np.zeros((n, 3)); tt = np.zeros(n, np.int64); dd = np.full(n, 1e9)
    for i in prange(n):
        for kk in range(K.shape[1]):
            for h in range(ini[K[i, kk]], ini[K[i, kk] + 1]):
                t = caras[h]; A = V[F[t, 0]]; ux, uy, uz = V[F[t, 1]] - A; vx, vy, vz = V[F[t, 2]] - A; px, py, pz = P[i] - A; aa = ux * ux + uy * uy + uz * uz; bb = vx * vx + vy * vy + vz * vz; ab = ux * vx + uy * vy + uz * vz; pa = px * ux + py * uy + pz * uz; pb = px * vx + py * vy + pz * vz; de = aa * bb - ab * ab + 1e-30
                s = (pa * bb - pb * ab) / de; q = (pb * aa - pa * ab) / de
                if s < 0 or q < 0 or s + q > 1:      # fuera: el lado más cercano
                    e1 = min(max(pa / (aa + 1e-30), 0.), 1.); e2 = min(max(pb / (bb + 1e-30), 0.), 1.); wx, wy, wz = vx - ux, vy - uy, vz - uz; e3 = min(max(((px - ux) * wx + (py - uy) * wy + (pz - uz) * wz) / (wx * wx + wy * wy + wz * wz + 1e-30), 0.), 1.); best = 1e9
                    for a1, b1 in ((e1, 0.), (0., e2), (1 - e3, e3)):
                        d = (px - a1 * ux - b1 * vx) ** 2 + (py - a1 * uy - b1 * vy) ** 2 + (pz - a1 * uz - b1 * vz) ** 2
                        if d < best: best = d; s = a1; q = b1
                d = (px - s * ux - q * vx) ** 2 + (py - s * uy - q * vy) ** 2 + (pz - s * uz - q * vz) ** 2
                if d < dd[i]: dd[i] = d; tt[i] = t; o[i, 0] = 1 - s - q; o[i, 1] = s; o[i, 2] = q
    return o, tt, np.sqrt(dd)


FN = rg[FH].astype(np.int64); us = np.unique(FN); ar = np.argsort(FN.ravel(), kind='stable'); ini = np.searchsorted(FN.ravel()[ar], np.arange(len(G) + 1)); caras = ar // 3; arbol = cKDTree(G[us])
def en(P):      # de un lugar en la piel a su lugar en la foto de la piel
    b, t, d = pega(P, us[arbol.query(P, k=4, workers=int(os.environ.get('OMP_NUM_THREADS', 8)))[1]].astype(np.int64), G, FN, ini.astype(np.int64), caras.astype(np.int64)); return (ruv[FH[t]] * b[..., None]).sum(1), d
# una cuadrícula de 1024 basta para saber de dónde viene cada punto; el color se toma a tamaño completo
t = T[idx[m][:, 0].astype(int)]; w = np.c_[idx[m][:, 1], idx[m][:, 2], 1 - idx[m][:, 1] - idx[m][:, 2]]; P = (V[t] * w[..., None]).sum(1); e, ds = en(P); print('uv', e.min(0), e.max(0), 'lejos mm', np.percentile(ds, [50, 95]) * 1e3); I = np.asarray(Image.open(COL).convert('RGB'), float) / 255; R = np.zeros((L, L, 3)); R[m] = muestra(I, np.c_[e[:, 0], 1 - e[:, 1]] * I.shape[0]); np.save('uv_cara.npy', e.astype('f4'))
i = edt(~m, return_distances=False, return_indices=True); R = R[tuple(i)]; Image.fromarray((R.clip(0, 1) * 255).astype('u1')).save(SAL.replace('.png', '_sola.png')); B = np.asarray(Image.open(BAR).convert('RGB').resize((L, L), Image.LANCZOS), float) / 255
# la barba de un día: sólo la sombra de sus pelos, de la foto de Unreal, encima de la piel nueva
lum = lambda x: x @ [.3, .59, .11]; q = L / 750; yy, xx = np.mgrid[0:L, 0:L] / q; b = lum(B); caja = lambda x0, x1, y0, y1, s: np.clip((xx - x0) / s, 0, 1) * np.clip((x1 - xx) / s, 0, 1) * np.clip((yy - y0) / s, 0, 1) * np.clip((y1 - yy) / s, 0, 1); el = lambda cx, cy, rx, ry: np.clip((np.hypot((xx - cx) / rx, (yy - cy) / ry) - 1) / .25, 0, 1)
mk = caja(135, 625, 285, 612, 45) * el(375, 438, 72, 24) * el(375, 372, 78, 22) * np.maximum(caja(135, 625, 395, 612, 30), np.maximum(caja(135, 255, 285, 612, 30), caja(495, 625, 285, 612, 30))); ref = .53; r = np.clip(b / ref, .28, 1.02); r = r ** .8; k = 1 - mk * (1 - r) * .85 * CUANTA; tinte = np.array([1., 1.03, 1.06]); O = R * (k[..., None] ** (1 / tinte))
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
# el tono: el de su cara, a la luz de esta página (la foto de antes ya estaba probada aquí)
def sin_naranja(O, m):
    """Las morenas claras salían anaranjadas: aquí se dice cuánto rojo puede tener una piel contra su verde y su azul según lo clara que es, y lo que se pasa se reparte sin cambiar su claridad."""
    c = np.array([.3, .6, .1]); y = (m * c).sum(); n = m.copy(); n[1] = max(m[1], m[0] / np.interp(y, [.25, .45, .62, .72], [1.52, 1.45, 1.38, 1.34])); n[2] = max(m[2], m[0] / np.interp(y, [.25, .45, .62, .72], [1.95, 1.82, 1.66, 1.58])); n *= y / (n * c).sum()
    print('sin naranja', (n / m).round(3)); return O * (n / m)


pom = (np.minimum(np.hypot(xx - 255, yy - 345), np.hypot(xx - 495, yy - 345)) < 26) | (np.hypot(xx - 375, yy - 175) < 40); cl = np.clip((np.median(O[pom], 0)[2] * 255 - 95) / 30, 0, 1); ga = (np.array([.81, .855, .98]) * (1 - cl) + np.array([.825, .915, .915]) * cl - (np.array([.035, 0, -.01]) if os.environ['SIETE'] == 'h' else 0) if os.environ.get('SIETE') else np.array([.72, .839, 1.052]) * (1 - cl) + np.array([.75, .925, .93]) * cl) if SERIE else np.median(lin(B[pom]), 0) / np.median(lin(O[pom]), 0); print('cambio de tono', ga.round(3)); O = srgb(lin(O) * ga ** .85); O = sin_naranja(O, np.median(O[pom], 0)) if os.environ.get('SIETE') else O; 
# las cejas, oscuras pero no pintadas
ce = np.clip((np.median(lum(O[pom])) * .62 - gaussian_filter(lum(O), 1.2)) / .12, 0, 1) * caja(215, 535, 205, 275, 12); O = O + (ce * (.0 if os.environ.get('SIETE') == 'h' else .22))[..., None] * (np.median(O[pom], 0) * .75 - O); Image.fromarray((O.clip(0, 1) * 255).astype('u1')).save(SAL); Image.fromarray((np.hstack([O, B]).clip(0, 1) * 255).astype('u1')).resize((1500, 750)).save('w.png')
