# RLR · El hombre para la web, de principio a fin: cuerpo, ropa, gestos, pelo corto, piel limpia y ojos — Ricardo López Reyero
"""python3 arma_hombre.py FICHA.json MOLDE_HOMBRE MOLDE_MUJER DATOS SALIDA/
MOLDE_HOMBRE: lo que sale de Unreal (ue/ con cara.glb, cuerpo.glb, gestos/ y fotos; posturas/; pieles *_bc, *_n, *_srmf; las tarjetas del pelo y su textura).
Si la ficha trae «molde», es uno de la serie: sólo sale lo suyo (cara, gestos, piel, ojos, pelo y tono) y lo demás es del H1, que está en DATOS/hombre.
DATOS: web/cinco/datos (dientes, blanco del ojo, pestañas y tela son los mismos de todas). En SALIDA queda completo: es la raíz para todos los hombres."""
import sys, os, json, glob, shutil, subprocess, time, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ); os.environ['HOMBRE'] = '1'
from comun import lee, de_ella
_RLR = "Ricardo López Reyero"; t0 = time.time(); FICHA, MO, ELLA, DA, SAL = sys.argv[1:6]; F = json.load(open(FICHA)); PZ = SAL + '/.piezas'; os.makedirs(PZ, exist_ok=True); os.makedirs(SAL + '/t', exist_ok=True); py = sys.executable
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); corre = lambda *a: subprocess.run([py, *a], check=True); SERIE = 'molde' in F; PELO = F['peinado'].get('malla') if SERIE else glob.glob(MO + '/Hair_*_LOD0.glb')[0]; os.environ['ESPEJO'] = str(int(SERIE and F['peinado']['espejo']))
if 'receta' in F:      # uno de los cien peinados: se hace aquí mismo, para que lo largo caiga sobre sus hombros
    import cien_peinados as cp, peina; PELO = PZ + '/tarjetas.npz'; os.environ['ESPEJO'] = '0'; np.savez(PELO, **cp.malla(F['receta'], F['peinados'], peina.Bulto([(q['POSITION'].astype(float), q['I'].reshape(-1, 3)) for q in (lee(f'{MO}/ue/{n}.glb')[1][0] for n in ('cara', 'cuerpo'))], np.random.default_rng(3))))
CARA = F['cara'] if SERIE else MO      # de dónde sale su forma y su piel
for n in ('cara', 'cuerpo'): shutil.copy(f'{MO}/ue/{n}.glb', PZ)
if os.path.exists(CARA + '/forma.npz'): shutil.copy(CARA + '/forma.npz', PZ)      # la hace amolda.py
foto = lambda n: Image.open(f'{MO}/{n}.png').convert('RGB'); guarda = lambda im, n, q=90: im.save(f'{SAL}/t/{n}.webp', quality=q, method=4)


