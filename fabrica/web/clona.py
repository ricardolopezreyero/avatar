# RLR · Clonar y mejorar: pone la cara, la piel, los gestos y el pelo de una mujer nueva sobre el molde que ya se mueve — Ricardo López Reyero
"""python3 clona.py FICHA.json DE_UNREAL MOLDE SALIDA/
DE_UNREAL trae cara.glb, gestos/ y las fotos b_N.jpg con su cámara. MOLDE trae las piezas y posturas del cuerpo, y las texturas de la primera (molde/t).
En SALIDA queda sólo lo que es de ella; ropa, cuerpo, dientes y movimientos se comparten."""
import sys, os, json, struct, subprocess, time, shutil, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageFilter
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, median_filter
from glb import lee
_RLR = "Ricardo López Reyero"; t0 = time.time()
FICHA, U, MO, SAL = sys.argv[1:5]; F = json.load(open(FICHA)); PZ = SAL + '/.piezas'; os.makedirs(PZ, exist_ok=True); os.makedirs(SAL + '/t', exist_ok=True); py = sys.executable


def misma_malla():
    """Escribe la cara nueva con el mismo orden de puntos del molde, para que ropa y costuras casen sin volver a cortar nada."""
    b = bytearray(open(MO + '/cara.glb', 'rb').read()); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); o = 28 + n; N = lee(U + '/cara.glb')[1]; V = lee(MO + '/cara.glb')[1]; peor = 0; P = [p for m in j['meshes'] for p in m['primitives']]; assert len(P) == len(V) == len(N)
    for p, v, w in zip(P, V, N):
        cl = lambda q: np.c_[q['TEXCOORD_0'], q['NORMAL'][:, :3] * 1e-5, np.clip(q['POSITION'][:, 0] / .01, -1, 1) * 2e-4]  # el lado también cuenta: los dos ojos comparten el mismo dibujo y sin eso se cruzaban
        d, k = cKDTree(cl(w)).query(cl(v)); peor = max(peor, d.max())
        for q in ('POSITION', 'NORMAL', 'TANGENT'):
            a = j['accessors'][p['attributes'][q]]; assert a['componentType'] == 5126; f = j['bufferViews'][a['bufferView']]; c = w[q].shape[1]; i = o + f.get('byteOffset', 0) + a.get('byteOffset', 0); s = f.get('byteStride') or 4 * c
            np.ndarray((a['count'], c), '<f4', b, i, (s, 4))[:] = w[q][k]
    assert peor < 1e-3, ('la cara no es del mismo molde', peor); open(PZ + '/cara.glb', 'wb').write(b)


