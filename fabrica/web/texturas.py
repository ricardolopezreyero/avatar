# RLR · Prepara las texturas para el navegador: tamaño, peso y retoque de piel — Ricardo López Reyero
"""python3 texturas.py CARPETA_ORIGINALES SALIDA"""
import sys, os, numpy as np
from PIL import Image, ImageFilter
_RLR = "Ricardo López Reyero"
S, T = sys.argv[1], sys.argv[2]; os.makedirs(T, exist_ok=True)
LUNARES = [(.5, .493, .012)]  # u, v, radio: manchitas que distraen (punta de la nariz)
L = [('T_Head_LOD1_BC', 2048, 'cara_c', 95), ('T_Head_LOD1_N', 4096, 'cara_n', 90), ('T_Head_LOD1_SRMF', 2048, 'cara_r', 80), ('T_Body_BC', 4096, 'cuerpo_c', 90), ('T_Body_N', 4096, 'cuerpo_n', 88), ('T_Body_SRMF', 2048, 'cuerpo_r', 70), ('T_EyeIrisL_BC', 1024, 'iris', 93), ('T_EyeScleraL_BC', 1024, 'esclera', 92), ('T_Teeth_BC', 1024, 'dientes_c', 88), ('T_Teeth_N', 1024, 'dientes_n', 85), ('Hair_L_Straight_CardsAtlas_Attribute', 2048, 'pelo', 92), ('Eyebrows_M_Natural_CardsAtlas_Attribute', 2048, 'cejas', 90), ('T_Eyelashes_L_Curl_Coverage', 2048, 'pestanas', 88), ('T_SkinMicro3_N', 1024, 'micro_n', 88), ('DG_bodyShapeB_Shirt_Normal', 4096, 'shirt_n', 88), ('DG_bodyShapeB_Shirt_AO', 2048, 'shirt_ao', 85), ('DG_bodyShapeB_Short_Normal', 2048, 'short_n', 88), ('DG_bodyShapeB_Short_AO', 2048, 'short_ao', 85), ('micro_knit_front_N', 1024, 'punto_n', 85), ('micro_weave_plain_normal', 1024, 'tela_n', 85)]


def limpia(i):
    """Quita lo oscuro que resalta contra su alrededor, sin borrar el poro."""
    n = i.size[0]
    for u, v, r in LUNARES:
        x, y, k = int(u * n), int(v * n), int(r * n); c = i.crop((x - k, y - k, x + k, y + k)); a = np.asarray(c, float); b = np.asarray(c.filter(ImageFilter.MedianFilter(31)).filter(ImageFilter.GaussianBlur(5)), float)
        d = np.clip((b - a).mean(2) / 9 - .35, 0, 1); d = np.asarray(Image.fromarray((d * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2)), float)[..., None] / 255
        g = np.hypot(*np.mgrid[-1:1:2j * k, -1:1:2j * k])[..., None]; d = d * np.clip((1 - g) * 5, 0, 1); i.paste(Image.fromarray((a * (1 - d) + b * d).clip(0, 255).astype('uint8')), (x - k, y - k))
    return i


for n, s, o, q in L:
    i = Image.open(f'{S}/{n}.webp').convert('RGB')
    if n == 'T_Head_LOD1_BC': i = limpia(i)
    if i.size[0] != s: i = i.resize((s, s), Image.LANCZOS)
    i.save(f'{T}/{o}.webp', quality=q, method=4)
