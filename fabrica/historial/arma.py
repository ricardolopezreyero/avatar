# RLR · Avatar: arma las fotos del historial y las dos hojas de comparación — Ricardo López Reyero
#   python3 arma.py      (lee f/*.png de viejas.cjs y ocho.cjs; escribe web/historial/fotos)
from PIL import Image, ImageDraw, ImageFont
import os
_RLR = "Ricardo López Reyero"
F, O = '/tmp/avatar-publica/hist/f/', '/tmp/avatar-publica/x/web/historial/fotos/'
os.makedirs(O, exist_ok=True)
# (archivo, nombre, cuerpo, rostro, recorte del cuerpo, recorte del rostro); recortes en fracción: x, y, ancho (siempre 3:4)
TODO = (0, 0, 1); LEJOS = (.175, .135, .65)
L = [('1', 'Versión 1', 'v1_Cuerpo entero', 'v1_Rostro', TODO, (.20, .21, .66)), ('2', 'Versión 2', 'v2_cuerpo', 'v2_rostro', TODO, TODO), ('3', 'Versión 3', 'v3_cuerpo', 'v3_rostro', TODO, TODO), ('4', 'Versión 4', 'v4_cuerpo', 'v4_rostro', TODO, TODO),
     ('5', 'Versión 5', 'v5_cuerpo', 'v5_rostro', TODO, TODO), ('5-hombre', 'Primer hombre', 'h1_cuerpo', 'h1_rostro', TODO, TODO), ('5-hombre-de-cerca', 'Hombre de cerca', 'h1c_Cuerpo', 'h1c_Cara', LEJOS, TODO), ('6', 'Versión 6', 'm1_Cuerpo', 'm1_Cara', LEJOS, TODO), ('7', 'Versión 7', 'v7_Cuerpo', 'v7_Cara', LEJOS, TODO), ('8-mujer', 'Versión 8', 'v8_cuerpo', 'v8_rostro', TODO, TODO), ('8-hombre', 'Versión 8, hombre', 'h8_cuerpo', 'h8_rostro', TODO, TODO), ('9', 'Versión 9', 'v9_Cuerpo', 'v9_Cara', LEJOS, TODO)]
def parte(n, c, w, h):
    im = Image.open(F + n + '.png').convert('RGB'); W, H = im.size; x, y, a = c
    return im.crop((round(x * W), round(y * H), round((x + a) * W), round((y + a) * H))).resize((w, h), Image.LANCZOS)
for id, nombre, cu, ro, a, b in L:
    im = Image.new('RGB', (2400, 1600)); im.paste(parte(cu, a, 1200, 1600), (0, 0)); im.paste(parte(ro, b, 1200, 1600), (1200, 0))
    im.save(O + 'avatar-version-%s.jpg' % id, quality=90, optimize=True); im.resize((1440, 960), Image.LANCZOS).save(O + 'avatar-version-%s.webp' % id, quality=84)
letra = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 34)
for hoja, ids in (('mujeres', ['1', '2', '3', '4', '5', '6', '7', '8-mujer', '9']), ('hombres', ['5-hombre', '5-hombre-de-cerca', '8-hombre'])):
    S = [x for x in L if x[0] in ids]; w, h = 480, 640; im = Image.new('RGB', (w * len(S), h * 2 + 70), '#1b2227'); d = ImageDraw.Draw(im)
    for i, (id, nombre, cu, ro, a, b) in enumerate(S): d.text((i * w + 18, 16), nombre, font=letra, fill='#f4f2ed'); im.paste(parte(ro, b, w, h), (i * w, 70)); im.paste(parte(cu, a, w, h), (i * w, 70 + h))
    im.save(O + 'avatar-comparacion-%s.jpg' % hoja, quality=90, optimize=True); im.save(O + 'avatar-comparacion-%s.webp' % hoja, quality=82)
