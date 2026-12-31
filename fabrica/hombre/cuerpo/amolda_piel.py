# RLR · Pasa la piel de la cara aprobada (/hombre/) a la malla que hace gestos, y el tono del cuerpo — Ricardo López Reyero
"""python3 amolda_piel.py UE amolda_cara.npz PERSONA COLOR.jpg BARBA.png(cara_bc horneada de antes) SALIDA.png"""
_RLR = "Ricardo López Reyero"
import os, sys, numpy as np, trimesh
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt as edt
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + '/../../web']; from glb import lee; from gnm import a; from hornea import pinta, muestra
UE, AM, PER, COL, BAR, SAL = sys.argv[1:7]; L = 2048; z = np.load(AM); C = lee(UE + '/cara.glb')[1][0]; V = z['c0']; T = C['I'].reshape(-1, 3).astype(np.int64); G = np.fromfile(PER, 'f4').reshape(-1, 3)[:37105].astype(float) + z['t']
uv = C['TEXCOORD_0'].astype(float) * L; zb = np.full((L, L), 1e9); idx = np.zeros((L, L, 3)); idx[..., 0] = -1; pinta(T, uv, np.zeros(len(uv)), L, L, zb, idx); m = idx[..., 0] >= 0
rg, ruv = a('rGeo').astype(int), a('rUV').astype(float); FR = np.vstack([a('idx_skinHead').reshape(-1, 3), a('idx_skinBody').reshape(-1, 3)]).astype(int); nh = len(a('idx_skinHead')) // 3; reg = np.array(a('region')); ok = (reg[rg[FR[:nh]]][..., 2:4] < 40).all((1, 2)); FH = FR[:nh][ok]; nu = trimesh.Trimesh(G, rg[FH], process=False)
from trimesh.visual.color import interpolate
def en(P):      # de un lugar en la piel a su lugar en la foto de la piel
    o = np.empty((len(P), 2)); ds = np.empty(len(P))
    for k in range(0, len(P), 200000): q, d, t = trimesh.proximity.closest_point(nu, P[k:k + 200000]); b = trimesh.triangles.points_to_barycentric(nu.triangles[t], q); o[k:k + 200000] = (ruv[FH[t]] * b[..., None]).sum(1); ds[k:k + 200000] = d
    return o, ds
# una cuadrícula de 1024 basta para saber de dónde viene cada punto; el color se toma a tamaño completo
t = T[idx[m][:, 0].astype(int)]; w = np.c_[idx[m][:, 1], idx[m][:, 2], 1 - idx[m][:, 1] - idx[m][:, 2]]; P = (V[t] * w[..., None]).sum(1); e, ds = en(P); print('uv', e.min(0), e.max(0), 'lejos mm', np.percentile(ds, [50, 95]) * 1e3); I = np.asarray(Image.open(COL).convert('RGB'), float) / 255; R = np.zeros((L, L, 3)); R[m] = muestra(I, np.c_[e[:, 0], 1 - e[:, 1]] * I.shape[0]); np.save('uv_cara.npy', e.astype('f4'))
i = edt(~m, return_distances=False, return_indices=True); R = R[tuple(i)]; Image.fromarray((R.clip(0, 1) * 255).astype('u1')).save(SAL.replace('.png', '_sola.png')); B = np.asarray(Image.open(BAR).convert('RGB').resize((L, L), Image.LANCZOS), float) / 255
# la barba de un día: sólo la sombra de sus pelos, de la foto de Unreal, encima de la piel nueva
lum = lambda x: x @ [.3, .59, .11]; q = L / 750; yy, xx = np.mgrid[0:L, 0:L] / q; b = lum(B); caja = lambda x0, x1, y0, y1, s: np.clip((xx - x0) / s, 0, 1) * np.clip((x1 - xx) / s, 0, 1) * np.clip((yy - y0) / s, 0, 1) * np.clip((y1 - yy) / s, 0, 1); el = lambda cx, cy, rx, ry: np.clip((np.hypot((xx - cx) / rx, (yy - cy) / ry) - 1) / .25, 0, 1)
mk = caja(135, 625, 285, 612, 45) * el(375, 438, 72, 24) * el(375, 372, 78, 22) * np.maximum(caja(135, 625, 395, 612, 30), np.maximum(caja(135, 255, 285, 612, 30), caja(495, 625, 285, 612, 30))); ref = .53; r = np.clip(b / ref, .28, 1.02); r = r ** .8; k = 1 - mk * (1 - r) * .85; tinte = np.array([1., 1.03, 1.06]); O = R * (k[..., None] ** (1 / tinte))
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
# el tono: el de su cara, a la luz de esta página (la foto de antes ya estaba probada aquí)
pom = (np.minimum(np.hypot(xx - 255, yy - 345), np.hypot(xx - 495, yy - 345)) < 26) | (np.hypot(xx - 375, yy - 175) < 40); ga = np.median(lin(B[pom]), 0) / np.median(lin(O[pom]), 0); print('cambio de tono', ga.round(3)); O = srgb(lin(O) * ga ** .85); 
# las cejas, oscuras pero no pintadas
ce = np.clip((np.median(lum(O[pom])) * .62 - gaussian_filter(lum(O), 1.2)) / .12, 0, 1) * caja(215, 535, 205, 275, 12); O = O + (ce * .22)[..., None] * (np.median(O[pom], 0) * .75 - O); Image.fromarray((O.clip(0, 1) * 255).astype('u1')).save(SAL); Image.fromarray((np.hstack([O, B]).clip(0, 1) * 255).astype('u1')).resize((1500, 750)).save('w.png')