def limpia(I):
    """Quita lunares y manchas de la cara sin tocar cejas, ojos, labios ni barba: sólo donde alrededor todo es piel lisa."""
    from scipy.ndimage import median_filter
    a = np.asarray(I.convert('RGB'), 'f4'); L = a.shape[0]; g = a.mean(2); r = max(9, L // 90 | 1); med = lambda x: np.asarray(Image.fromarray(median_filter(x[::2, ::2], r)).resize((L, L), Image.BILINEAR)); m = med(g)
    osc = np.clip((m - g - 4) / 7, 0, 1); grano = gaussian_filter((g - gaussian_filter(g, 3)) ** 2, 14) ** .5; liso = np.clip(1 - (grano - 2.6) / 1.4, 0, 1); borde = gaussian_filter(np.hypot(*np.gradient(gaussian_filter(m, 4))), 6); piel = liso * np.clip(1 - (borde - .22) / .2, 0, 1) * np.clip((m - 85) / 25, 0, 1)
    k = gaussian_filter(np.asarray(Image.fromarray((osc * piel * 255).astype('u1')).filter(ImageFilter.MaxFilter(7)), 'f4') / 255, 2)[..., None]; M = np.stack([med(a[..., c]) for c in range(3)], 2); print('manchas quitadas %.2f %%' % (100 * (k > .5).mean())); a = a * (1 - k) + M * k
    b = np.stack([gaussian_filter(a[..., c], 26) for c in range(3)], 2); d = np.abs(b - a).max(2); q = gaussian_filter(np.clip(1 - (d - 7) / 9, 0, 1) * liso, 4)[..., None] * .6; fino = a - np.stack([gaussian_filter(a[..., c], 2.5) for c in range(3)], 2)      # y empareja el tono, con su poro
    return Image.fromarray((a * (1 - q) + (b + fino) * q).clip(0, 255).astype('u1'))


def cara():
    if os.path.exists(CARA + '/cara_piel.png'): a = Image.open(CARA + '/cara_piel.png').convert('RGB'); guarda(a, 'cara_u', 92); return np.asarray(a.resize((1024, 1024), Image.BOX), float) / 255      # la piel de la cara cuidada de cerca, ya limpia (amolda_piel.py)
    corre(AQ + '/hornea.py', PZ + '/cara.glb', MO + '/ue', PZ + '/cara_u.png'); a = limpia(Image.open(PZ + '/cara_u.png')); guarda(a, 'cara_u'); return np.asarray(a.resize((1024, 1024), Image.BOX), float) / 255


def cuerpo():
    if SERIE: return np.asarray(Image.open(DA + '/hombre/t/cuerpo_c.webp').convert('RGB'), float) / 255
    """La piel del cuerpo, pareja y casi sin lunares; uñas y tela como vienen."""
    a = np.asarray(foto('cuerpo_bc'), 'f4'); g = lambda x, r: np.stack([gaussian_filter(x[..., c], r) for c in range(3)], 2); s = foto('cuerpo_srmf'); e = np.asarray(s, 'f4') / 255; piel = ((np.ptp(a, axis=2) > 25) & (e[..., 0] < .9)).astype('f4'); m = gaussian_filter(piel, 1.5)[..., None]
    n = lambda r: g(a * piel[..., None], r) / (gaussian_filter(piel, r) + 1e-3)[..., None]; lejos, cerca, chico = n(60), n(9), n(1.5); b = lejos * .45 + cerca * .55 + np.clip(a - chico, -7, 7) * .6; o = a * (1 - m) + b * m; o *= varia(o.shape[0]); guarda(Image.fromarray(o.clip(0, 255).astype('u1')), 'cuerpo_c'); guarda(s, 'cuerpo_r', 82); guarda(foto('cuerpo_n'), 'cuerpo_n', 90); return o / 255


def varia(L):
    """La piel no es de un solo tono: nudillos, codos, rodillas y talones más rojizos; la cara de adentro del brazo, más clara; y una que otra mancha apenas distinta."""
    sys.path.insert(0, AQ + '/../movimientos'); import pasa as mv; from hornea import pinta
    b = lee(PZ + '/cuerpo.glb')[1][0]; R = mv.desde_glb(PZ + '/cuerpo.glb', PZ + '/cara.glb').astype(float); I = mv.I; V, N = b['POSITION'].astype(float), b['NORMAL'][:, :3].astype(float); T = b['I'].reshape(-1, 3).astype(np.int64); r = np.zeros(len(V)); cl = np.zeros(len(V)); cerca = lambda c, s: np.exp(-(((V - c) / s) ** 2).sum(1)); hs = lambda h, l: R[I[h + '_' + l]]
    for l, sg in (('l', 1), ('r', -1)):
        at, ad = N[:, 2] < .1, N[:, 2] > -.1; lado = V[:, 0] * sg > 0; r += lado * (.55 * cerca(hs('lowerarm', l) + [0, 0, -.03], .035) * at + .42 * cerca(hs('calf', l) + [0, -.01, .045], [.045, .05, .04]) * ad + .55 * cerca(hs('foot', l) + [0, -.055, -.045], [.04, .04, .05]) + .35 * cerca(hs('ball', l) + [0, 0, .035], [.05, .03, .04]))
        for d in ('index', 'middle', 'ring', 'pinky'): r += .5 * cerca(hs(d + '_01', l), .010) + .42 * cerca(hs(d + '_02', l), .008) + .35 * cerca(hs(d + '_03', l), .008)
        e = hs('hand', l) - hs('upperarm', l); e /= np.linalg.norm(e); brazo = lado * np.clip((np.abs(V[:, 0]) - .19) / .03, 0, 1) * np.clip((hs('hand', l)[0] * sg - np.abs(V[:, 0])) / .03, 0, 1); cl += brazo * np.clip(-(N[:, 0] * sg) * .8 - N[:, 1] * .3, 0, 1)
    U = b['TEXCOORD_0'].astype(float) % 1; n = 1024; zb, ix = np.full((n, n), 1e9), np.zeros((n, n, 3)); ix[..., 0] = -1; pinta(T, U * n, np.zeros(len(U)), n, n, zb, ix); m = ix[..., 0] >= 0; t = T[ix[m][:, 0].astype(int)]; w = np.c_[ix[m][:, 1], ix[m][:, 2], 1 - ix[m][:, 1] - ix[m][:, 2]]; M = np.zeros((n, n, 2)); M[m] = (np.c_[r, cl][t] * w[..., None]).sum(1)
    from scipy.ndimage import distance_transform_edt as edt
    M = M[tuple(edt(~m, return_distances=False, return_indices=True))]; rg = np.random.default_rng(7); f = sum(gaussian_filter(rg.standard_normal((n, n)), s) * s * k for s, k in ((40, 1.), (14, .7))); M = np.dstack([gaussian_filter(M[..., 0], 2) + .05 * f, gaussian_filter(M[..., 1], 4)]); M = np.dstack([np.asarray(Image.fromarray(M[..., i].astype('f4')).resize((L, L), Image.BILINEAR)) for i in (0, 1)])
    return (1 + M[..., :1] * np.array([.03, -.13, -.13]) + M[..., 1:] * np.array([.045, .055, .065])).astype('f4')


def ojos():
    if 'ojo_dibujo' in F['web']: import iris as ir; return Image.fromarray(ir.iris(F['version'], F['web']['ojo_dibujo'])).save(SAL + '/t/iris.webp', quality=95)      # el suyo, fibra por fibra
    a = np.asarray(Image.open(DA + '/t/iris.webp').convert('RGB'), float) / 255; g = a.mean(2); d = np.hypot(*(np.mgrid[0:len(g), 0:len(g)] / len(g) - .5)); k = (d < .44) & (d > .2); g = np.clip((g / np.median(g[k])), 0, 2.4)[..., None]; c0, c1 = np.array(F['web']['iris']) / 255., np.array(F['web']['iris_centro']) / 255.; m = (np.clip((.24 - d) / .12, 0, 1) ** 1.5)[..., None] * .55
    guarda(Image.fromarray((255 * np.clip((c0 * (1 - m) + c1 * m) * g ** .8, 0, 1)).astype('u1')), 'iris', 93)


def otras():
    if 'receta' in F: return shutil.copy(f"{F['peinados']}/pelo/ok/{F['receta']['de']}.webp", SAL + '/t/pelo.webp')
    if SERIE: return corre(AQ + '/pelo_corto.py', F['peinado']['foto'], PELO, SAL + '/t/pelo.webp')
    for n, o, q in (('cara_bc', 'cara_c', 93), ('cara_n', 'cara_n', 90), ('cara_srmf', 'cara_r', 82)): guarda(foto(n), o, q)
    for n in ('esclera', 'dientes_c', 'dientes_n', 'micro_n', 'tela_n', 'pestanas'): shutil.copy(f'{DA}/t/{n}.webp', f'{SAL}/t/')
    corre(AQ + '/pelo_corto.py', MO + '/pelo_attr.png', PELO, SAL + '/t/pelo.webp')


with ThreadPoolExecutor(5) as T: c, b, *r = T.submit(cara), T.submit(cuerpo), T.submit(ojos), T.submit(otras), T.submit(corre, AQ + '/cinco.py', PZ, MO + '/ue/gestos', MO + '/posturas', PELO, SAL); c, b = c.result(), b.result(); [q.result() for q in r]
# el cuerpo toma el tono de su cara (frente y pómulos, sin barba ni sombra, contra el antebrazo, que nunca lleva tela), con la misma cuenta que en el molde de mujer da 1
def par(cara, foto, cuerpo_, piel, al):
    C, B = lee(cara)[1][0], lee(cuerpo_)[1][0]; x, y, z = C['POSITION'].T; y = al(y); yb = al(B['POSITION'][:, 1]); med = lambda im, uv: np.median(lin(im[(uv[:, 1] % 1 * (len(im) - 1)).astype(int), (uv[:, 0] % 1 * (len(im) - 1)).astype(int)]), 0)
    return med(foto, C['TEXCOORD_0'][(z > .05) & (((y > 1.612) & (y < 1.632) & (abs(x) > .035) & (abs(x) < .055)) | ((y > 1.675) & (y < 1.69) & (abs(x) < .03)))]) / med(piel, B['TEXCOORD_0'][(yb > 1.08) & (yb < 1.19) & (abs(B['POSITION'][:, 0]) > .31)])


if not SERIE and os.path.exists(MO + '/cara_piel_sola.png'):      # el cuello: la misma piel de la cara, llevada al tono del cuerpo ahí donde se juntan
    from scipy.spatial import cKDTree
    q = np.asarray(Image.open(MO + '/cara_piel_sola.png').convert('RGB').resize((2048, 2048)), float) / 255; k, B = lee(PZ + '/cara.glb')[1][0], lee(PZ + '/cuerpo.glb')[1][0]; bajo = k['POSITION'][:, 1] < 1.50; junto = cKDTree(k['POSITION'][bajo]).query(B['POSITION'])[0] < .03; px = lambda im, uv: lin(im[(uv[:, 1] % 1 * (len(im) - 1)).astype(int), (uv[:, 0] % 1 * (len(im) - 1)).astype(int)]); g = np.median(px(b, B['TEXCOORD_0'][junto]), 0) / np.median(px(q, k['TEXCOORD_0'][bajo]), 0); v = lin(q) * g * [1.08 / 1.09, 1.02 / 1.03, 1]; guarda(Image.fromarray((255 * np.clip(np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - .055), 0, 1)).astype('u1')), 'cara_c', 93); print('cuello', g.round(3))
de = lambda n: np.asarray(Image.open(f'{DA}/t/{n}.webp').convert('RGB'), float) / 255; tono = (par(PZ + '/cara.glb', c, PZ + '/cuerpo.glb', b, de_ella) / par(ELLA + '/cara.glb', de('cara_u'), ELLA + '/cuerpo.glb', de('cuerpo_c'), lambda q: q)).round(3).tolist(); print('tono del cuerpo', tono)
json.dump(dict(autor='RLR · Ricardo López Reyero', version=F['version'], nombre=F['nombre'], sexo='hombre', tono_cuerpo=tono, figura=F.get('figura', ''), **({'senas': F['senas']} if 'senas' in F else {}), **{k: F['web'][k] for k in ('pelo', 'ojo') if k in F['web']}), open(SAL + '/ella.json', 'w'), ensure_ascii=False, indent=1); shutil.rmtree(PZ); [os.remove(f) for f in glob.glob(SAL + '/ropa_*.bin') if SERIE]; print('listo en %.0f s' % (time.time() - t0))
