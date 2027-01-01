# RLR · Isla La Encantada — Ricardo López Reyero
# Limpia la orilla de los labios en la pintura de la cara de las mujeres versión 7: quita la mancha rosa que los rodea y deja el labio con su contorno.
# El contorno es fijo: todas salen del mismo molde y el labio cae en el mismo lugar de la textura.
#   from labios import limpia   ·   limpia(rgb) → (rgb nuevo, cuánto rosa había alrededor)
import cv2, numpy as np
_RLR = "Ricardo López Reyero"
ORILLA = [(49, 93), (62, 81), (80, 67), (100, 56), (120, 49), (135, 45.5), (150, 48.5), (165, 45.5), (180, 49), (200, 56), (220, 67), (238, 81), (248, 93), (238, 104), (225, 115), (205, 125), (180, 132), (150, 135), (120, 132), (95, 125), (75, 115), (62, 104)]
def limpia(im):
    k = im.shape[1] / 520; x0, x1, y0, y1 = [int(v * k) for v in (173, 349, 252, 358)]; lab = cv2.cvtColor(im[y0:y1, x0:x1].astype(np.float32) / 255, cv2.COLOR_RGB2LAB); h, w = lab.shape[:2]
    p = np.array([((185 + a * 152 / 300 - 173) * k, (260 + b * 90 / 178 - 252) * k) for a, b in ORILLA], np.float32); labio = np.zeros((h, w), np.float32); cv2.fillPoly(labio, [np.round(p * 16).astype(np.int32)], 1, cv2.LINE_AA, 4); dentro = labio.copy(); labio = cv2.GaussianBlur(labio, (0, 0), 1.0 * k)
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32); dx, dy = (X / k + 173 - 260.5) / 66, (Y / k + 252 - 305.5) / 33; marco = np.minimum(np.minimum(X, w - 1 - X), np.minimum(Y - 14 * k, h - 1 - Y)) / k
    g = lambda a: cv2.GaussianBlur(a, (0, 0), 12 * k); m = ((dx * dx + dy * dy > 1) & (Y / k > 16)).astype(np.float32); piel = np.dstack([g(lab[..., i] * m) for i in range(3)]) / (g(m)[..., None] + 1e-5)
    suave = np.dstack([cv2.GaussianBlur(lab[..., i], (0, 0), 1.5 * k) for i in range(3)]); rosa = suave[..., 1] - piel[..., 1]; cerca = (cv2.dilate(dentro, np.ones((int(5 * k) | 1,) * 2)) > .5) & (dentro < .01) & (suave[..., 0] > 30); cuanto = float(rosa[cerca].mean())
    grano = np.clip(lab - suave, -3, 3); a = (1 - labio) * np.clip(marco / 8, 0, 1) * np.clip((rosa - .4) / 1.6, 0, 1); nuevo = lab * (1 - a[..., None]) + (piel + grano) * a[..., None]
    r = im.copy(); r[y0:y1, x0:x1] = np.clip(cv2.cvtColor(nuevo.astype(np.float32), cv2.COLOR_LAB2RGB) * 255 + .5, 0, 255); return r, cuanto
