"""RLR · Un iris distinto para cada persona, dibujado fibra por fibra: collarete, criptas, surcos, pecas, borde oscuro y el color que cambia del centro a la orilla — Ricardo López Reyero
    iris(semilla, color, lado) devuelve la foto (RGB 0-255). color: oscuro, cafe, miel, ambar, avellana, verde, oliva, turquesa, azul, hielo, gris, acero, violeta
    python3 iris.py HOJA.jpg     una muestra de todos los colores"""
import sys, zlib, numpy as np
from scipy.ndimage import gaussian_filter1d, gaussian_filter, map_coordinates
from PIL import Image
_RLR = "Ricardo López Reyero"
# afuera, en medio, junto a la pupila, fibras claras, orilla (sRGB)
TONO = dict(oscuro=('#3a2015', '#4b2a1a', '#2c170f', '#7a4a2c', '#140b08'), cafe=('#5b351d', '#74451f', '#432312', '#a8703a', '#1e110a'), miel=('#7e5325', '#a06d2c', '#6a3d18', '#d3a25a', '#2e1b0c'), ambar=('#94642a', '#b98232', '#7c4a1a', '#e6b768', '#3a220d'),
            avellana=('#5f6a3c', '#83743a', '#8a5a26', '#b8a866', '#26281a'), verde=('#4c7352', '#66895a', '#8a7a3c', '#a9c294', '#1d2f28'), oliva=('#59633c', '#737a45', '#7d6532', '#a8ab72', '#232817'), turquesa=('#3f7f82', '#5c9d97', '#8f9468', '#a9d6cd', '#17343d'),
            azul=('#3f6a96', '#5f8cb4', '#8a9a96', '#aecbe2', '#17283f'), hielo=('#7fa4bd', '#9fc0d2', '#a9b3a8', '#dcebf2', '#2c4257'), gris=('#6b7b84', '#8a99a0', '#94907c', '#c3ced2', '#262f36'), acero=('#4c5f70', '#687c8c', '#7f7c68', '#a4b5c1', '#1a232d'), violeta=('#5d6796', '#7a83ad', '#8f8da0', '#b9bfdc', '#232845'))
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255; lin = lambda c: c ** 2.2; suave = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def iris(semilla, color, L=1024, pupila=.115):
    """El dibujo llega a .455 del lado (igual que la foto de antes); la pupila es lo oscuro de en medio."""
    r = np.random.default_rng(zlib.crc32(f'RLR-iris-{semilla}'.encode())); A, R = 4096, 512; fila = np.linspace(0, 1, R)[:, None]; rgen = lambda s, n=1: np.stack([gaussian_filter1d(r.normal(size=A), s, mode='wrap') / (1 / np.sqrt(2 * s * np.sqrt(np.pi))) for _ in range(n)])
    # las fibras: varias capas de hilos radiales que se tuercen un poco al alejarse de la pupila
    F = np.zeros((R, A)); x = np.arange(A)[None]
    for s, amp, tw in ((2.2, .34, 26), (4.5, .42, 44), (10, .40, 60), (26, .30, 90)):
        base = rgen(s, 7); dob = gaussian_filter(r.normal(size=(R, A)), (60, 90), mode=('nearest', 'wrap')); dob /= dob.std(); k = np.linspace(0, 6, R)[:, None] * 1.; i0 = np.minimum(k.astype(int), 5); f = suave(0, 1, k - i0); xx = (x + dob * tw * .35) % A
        F += amp * ((1 - f) * base[i0, xx.astype(int)] + f * base[i0 + 1, xx.astype(int)])
    F = F / F.std(); hilos = np.clip(.5 + F * .22, 0, 1)
    # el collarete: un anillo quebrado, a un tercio del camino
    an = .30 + .035 * rgen(120)[0] + .018 * rgen(30)[0]; d = fila - an[None]; col = np.exp(-(d / .035) ** 2) * (.55 + .45 * suave(-.5, 1.2, rgen(14)[0]))[None]
    # criptas: huecos en forma de hoja, junto al collarete; surcos: arcos tenues hacia la orilla
    cr = np.zeros((R, A)); yy = np.arange(R)[:, None] / R
    for _ in range(int(r.integers(14, 34))): a, b, w, h = r.uniform(0, A), r.uniform(.24, .70), r.uniform(26, 92), r.uniform(.035, .12); q = (np.abs((x - a + A / 2) % A - A / 2) / w) ** 2 + ((yy - b) / h) ** 2; cr = np.maximum(cr, suave(1.15, .45, q) * r.uniform(.35, .9))
    su = sum(np.exp(-((fila - (c + .012 * rgen(200)[0][None])) / .010) ** 2) * suave(-.6, .8, rgen(160)[0])[None] for c in r.uniform(.62, .90, 3))
    c0, c1, c2, c3, c4 = (lin(rgb(h)) for h in TONO[color]); vio = r.uniform(.86, 1.14, 3) ** .5; C = c0 * suave(.35, .85, fila)[..., None] + c1 * (1 - suave(.35, .85, fila))[..., None]; centro = (suave(.42 + r.uniform(-.1, .1), .08, fila + F * .035) * r.uniform(.55, 1))[..., None]; C = C * (1 - centro) + c2 * centro
    C = C * vio * (.42 + 1.0 * hilos[..., None]); C = C + (c3 - C) * (np.clip(hilos - .60, 0, 1) * 1.15)[..., None]; C = C + (c3 * .95 - C) * (col * .42)[..., None]; C = C * (1 - .62 * cr[..., None]) * (1 - .20 * np.clip(su, 0, 1)[..., None])
    if r.random() < .35:      # pecas del iris
        for _ in range(int(r.integers(1, 4))): a, b, w = r.uniform(0, A), r.uniform(.4, .85), r.uniform(14, 34); q = (np.abs((x - a + A / 2) % A - A / 2) / w) ** 2 + ((yy - b) / .022) ** 2; C = C + (lin(rgb('#5a3517')) - C) * (np.exp(-q) * .6)[..., None]
    ori = suave(.80, 1.0, fila + .02 * rgen(60)[0][None])[..., None]; C = C * (1 - ori) + c4 * ori; C *= (1 - .55 * suave(.07, 0, fila))[..., None]
    g = (np.arange(L) + .5) / L - .5; X, Y = np.meshgrid(g, g); rr = np.hypot(X, Y); ro = (rr - pupila) / (.455 - pupila); an_ = (np.arctan2(Y, X) / (2 * np.pi) % 1) * A; q = [np.clip(ro, 0, 1) * (R - 1), an_]; S = np.stack([map_coordinates(np.c_[C[..., k], C[:, :1, k]], q, order=1, mode='nearest') for k in range(3)], 2)
    p = suave(pupila + .006, pupila - .006, rr)[..., None]; S = S * (1 - p) + .0006 * p; return (np.clip(S, 0, 1) ** (1 / 2.2) * 255).round().astype('u1')


if __name__ == '__main__':
    o = Image.new('RGB', (7 * 300, 2 * 300))
    for i, c in enumerate(TONO): o.paste(Image.fromarray(iris(i, c)).resize((300, 300), Image.LANCZOS), (i % 7 * 300, i // 7 * 300))
    o.save(sys.argv[1], quality=94)
