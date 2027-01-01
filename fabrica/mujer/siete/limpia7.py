"""RLR · Piel de la V7: cejas a su color, sin pestañas pintadas ni manchas grises, con el poro del retrato — Ricardo López Reyero
    python3 fabrica/mujer/siete/limpia7.py CARPETA [FICHA.json]      (lee albedo.jpg y relief.jpg de cualquier tamaño, deja limpia2.jpg y relieve.jpg)
Con su ficha es una de la serie: la ceja toma el color de su pelo y se queda más marcada (en la isla no lleva otra encima). Con HOMBRE=1 los labios no se tocan.
Las cejas pintadas salían azuladas y las pestañas pintadas se veían dobles con las de verdad: aquí se corrigen las dos cosas."""
import json, os, sys
import cv2, numpy as np
_RLR = "Ricardo López Reyero"
D = sys.argv[1] + '/'; a = cv2.imread(D + 'albedo.jpg').astype(np.float32); H, W = a.shape[:2]; E = W / 2048
g = lambda im, s: cv2.GaussianBlur(im, (0, 0), max(.3, s * E))
def zona(cajas, borde):
    m = np.zeros((H, W), np.float32)
    for x0, y0, x1, y1 in cajas: m[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 1
    return g(m, borde * 2048)
def pareja(im, peso, s):   # promedio sólo con lo que pesa, hecho en chico: rápido y sin manchar con los rasgos
    k = max(1, int(s * E / 6)); w = cv2.resize(peso, (W // k, H // k), interpolation=cv2.INTER_AREA); i = cv2.resize(im * peso[..., None], (W // k, H // k), interpolation=cv2.INTER_AREA)
    m = i.sum((0, 1)) / max(1e-6, w.sum()); q = cv2.GaussianBlur(w, (0, 0), s * E / k); r = (cv2.GaussianBlur(i, (0, 0), s * E / k) + .02 * m) / (q + .02)[..., None]; return cv2.resize(r, (W, H), interpolation=cv2.INTER_CUBIC)
CEJA = [(.362, .296, .486, .352), (.514, .296, .638, .352)]; OJO = [(.385, .335, .475, .412), (.525, .335, .615, .412)]; BOCA = [(.444, .505, .556, .556)]; ROJO = [(.835, 0, 1, .14)]; NARIZ = [(.445, .42, .555, .505)]
ceja, ojo, boca = zona(CEJA, .0025), zona(OJO, .003), zona(BOCA, .003); rojo = zona(ROJO, .002)
# la ceja de verdad, no su caja: lo oscuro dentro de la caja, con un borde suave
_p = pareja(a, np.clip(1 - np.clip(ceja * 3, 0, 1) - ojo - boca - rojo, 0, 1), 26); _n = ((_p.mean(2) - g(a, 1).mean(2) > 16) * (ceja > .3)).astype(np.uint8); _n = cv2.morphologyEx(_n, cv2.MORPH_OPEN, np.ones((int(3 * E) | 1,) * 2, np.uint8)); ceja = np.clip(g(cv2.dilate(_n, np.ones((int(9 * E) | 1,) * 2, np.uint8)).astype(np.float32), 5) * 1.3, 0, 1)
# 1. pestañas pintadas: rayitas oscuras alrededor del ojo y en la comisura; se cierran con la piel de junto
SERIE = len(sys.argv) > 2; DENTRO = np.median(np.r_[tuple(a[int(.366 * H):int(.377 * H), int(x * W):int((x + .012) * W)].reshape(-1, 3) for x in (.421, .567))], 0) if SERIE else np.array([80, 84, 160.])      # de qué color viene el hueco del ojo: en las pieles morenas es más oscuro
hueco = cv2.dilate(cv2.morphologyEx(((np.abs(a - DENTRO).sum(2) < 26) & (ojo > .02)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((int(9 * E) | 1,) * 2, np.uint8)), np.ones((int(3 * E) | 1,) * 2, np.uint8))   # el hueco del ojo, liso y rojizo
z = np.clip(zona([(.372, .352, .478, .418), (.522, .352, .628, .418)], .003) * 1.1, 0, 1) * (1 - g(hueco.astype(np.float32), 1.5))
lleno = np.where(cv2.dilate(hueco, np.ones((3, 3), np.uint8))[..., None] > 0, pareja(a, np.clip(1 - ceja - boca - rojo - hueco, 0, 1), 14), a); k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(39 * E) | 1,) * 2); cierra = np.dstack([cv2.morphologyEx(lleno[..., c], cv2.MORPH_CLOSE, k) for c in range(3)]); cierra = g(cierra, 5)
raya = np.clip((cierra.mean(2) - a.mean(2) - 4) / 9, 0, 1); raya = np.clip(g(raya, 2) * 1.7, 0, 1) * z * (.5 if SERIE else 1);      # en la isla las pestañas son más sencillas: se queda la mitad de la línea pintada, para que el ojo se vea marcado
a = a * (1 - raya[..., None]) + cierra * raya[..., None]
dentro = g(cv2.erode(hueco, np.ones((int(3 * E) | 1,) * 2, np.uint8)).astype(np.float32), .8)[..., None]; original = cv2.imread(D + 'albedo.jpg').astype(np.float32)
junto = pareja(a, np.clip(1 - ceja - ojo * 1.2 - boca - rojo, 0, 1), 20); osc = np.clip((junto.mean(2) - a.mean(2) - 5) / 26, 0, 1) * zona([(.372, .374, .484, .425), (.516, .374, .628, .425), (.36, .345, .396, .40), (.604, .345, .64, .40)], .003); osc = (np.clip(osc, 0, 1) * .8 * (1 - hueco))[..., None]; a = a * (1 - osc) + junto * osc
# 2. lunares y pelitos sueltos en la piel
rasgos = np.clip(ceja + ojo + boca + rojo + zona(NARIZ, .004) * .7, 0, 1); lim = 1 - np.clip(ceja + ojo + boca + rojo, 0, 1) ** .5
d = (cv2.medianBlur(a.astype(np.uint8), int(61 * E) | 1).astype(np.float32) - g(a, 1.5)).mean(2); n, l, st, _ = cv2.connectedComponentsWithStats(((d > 7) & (rasgos < .3)).astype(np.uint8)); ok = np.zeros(n, np.uint8); ok[1:] = (st[1:, 4] > 6 * E * E) & (st[1:, 4] < 1500 * E * E)
q = g(cv2.dilate(ok[l], np.ones((int(9 * E),) * 2, np.uint8)).astype(np.float32), 2)[..., None]; fino = a - g(a, 3); poro = np.clip(np.roll(fino, (-int(.13 * H), 0), (0, 1)), -8, 8); a = a * (1 - q) + (pareja(a, lim * (1 - q[..., 0]), 26) + poro) * q
# 3. tono parejo: se quitan las manchas grises y anaranjadas anchas y se deja un poco de la variación natural
bajo, medio, todo = pareja(a, lim, 9), pareja(a, lim, 60), (a * lim[..., None])[int(.28 * H):int(.62 * H), int(.35 * W):int(.65 * W)].sum((0, 1)) / lim[int(.28 * H):int(.62 * H), int(.35 * W):int(.65 * W)].sum()
quita = (.75 * (bajo - medio) + .82 * (medio - todo)) * lim[..., None] * (1 - .55 * zona(NARIZ, .006))[..., None]; a = a - quita
# 4. cejas: el mismo pelo pintado, café cálido y más ligero (encima van las cejas de verdad)
piel = pareja(a, np.clip(lim * (1 - np.clip(ceja * 3, 0, 1)), 0, 1), 22); al = np.clip((piel.mean(2) - a.mean(2) - 6) / 95, 0, 1) * np.clip(ceja * 1.15, 0, 1); al = al[..., None]; cafe = np.array([38, 50, 74], np.float32); marca = .74
if SERIE:      # azul, verde, rojo
    marca = .66 if os.environ.get('HOMBRE') else .84; al = np.clip((piel.mean(2) - a.mean(2) - 4) / np.maximum(.40 * piel.mean(2), 22), 0, 1)[..., None] * np.clip(ceja * 1.15, 0, 1)[..., None]; r_ = sum(json.load(open(sys.argv[2]))['web']['pelo']['raiz']); c_ = json.load(open(sys.argv[2])).get('senas', {}).get('cabello'); cafe = np.array([34, 54, 96] if c_ == 'rojo' else [56, 80, 112] if c_ == 'rubio' else [22, 25, 31] if r_ < .0115 else [28, 37, 52], np.float32)
resto = np.clip(g(cv2.dilate((al[..., 0] > .12).astype(np.float32), np.ones((int(7 * E),) * 2)), 4) * 1.3, 0, 1)[..., None]; a = a * (1 - resto) + (piel * (1 - al * marca) + cafe * al * marca + fino * .6 * (1 - al)) * resto
# 5. labios: rosa natural, un poco más vivos
b = boca[..., None] * np.clip((g(a, 2)[..., 2:3] - g(a, 2)[..., 1:2] - 48) / 22, 0, 1); a = a if os.environ.get('HOMBRE') else a * (1 - b) + a * np.array([.93, .86, 1.0], np.float32) * b
a = a * (1 - dentro) + original * dentro
cv2.imwrite(D + 'limpia2.jpg', np.clip(a, 0, 255).astype(np.uint8), [1, 96])
r = cv2.imread(D + 'relief.jpg')
if r is not None:
    r = cv2.resize(r, (W, H)).astype(np.float32); f = np.clip(np.maximum(np.maximum(raya, q[..., 0]), np.maximum(z * .55, zona([(.418, .475, .442, .60), (.558, .475, .582, .60), (.48, .555, .52, .575)], .006))), 0, 1)[..., None]
    cv2.imwrite(D + 'relieve.jpg', np.clip(r * (1 - f * .8) + 128 * f * .8, 0, 255).astype(np.uint8), [1, 95])
