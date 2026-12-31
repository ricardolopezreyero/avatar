# RLR · El hombre para la web, de principio a fin: cuerpo, ropa, gestos, pelo corto, piel limpia y ojos — Ricardo López Reyero
"""python3 arma_hombre.py FICHA.json MOLDE_HOMBRE MOLDE_MUJER DATOS SALIDA/
MOLDE_HOMBRE: lo que sale de Unreal (ue/ con cara.glb, cuerpo.glb, gestos/ y fotos; posturas/; pieles *_bc, *_n, *_srmf; las tarjetas del pelo y su textura).
DATOS: web/cinco/datos (dientes, blanco del ojo, pestañas y tela son los mismos de todas). En SALIDA queda completo: es la raíz para todos los hombres."""
import sys, os, json, glob, shutil, subprocess, time, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ); os.environ['HOMBRE'] = '1'
from comun import lee, de_ella
_RLR = "Ricardo López Reyero"; t0 = time.time(); FICHA, MO, ELLA, DA, SAL = sys.argv[1:6]; F = json.load(open(FICHA)); PZ = SAL + '/.piezas'; os.makedirs(PZ, exist_ok=True); os.makedirs(SAL + '/t', exist_ok=True); py = sys.executable
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); corre = lambda *a: subprocess.run([py, *a], check=True); PELO = glob.glob(MO + '/Hair_*_LOD0.glb')[0]
for n in ('cara', 'cuerpo'): shutil.copy(f'{MO}/ue/{n}.glb', PZ)
foto = lambda n: Image.open(f'{MO}/{n}.png').convert('RGB'); guarda = lambda im, n, q=90: im.save(f'{SAL}/t/{n}.webp', quality=q, method=4)


