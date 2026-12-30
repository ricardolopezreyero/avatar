# RLR · Prepara las texturas para el navegador: tamaño, peso y retoque de piel — Ricardo López Reyero
"""python3 texturas.py CARPETA_ORIGINALES SALIDA"""
import sys, os, numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter
_RLR = "Ricardo López Reyero"
S, T = sys.argv[1], sys.argv[2]; os.makedirs(T, exist_ok=True)
CEJA = os.environ.get('CEJA', 'Eyebrows_M_Natural_CardsAtlas_Attribute')
LUNARES = [(.487, .447, .034), (.42, .45, .03), (.57, .45, .03), (.5, .20, .10)]  # u, v, radio: manchitas que distraen (nariz, mejillas, frente)
L = [('T_Head_LOD1_BC', 2048, 'cara_c', 95), ('T_Head_LOD1_N', 4096, 'cara_n', 90), ('T_Head_LOD1_SRMF', 2048, 'cara_r', 80), ('T_Body_BC', 4096, 'cuerpo_c', 90), ('T_Body_N', 4096, 'cuerpo_n', 88), ('T_Body_SRMF', 4096, 'cuerpo_r', 80), ('T_EyeIrisL_BC', 1024, 'iris', 93), ('T_EyeScleraL_BC', 1024, 'esclera', 92), ('T_Teeth_BC', 1024, 'dientes_c', 88), ('T_Teeth_N', 1024, 'dientes_n', 85), ('Hair_L_Straight_CardsAtlas_Attribute', 2048, 'pelo', 92), (CEJA, 2048, 'cejas', 90), ('T_Eyelashes_L_Curl_Coverage', 2048, 'pestanas', 88), ('T_SkinMicro3_N', 1024, 'micro_n', 88), ('DG_bodyShapeB_Shirt_Normal', 4096, 'shirt_n', 88), ('DG_bodyShapeB_Shirt_AO', 2048, 'shirt_ao', 85), ('DG_bodyShapeB_Short_Normal', 2048, 'short_n', 88), ('DG_bodyShapeB_Short_AO', 2048, 'short_ao', 85), ('micro_knit_front_N', 1024, 'punto_n', 85), ('micro_weave_plain_normal', 1024, 'tela_n', 85)]


def limpia(i):
    """Quita lo oscuro que resalta contra su alrededor, sin borrar el poro."""
    n = i.size[0]
    for u, v, r in LUNARES:
        x, y, k = int(u * n), int(v * n), int(r * n); c = i.crop((x - k, y - k, x + k, y + k)); a = np.asarray(c, float); b = np.asarray(c.filter(ImageFilter.MedianFilter(31)).filter(ImageFilter.GaussianBlur(5)), float)
        d = np.clip((b - a).mean(2) / 9 - .35, 0, 1); d = np.asarray(Image.fromarray((d * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2)), float)[..., None] / 255
        g = np.hypot(*np.mgrid[-1:1:2j * k, -1:1:2j * k])[..., None]; d = d * np.clip((1 - g) * 5, 0, 1); i.paste(Image.fromarray((a * (1 - d) + b * d).clip(0, 255).astype('uint8')), (x - k, y - k))
    return i



def suave(a, m, r):
    """Desenfoque que sólo promedia dentro de la máscara (no se mete el color de afuera)."""
    g = lambda x: gaussian_filter(x.astype('float32'), r)
    d = g(m) + 1e-4; return np.stack([g(a[..., k] * m) / d for k in range(3)], 2)


