"""RLR · Piel pareja para la mujer: sin lunares, sin rayas de sonrisa y sin manchas de luz — Ricardo López Reyero
    python3 fabrica/mujer/limpia.py CARPETA      (lee albedo.jpg y relief.jpg, deja limpia2.jpg y relieve.jpg)
Ojos, cejas, nariz y boca no se tocan: ahí vive el parecido. Los poros se conservan en todo lo demás."""
import sys
import cv2, numpy as np
_RLR = "Ricardo López Reyero"
D = sys.argv[1] + '/'; a = cv2.imread(D + 'albedo.jpg').astype(np.float32); r = cv2.imread(D + 'relief.jpg'); r = None if r is None else r.astype(np.float32); H, W = a.shape[:2]
def zona(cajas, borde):
    m = np.zeros((H, W), np.float32)
    for x0, y0, x1, y1 in cajas: m[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 1
    return cv2.GaussianBlur(m, (0, 0), borde * W)
RASGOS = [(.36, .295, .485, .41), (.515, .295, .64, .41), (.44, .50, .56, .555), (.445, .40, .555, .50), (.84, 0, 1, .14)]
rasgos = np.clip(zona(RASGOS, .004) * 1.0, 0, 1)
def pareja(im, peso, s):   # promedio sólo con piel (los rasgos no manchan el promedio)
    p = cv2.GaussianBlur(peso, (0, 0), s) + 1e-4; return cv2.GaussianBlur(im * peso[..., None], (0, 0), s) / p[..., None]
piel = 1 - np.clip(zona(RASGOS, .002) * 2, 0, 1)
# rayas de sonrisa a los dos lados de la boca, sombra de la comisura y lunares
raya = np.clip(zona([(.418, .475, .442, .60), (.558, .475, .592, .60)], .006) * 1.3, 0, 1)
g = cv2.GaussianBlur(a, (0, 0), 1.5); d = (cv2.medianBlur(a.astype(np.uint8), 61).astype(np.float32) - g).mean(2)
n, l, st, _ = cv2.connectedComponentsWithStats(((d > 9) & (rasgos < .3)).astype(np.uint8)); k = np.zeros((H, W), np.uint8)
for i in range(1, n):
    if 8 < st[i, 4] < 1500: k[l == i] = 1
k = cv2.GaussianBlur(cv2.dilate(k, np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 2)
quita = np.clip(np.maximum(raya, k), 0, 1); limpio = piel * (1 - np.clip(quita * 2, 0, 1))
fino = a - cv2.GaussianBlur(a, (0, 0), 3); poro = np.clip(np.roll(fino, (-int(.13 * H), 0), (0, 1)), -8, 8)
relleno = pareja(a, limpio, 26)
o = a * (1 - quita[..., None]) + (relleno + poro) * quita[..., None]
# manchas anchas: se acercan al tono de alrededor
bajo, ancho = pareja(o, piel, 20), pareja(o, piel, 170); o += (ancho - bajo) * (.8 * piel * (1 - rasgos))[..., None]
cv2.imwrite(D + 'limpia2.jpg', np.clip(o, 0, 255).astype(np.uint8), [1, 96])
if r is None: sys.exit()      # en la serie no hace falta el relieve
f = np.clip(np.maximum(quita, zona([(.36, .355, .405, .40), (.595, .355, .64, .40), (.235, .75, .27, .80), (.74, .75, .775, .80), (.43, .48, .45, .56), (.55, .48, .57, .56), (.48, .55, .52, .57)], .004)), 0, 1)[..., None]
r = cv2.resize(r, (W, H)); cv2.imwrite(D + 'relieve.jpg', np.clip(r * (1 - f * .9) + 128 * f * .9, 0, 255).astype(np.uint8), [1, 95])