def limpia(I):
    """Quita lunares y manchas de la cara sin tocar cejas, ojos, labios ni barba: sólo donde alrededor todo es piel lisa."""
    from scipy.ndimage import median_filter
    a = np.asarray(I.convert('RGB'), 'f4'); L = a.shape[0]; g = a.mean(2); r = max(9, L // 90 | 1); med = lambda x: np.asarray(Image.fromarray(median_filter(x[::2, ::2], r)).resize((L, L), Image.BILINEAR)); m = med(g)
    osc = np.clip((m - g - 4) / 7, 0, 1); grano = gaussian_filter((g - gaussian_filter(g, 3)) ** 2, 14) ** .5; liso = np.clip(1 - (grano - 2.6) / 1.4, 0, 1); borde = gaussian_filter(np.hypot(*np.gradient(gaussian_filter(m, 4))), 6); piel = liso * np.clip(1 - (borde - .22) / .2, 0, 1) * np.clip((m - 85) / 25, 0, 1)
    k = gaussian_filter(np.asarray(Image.fromarray((osc * piel * 255).astype('u1')).filter(ImageFilter.MaxFilter(7)), 'f4') / 255, 2)[..., None]; M = np.stack([med(a[..., c]) for c in range(3)], 2); print('manchas quitadas %.2f %%' % (100 * (k > .5).mean())); a = a * (1 - k) + M * k
    b = np.stack([gaussian_filter(a[..., c], 26) for c in range(3)], 2); d = np.abs(b - a).max(2); q = gaussian_filter(np.clip(1 - (d - 7) / 9, 0, 1) * liso, 4)[..., None] * .6; fino = a - np.stack([gaussian_filter(a[..., c], 2.5) for c in range(3)], 2)      # y empareja el tono, con su poro
    return Image.fromarray((a * (1 - q) + (b + fino) * q).clip(0, 255).astype('u1'))


def cara(): corre(AQ + '/hornea.py', PZ + '/cara.glb', MO + '/ue', PZ + '/cara_u.png'); a = limpia(Image.open(PZ + '/cara_u.png')); guarda(a, 'cara_u'); return np.asarray(a.resize((1024, 1024), Image.BOX), float) / 255


def cuerpo():
    """La piel del cuerpo, pareja y casi sin lunares; uñas y tela como vienen."""
    a = np.asarray(foto('cuerpo_bc'), 'f4'); g = lambda x, r: np.stack([gaussian_filter(x[..., c], r) for c in range(3)], 2); s = foto('cuerpo_srmf'); e = np.asarray(s, 'f4') / 255; piel = ((np.ptp(a, axis=2) > 25) & (e[..., 0] < .9)).astype('f4'); m = gaussian_filter(piel, 1.5)[..., None]
    n = lambda r: g(a * piel[..., None], r) / (gaussian_filter(piel, r) + 1e-3)[..., None]; lejos, cerca, chico = n(60), n(9), n(1.5); b = lejos * .45 + cerca * .55 + np.clip(a - chico, -7, 7) * .6; o = a * (1 - m) + b * m; guarda(Image.fromarray(o.clip(0, 255).astype('u1')), 'cuerpo_c'); guarda(s, 'cuerpo_r', 82); guarda(foto('cuerpo_n'), 'cuerpo_n', 90); return o / 255


def ojos():
    a = np.asarray(Image.open(DA + '/t/iris.webp').convert('RGB'), float) / 255; g = a.mean(2); d = np.hypot(*(np.mgrid[0:len(g), 0:len(g)] / len(g) - .5)); k = (d < .44) & (d > .2); g = np.clip((g / np.median(g[k])), 0, 2.4)[..., None]; c0, c1 = np.array(F['web']['iris']) / 255., np.array(F['web']['iris_centro']) / 255.; m = (np.clip((.24 - d) / .12, 0, 1) ** 1.5)[..., None] * .55
    guarda(Image.fromarray((255 * np.clip((c0 * (1 - m) + c1 * m) * g ** .8, 0, 1)).astype('u1')), 'iris', 93)


def otras():
    for n, o, q in (('cara_bc', 'cara_c', 93), ('cara_n', 'cara_n', 90), ('cara_srmf', 'cara_r', 82)): guarda(foto(n), o, q)
    for n in ('esclera', 'dientes_c', 'dientes_n', 'micro_n', 'tela_n', 'pestanas'): shutil.copy(f'{DA}/t/{n}.webp', f'{SAL}/t/')
    corre(AQ + '/pelo_corto.py', MO + '/pelo_attr.png', PELO, SAL + '/t/pelo.webp')


with ThreadPoolExecutor(5) as T: c, b, *r = T.submit(cara), T.submit(cuerpo), T.submit(ojos), T.submit(otras), T.submit(corre, AQ + '/cinco.py', PZ, MO + '/ue/gestos', MO + '/posturas', PELO, SAL); c, b = c.result(), b.result(); [q.result() for q in r]
# el cuerpo toma el tono de su cara (frente y pómulos, sin barba ni sombra, contra el antebrazo, que nunca lleva tela), con la misma cuenta que en el molde de mujer da 1
def par(cara, foto, cuerpo_, piel, al):
    C, B = lee(cara)[1][0], lee(cuerpo_)[1][0]; x, y, z = C['POSITION'].T; y = al(y); yb = al(B['POSITION'][:, 1]); med = lambda im, uv: np.median(lin(im[(uv[:, 1] % 1 * (len(im) - 1)).astype(int), (uv[:, 0] % 1 * (len(im) - 1)).astype(int)]), 0)
    return med(foto, C['TEXCOORD_0'][(z > .05) & (((y > 1.612) & (y < 1.632) & (abs(x) > .035) & (abs(x) < .055)) | ((y > 1.675) & (y < 1.69) & (abs(x) < .03)))]) / med(piel, B['TEXCOORD_0'][(yb > 1.08) & (yb < 1.19) & (abs(B['POSITION'][:, 0]) > .31)])


de = lambda n: np.asarray(Image.open(f'{DA}/t/{n}.webp').convert('RGB'), float) / 255; tono = (par(PZ + '/cara.glb', c, PZ + '/cuerpo.glb', b, de_ella) / par(ELLA + '/cara.glb', de('cara_u'), ELLA + '/cuerpo.glb', de('cuerpo_c'), lambda q: q)).round(3).tolist(); print('tono del cuerpo', tono)
json.dump(dict(autor='RLR · Ricardo López Reyero', version=F['version'], nombre=F['nombre'], sexo='hombre', tono_cuerpo=tono, **{k: F['web'][k] for k in ('pelo', 'ojo') if k in F['web']}), open(SAL + '/ella.json', 'w'), ensure_ascii=False, indent=1); shutil.rmtree(PZ); print('listo en %.0f s' % (time.time() - t0))