def cuerpo(i, srmf, cuello):
    """Piel tersa y pareja: casi un solo tono, con un poco del color real de cada zona y casi nada de grano. Uñas rosadas y claras."""
    n = i.size[0]; e = np.asarray(srmf.resize((n, n), Image.BILINEAR), float) / 255; una = (e[..., 0] > .90) & (e[..., 1] < .62); tela = np.asarray(Image.fromarray((e[..., 1] > .9).astype('uint8') * 255).filter(ImageFilter.MaxFilter(9))) > 0
    a = np.asarray(i, float); gris = np.ptp(a, axis=2) < 25; piel = ~gris & ~una
    c = 1024; P = np.asarray(Image.fromarray(a.astype('uint8')).resize((c, c), Image.BOX), float); m = np.asarray(Image.fromarray((piel * 255).astype('uint8')).resize((c, c), Image.BOX), float) / 255; m = (m > .98) * 1.
    lejos, cerca = suave(P, m, 60), suave(P, m, 7); medio = np.median(P[m > 0], 0); T = medio + (lejos - medio) * .22 + (cerca - lejos) * .16; T += np.array(cuello) - medio
    B = np.stack([np.asarray(Image.fromarray(T[..., k].astype('float32'), 'F').resize((n, n), Image.BICUBIC), float) for k in range(3)], 2)
    fino = a - np.asarray(i.filter(ImageFilter.GaussianBlur(3)), float); B += fino * .22 * piel[..., None]
    u = Image.fromarray((una * 255).astype('uint8')).filter(ImageFilter.MedianFilter(5)); den = np.asarray(u.filter(ImageFilter.GaussianBlur(1.6)), float)[..., None] / 255; aro = np.asarray(u.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2)), float)[..., None] / 255 * (1 - den)
    B *= 1 - .13 * aro; adentro = np.asarray(u.filter(ImageFilter.GaussianBlur(9)), float)[..., None] / 255; rosa = np.array([236, 190, 183]) + (adentro - .7) * np.array([-10, -26, -24]); B = B * (1 - den) + rosa * den
    B[gris] = a[gris]; R = e.copy(); R[..., 1] = np.where(tela, R[..., 1], .54 + (R[..., 1] - .54) * .35); cerca_una = np.asarray(u.filter(ImageFilter.MaxFilter(25)), float) > 0; R[..., 1][cerca_una] = .5; R[..., 1] = R[..., 1] * (1 - den[..., 0]) + .20 * den[..., 0]
    return Image.fromarray(B.clip(0, 255).astype('uint8')), Image.fromarray((R[..., :3] * 255).clip(0, 255).astype('uint8'))


def rostro(i):
    """Quita manchas y rojeces de la cara; respeta labios, párpados y todo lo que tenga borde marcado."""
    a = np.asarray(i, float); b = np.asarray(i.filter(ImageFilter.GaussianBlur(26)), float); d = np.abs(b - a).max(2); k = np.clip(1 - (d - 7) / 9, 0, 1); k = np.asarray(Image.fromarray((k * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(3)), float)[..., None] / 255
    fino = a - np.asarray(i.filter(ImageFilter.GaussianBlur(2.5)), float); return Image.fromarray((a * (1 - k * .88) + (b + fino * .4) * k * .88).clip(0, 255).astype('uint8'))


abre = lambda n: Image.open(f'{S}/{n}.webp').convert('RGB')
CARA = rostro(limpia(abre('T_Head_LOD1_BC'))); w = CARA.size[0]; CUELLO = np.median(np.asarray(CARA.crop((int(.42 * w), int(.80 * w), int(.58 * w), int(.88 * w))), float).reshape(-1, 3), 0)
t = np.clip((np.mgrid[0:w, 0:w][0] / w - .74) / .12, 0, 1)[..., None]; q = np.asarray(CARA, float); t = t * gaussian_filter((np.ptp(q, axis=2) > 26) * 1., 1)[..., None]; CARA = Image.fromarray((q * (1 - t) + CUELLO * t).clip(0, 255).astype('uint8'))  # el pecho, del mismo tono que el cuerpo
CUERPO, CUERPO_R = cuerpo(abre('T_Body_BC'), abre('T_Body_SRMF'), CUELLO); LISTAS = dict(cara_c=CARA, cuerpo_c=CUERPO, cuerpo_r=CUERPO_R); print('cuello', CUELLO)
for n, s, o, q in L:
    i = LISTAS.get(o) or abre(n)
    if i.size[0] != s: i = i.resize((s, s), Image.LANCZOS)
    i.save(f'{T}/{o}.webp', quality=q, method=4)