def limpia(I):
    """Quita lunares y manchitas sueltas de la piel ya pasada a textura; no toca ojos, cejas, labios ni orillas."""
    a = np.asarray(I.convert('RGB'), 'f4'); L = a.shape[0]; g = a.mean(2); r = max(9, L // 90 | 1); m = median_filter(g[::2, ::2], r); m = np.asarray(Image.fromarray(m).resize((L, L), Image.BILINEAR)); osc = np.clip((m - g - 5) / 7, 0, 1)
    borde = gaussian_filter(np.hypot(*np.gradient(gaussian_filter(m, 4))), 6); piel = np.clip(1 - (borde - .22) / .2, 0, 1) * np.clip((m - 95) / 25, 0, 1); k = gaussian_filter(np.asarray(Image.fromarray((osc * piel * 255).astype('u1')).filter(ImageFilter.MaxFilter(7)), 'f4') / 255, 2)[..., None]
    M = np.stack([np.asarray(Image.fromarray(median_filter(a[::2, ::2, c], r)).resize((L, L), Image.BILINEAR)) for c in range(3)], 2); print('manchas quitadas %.2f %% de la textura' % (100 * (k > .5).mean())); return Image.fromarray((a * (1 - k) + M * k).clip(0, 255).astype('u1'))


def labios(I):
    """En piel morena un labial rosa claro se ve postizo: el labio toma un tono de su propia piel, más rojo y más hondo. En piel clara no cambia nada."""
    a = np.asarray(I.convert('RGB'), 'f4'); L = a.shape[0]; m = np.asarray(Image.open(AQ + '/labios.png').resize((L, L), Image.BICUBIC), 'f4')[..., None] / 255; en = lambda x0, x1, y0, y1: a[int(y0 * L):int(y1 * L), int(x0 * L):int(x1 * L)].reshape(-1, 3)
    piel = np.median(np.r_[en(.22, .32, .46, .54), en(.68, .78, .46, .54)], 0); k = float(np.clip((168 - piel.mean()) / 45, 0, 1)); boca = np.median(a[m[..., 0] > .8], 0); meta = piel * np.array([.86, .60, .60]); print('labios: piel', piel.round(), 'cambia', round(k, 2))
    return Image.fromarray((a * (1 + (meta / boca - 1) * m * k * .85)).clip(0, 255).astype('u1'))


def piel():
    if os.path.exists(U + '/cara_piel.png'): a = Image.open(U + '/cara_piel.png').convert('RGB'); a.save(SAL + '/t/cara_u.webp', quality=92, method=4); return tono(MO, Image.open(MO + '/t/cara_u.webp'), a)      # ya viene limpia, de su retrato (mujer/mueve.py)
    subprocess.run([py, AQ + '/hornea.py', PZ + '/cara.glb', U, PZ + '/cara_u.png'], check=True); a = labios(limpia(Image.open(PZ + '/cara_u.png'))); a.save(SAL + '/t/cara_u.webp', quality=90, method=4)
    return tono(MO, Image.open(MO + '/t/cara_u.webp'), a)


def tono(MO, vieja, nueva):
    """El cuerpo toma el tono de su cara: mejillas y frente de ella contra las de la primera. (El cuello engaña: en las fotos trae sombra.)"""
    v = lee(MO + '/cara.glb')[1][0]; x, y, z = v['POSITION'].T; k = (z > .05) & (((y > 1.59) & (y < 1.63) & (abs(x) > .035) & (abs(x) < .055)) | ((y > 1.675) & (y < 1.69) & (abs(x) < .03))); uv = (v['TEXCOORD_0'][k] * 1023).astype(int)
    t = lambda q: np.median(np.asarray(q.convert('RGB').resize((1024, 1024)), float)[uv[:, 1], uv[:, 0]], 0); return ((t(nueva) / t(vieja)) ** 2.2).round(3).tolist()


def iris():
    if 'ojo_dibujo' in F['web']: import iris as ir; Image.fromarray(ir.iris(F['version'], F['web']['ojo_dibujo'])).save(SAL + '/t/iris.webp', quality=95); return      # el suyo, fibra por fibra
    a = np.asarray(Image.open(MO + '/t/iris.webp').convert('RGB'), float) / 255; g = a.mean(2); d = np.hypot(*(np.mgrid[0:len(g), 0:len(g)] / len(g) - .5)); k = (d < .44) & (d > .2); g = np.clip((g / np.median(g[k])), 0, 2.4)[..., None]
    c0, c1 = np.array(F['web']['iris']) / 255., np.array(F['web']['iris_centro']) / 255.; m = (np.clip((.24 - d) / .12, 0, 1) ** 1.5)[..., None] * .55; Image.fromarray((255 * np.clip((c0 * (1 - m) + c1 * m) * g ** .8, 0, 1)).astype('u1')).save(SAL + '/t/iris.webp', quality=93)


def cuerpo(): subprocess.run([py, AQ + '/cinco.py', PZ, U + '/gestos', MO + '/posturas', PELO, SAL], check=True, env=dict(os.environ, CLON='1'))


TARJ = 'receta' in F and F['receta']['de'] != 'P'; PELO = PZ + ('/tarjetas.npz' if TARJ else '/pelo.npz')
misma_malla()
for n in ('cuerpo.glb', 'pelo0.glb', 'pelo1.glb', 'cara_pelo.glb'): shutil.copy(MO + '/' + n, PZ)
def medio():
    if TARJ:
        import cien_peinados as cp, peina; r = np.random.default_rng(3); c, b = (lee(f'{PZ}/{q}.glb')[1][0] for q in ('cara', 'cuerpo')); c = lee(MO + '/cara.glb')[1][0]; np.savez(PELO, **cp.malla(F['receta'], F['peinados'], peina.Bulto([(q['POSITION'].astype(float), q['I'].reshape(-1, 3)) for q in (c, b)], r)))
        shutil.copy(f"{F['peinados']}/pelo/ok/{F['receta']['de']}.webp", SAL + '/t/pelo.webp'); return cuerpo()
    subprocess.run([py, AQ + '/peina.py', PZ, PZ + '/pelo.npz', FICHA], check=True); cuerpo()
with ThreadPoolExecutor(3) as T: a, b, c = T.submit(piel), T.submit(medio), T.submit(iris); tono = a.result(); b.result(); c.result()
json.dump(dict(autor='RLR · Ricardo López Reyero', version=F['version'], nombre=F['nombre'], tono_cuerpo=tono, figura=F.get('figura', ''), **({'senas': F['senas']} if 'senas' in F else {}), raya=-1 if F.get('peinado', {}).get('espejo') else 1, **{k: F['web'][k] for k in ('pelo', 'ojo') if k in F['web']}), open(SAL + '/ella.json', 'w'), ensure_ascii=False, indent=1); shutil.rmtree(PZ); print('lista en %.0f s' % (time.time() - t0), 'tono del cuerpo', tono)
