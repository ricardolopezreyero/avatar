# RLR · Los cien peinados de mujer (y los cien de hombre): unos salen de Unreal y se transforman, otros se peinan hebra por hebra — Ricardo López Reyero
"""python3 cien_peinados.py ajusta CARPETA MOLDE [NOMBRE…]     acomoda a la cabeza del molde lo que sacó peinados.py: CARPETA/pelo/*.glb → CARPETA/pelo/ok/NOMBRE.npz
Con HOMBRE=1 es lo mismo para la cabeza de hombre (los que ya venían acomodados se quedan como están).
Cada receta es: de dónde sale, a qué lado va, qué tan largo, cuánto cuerpo y cuánta onda. receta(i) da la número i; malla(...) la hace. Ninguna de las cien se repite."""
import glob, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import lee
from comun import a_el
from scipy.spatial import cKDTree
_RLR = "Ricardo López Reyero"; suave = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
CLAVES = ('POSITION', 'NORMAL', 'TANGENT', 'TEXCOORD_0')


def islas(p):
    from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import connected_components
    I = p['I'].reshape(-1, 3).astype(int); n = len(p['POSITION']); return connected_components(csr_matrix((np.ones(2 * len(I)), (np.r_[I[:, 0], I[:, 1]], np.r_[I[:, 1], I[:, 2]])), (n, n)), directed=False)


def junta(fs):
    """Las dos capas de un peinado, en una sola malla."""
    L = [lee(f)[1][0] for f in fs]; o = np.cumsum([0] + [len(p['POSITION']) for p in L]); return dict({k: np.concatenate([p[k][:, :4 if k == 'TANGENT' else 3 if k != 'TEXCOORD_0' else 2] for p in L]).astype(float) for k in CLAVES}, I=np.concatenate([p['I'].reshape(-1).astype(int) + a for p, a in zip(L, o)]))


def puntas(p):
    """De cada mechón, su orilla de arriba y la de abajo en la foto (una de las dos es la raíz), y qué tan lejos va cada punto de una a otra."""
    V, v = p['POSITION'], p['TEXCOORD_0'][:, 1]; n, l = islas(p); a, b = np.full(n, 9.), np.full(n, -9.); np.minimum.at(a, l, v); np.maximum.at(b, l, v); m = lambda q: np.stack([np.bincount(l[q], V[q, j], n) / np.maximum(np.bincount(l[q], minlength=n), 1) for j in range(3)], 1); return m(v <= a[l] + 1e-4), m(v >= b[l] - 1e-4), l, (v - a[l]) / np.maximum(b - a, 1e-6)[l]


def ajusta(D, MO, solo=()):
    from scipy.optimize import least_squares
    c = lee(MO + '/cara.glb')[1][0]; C, CN = c['POSITION'].astype(float), c['NORMAL'][:, :3].astype(float); piel = cKDTree(C); os.makedirs(D + '/pelo/ok', exist_ok=True); u = lambda P: np.c_[P, np.ones(len(P))]
    HO = os.environ.get('HOMBRE') == '1'; a, b = (lee(f)[1][0]['POSITION'].astype(float) for f in (D + '/pelo/Messy.0.glb', D + '/pelo/puesto/Messy.glb')) if HO else (np.vstack([lee(f'{D}/pelo/L_Straight.{k}.glb')[1][0]['POSITION'] for k in (0, 1)]).astype(float), np.vstack([lee(f'{MO}/pelo{k}.glb')[1][0]['POSITION'] for k in (0, 1)]).astype(float)); A = np.linalg.lstsq(u(a), b, rcond=None)[0]; resto = b - u(a) @ A; ka = cKDTree(a); print('error del cambio (mm)', np.abs(resto).max() * 1e3)
    def puesto(P): d, i = ka.query(P, 40); w = 1 / (d + .006) ** 2; return u(P) @ A + (resto[i] * (w / w.sum(1, keepdims=True))[..., None]).sum(1) * np.exp(-(d[:, :1] / .03) ** 2)
    def sep(P): d, i = piel.query(P); return ((P - C[i]) * CN[i]).sum(1)
    for n in solo or sorted({os.path.basename(f).split('.')[0] for f in glob.glob(D + '/pelo/*.glb')}):
        if HO and os.path.exists(f'{D}/pelo/puesto/{n}.glb'): np.savez(f'{D}/pelo/ok/{n}.npz', **junta([f'{D}/pelo/puesto/{n}.glb'])); print(n, 'ya estaba'); continue
        p = junta(sorted(glob.glob(f'{D}/pelo/{n}.*.glb'))); P = p['POSITION']; g = lambda P: P; R = puntas(p)[:2]; e0 = np.min([abs(sep(puesto(r))) for r in R], 0) * 1e3; ya = np.median(e0)
        if ya > (5 if HO else 20):      # se hizo en una cabeza de otra talla: se mueve y se escala parejo hasta que sus raíces tocan la piel (sin aplastarse: a lo más 10 %)
            m = np.array([0, P[:, 1].max() - .1, 0]); mov = lambda x, P: (P - m) * (1 + x[2]) + m + [0, x[0], x[1]]; k = np.random.default_rng(3).permutation(len(R[0]))[:900]; e = lambda x: np.min([abs(sep(u(mov(x, r[k])) @ A)) for r in R], 0) * 1e3
            x = min((least_squares(e, [y, 0, .02], loss='soft_l1', f_scale=2., diff_step=1e-3, max_nfev=30, bounds=([-.26, -.04, -.10], [.22, .04, .10])) for y in ((-.21, -.14, -.07, 0, .08, .15) if HO else (-.21, -.17, -.14, -.11))), key=lambda s: s.cost).x; print(n, 'se arrima', x.round(3)); g = lambda P, x=x: mov(x, P)
        V = puesto(g(P)); p['POSITION'] = V; r0, r1 = (np.abs(sep(q)) for q in puntas(p)[:2]); print(n, 'raíz a la piel mm: antes', ya.round(1), 'ahora', np.percentile(np.minimum(r0, r1) * 1e3, [50, 90]).round(1), 'de', V.min(0).round(3), 'a', V.max(0).round(3)); np.savez(f'{D}/pelo/ok/{n}.npz', **p)


# ── Las recetas ──  U: nombre en Unreal · P: peinado hebra por hebra
#   lado: de qué lado va · largo: multiplica lo que cuelga · cuerpo: qué tan esponjado · onda, paso: cuánto y cada cuánto se ondula
F = lambda n, **o: dict(de=n, lado=0, largo=1., cuerpo=0., onda=0., paso=.06) | o
def variantes(L): return [F(n, **v) for n, vs in L for v in vs]


N, E = dict(), dict(lado=1); T = lambda largo=1., cuerpo=0., onda=0., paso=.06, lado=0: dict(largo=largo, cuerpo=cuerpo, onda=onda, paso=paso, lado=lado)
MUJER = variantes([
    ('S_Updo', (N, E, T(cuerpo=.10), T(1.5, lado=1))), ('S_UpdoBraids', (N, E, T(1.4, .06), T(1.2, .10, lado=1))), ('S_UpdoBuns', (N, E, T(1.5, .05), T(1., .10, lado=1), T(1.8, 0, .008, .07))), ('S_LowPonytail', (N, E, T(1.5), T(.7, lado=1), T(1.9, .05, .010, .08), T(2.2, lado=1), T(1.7, .10, .014, .10, 1), T(1.25, .08, .008, .07))), ('S_Pixie', (N, E, T(1.7, .06, lado=1), T(1.35), T(1., .18, lado=1), T(1.2, .10, .004, .05))),
    ('S_BobLayered', (N, E, T(.8, .06), T(1.3, lado=1), T(1., .10, .006, .07), T(1.55, .06, .008, .09, 1))), ('M_BobBangs', (N, T(.8), T(1.35), T(1., .08, .006, .06, 1), T(1.7, .04, .008, .10), T(1.5, .05, lado=1), T(2., .05, .006, .06, 1))), ('M_BobCurly', (N, E, T(.8, .08), T(1.3, .05, lado=1), T(1.5), T(1.2, .14, .008, .07, 1), T(1.75, .06, lado=1))),
    ('M_BobMessy', (N, E, T(.78, .05), T(1.3, lado=1), T(1.5, .05), T(1.15, .12, .008, .08, 1))), ('M_BobSlick', (N, E, T(1.4), T(1.8, .05, lado=1), T(1.6, .05, .008, .08))), ('M_BobStraight', (N, E, T(.8), T(1.35, lado=1), T(1.1, .10, .008, .08), T(1.6, .03), T(1.5, .06, .012, .10, 1), T(1.9, .02, lado=1), T(1.25, .12, .014, .08))),
    ('M_SideSweptFringe', (N, E, T(1.4, .05), T(1.7, .05, lado=1), T(1.25, .10, .007, .07), T(1.55, .08, .010, .09, 1))), ('M_TwistedBraids', (N, E, T(1.5), T(1.9, lado=1))),
    ('L_AfroCurly', (N, E, T(.82, -.05), T(1., .10, lado=1))), ('L_MessyClumps', (N, T(.7, .05, lado=1))), ('L_StraightBangs', (N, T(.7, lado=1), T(.55), T(.9, .08, .009, .09), T(.8, .05, .012, .07, 1), T(1., .10, .014, .12, 1), T(.65, .08, .008, .07))),
    ('L_Straight', (N, E, T(.72), T(.55, lado=1), T(1., .06, .010, .09), T(.8, .10, .008, .06, 1), T(1.15, .04, .014, .12), T(1.1, .10, .012, .08, 1), T(.65, .08, .010, .10), T(1.25, lado=1)))]); assert len(MUJER) == 100, len(MUJER)
CORRE = dict(M_Layered=(0, -.007, .010), M_SideSweptFringe=(0, -.004, .005), L_AfroCurly=(0, -.006, .008))      # los de otra cabeza dejaban la frente muy alta
# Los de hombre: corto escala cada mechón desde su raíz, lados sólo los de abajo (rapado o parejo) y copete levanta lo de enfrente
C = lambda corto=1., lados=1., copete=0., cuerpo=0., lado=0, largo=1., onda=0., paso=.06: dict(corto=corto, lados=lados, copete=copete, cuerpo=cuerpo, lado=lado, largo=largo, onda=onda, paso=paso)
HOMBRE = variantes([(n, (N, E, C(.72, .6), C(1.2, .7, .010), C(1., .45, .018, lado=1), C(1.35, 1., .004, .06), C(.85, 1.1, .006, .05, 1))) for n in ('Messy', 'SweptUp', 'Casual', 'Clean', 'SideSweptFringe', 'SlickBack')] + [
    ('BrushCut', (N, E, C(.6, .6), C(1.5, .6, .006))), ('CurlyFade', (N, E, C(.75, .7), C(1.3, .7, .008), C(1.15, .5, .014, lado=1), C(1.45, 1., .004, .05))), ('Coil', (N, C(.7), C(1.4), C(1.9, 1.2), C(1.6, .6, .008))), ('AfroFade', (N, C(.7, .7), C(1.35, .7), C(1.7, 1.1), C(1.2, .5, .012, lado=1))),
    ('FauxMohawk', (N, C(.7), C(1.25, .8, .008), C(1., .5, .014, lado=1))), ('Mohawk', (N, C(.65))),
    ('M_Layered', (N, E, C(largo=.8), C(largo=1.2, cuerpo=.05, lado=1))), ('M_SideSweptFringe', (N, E, C(largo=.75), C(largo=1.2, cuerpo=.06, lado=1))), ('M_BobSlick', (N, E, C(largo=1.3))), ('M_BobMessy', (N, E, C(largo=.75, cuerpo=.05), C(largo=1.25, cuerpo=.06, onda=.006, paso=.08, lado=1))),
    ('Messy', (C(1.15, .5, .022),)), ('Casual', (C(.6, .5),)), ('Clean', (C(1.5, .8, .012, .08),)), ('SlickBack', (C(1.15, .4, .010, .04),)), ('S_BobLayered', (E, C(largo=.7, cuerpo=.04), C(largo=1.15, onda=.006, paso=.08))), ('SweptUp', (C(1.45, .4, .016),)), ('Messy', (C(1.45, .4, .012, .05, 1),)), ('CurlyFade', (C(.6, .45, .006),)), ('AfroFade', (C(1.5, .45, .010),)), ('BrushCut', (C(.8, .35, .004),)), ('Casual', (C(1.5, .5, .014, .06),)), ('S_LowPonytail', (N, C(largo=.7, lado=1))), ('L_AfroCurly', (C(.7), C(.85, lado=1)))]); assert len(HOMBRE) == 100, len(HOMBRE)
CIEN = dict(M=MUJER, H=HOMBRE)


def malla(r, D, bulto=None, base=1.62):
    """La receta hecha malla (sólo las que salen de Unreal). `bulto`: el cuerpo, para que lo largo caiga sobre los hombros y no adentro."""
    z = np.load(f"{D}/pelo/ok/{r['de']}.npz"); p = {k: z[k].copy() for k in z.files}; V = p['POSITION']; V += CORRE.get(r['de'], 0) if os.environ.get('HOMBRE') != '1' else 0; base = a_el(base)
    if '_' in r['de']: p['ralo'] = np.array(r['de'] in ('S_Cornrows', 'M_TwistedBraids'))
    a, b, l, u = puntas(p); cab = np.array([0, a_el(1.665), -.005]); alreves = np.linalg.norm(a - cab, axis=1) > np.linalg.norm(b - cab, axis=1) + .01; u = np.where(alreves[l], 1 - u, u)[:, None]; C = np.zeros_like(a); n = np.bincount(l); C = np.stack([np.bincount(l, V[:, j]) / n for j in range(3)], 1)
    if r.get('corto', 1) != 1 or r.get('lados', 1) != 1 or r.get('copete'):
        R = np.where(alreves[:, None], b, a); q = r['corto'] * (r['lados'] + (1 - r['lados']) * suave(a_el(1.665), a_el(1.715), R[:, 1])); V = R[l] + (V - R[l]) * q[l, None]; V[:, 1] += r['copete'] * u[:, 0] * suave(-.02, .06, V[:, 2]) * suave(a_el(1.70), a_el(1.735), R[l, 1])
    if r['largo'] != 1: V[:, 1] = np.where(V[:, 1] < base, base - (base - V[:, 1]) * r['largo'], V[:, 1])
    if r['cuerpo']: e = np.array([0, 0, -.012]); d = (V - e) * [1, 0, 1]; V += d * r['cuerpo'] * suave(0, .45, u); V[:, 1] += np.maximum(V[:, 1] - a_el(1.70), 0) * r['cuerpo'] * 1.2 * suave(0, .5, u[:, 0])
    if r['onda']: f = np.random.default_rng(5).normal(0, .5, len(C))[l] + C[l, 0] * 16; w = 2 * np.pi * (1.7 - V[:, 1]) / r['paso'] + f; q = (V - [0, 0, -.012]) * [1, 0, 1]; q /= np.linalg.norm(q, axis=1, keepdims=True) + 1e-9; t = np.c_[-q[:, 2], 0 * w, q[:, 0]]; k = r['onda'] * suave(a_el(1.70), a_el(1.58), V[:, 1])[:, None]; V += (t * np.sin(w)[:, None] + q * (.45 * np.cos(w)[:, None] + .3)) * k
    if bulto is not None: k = V[:, 1] < a_el(1.585); V[k] = bulto.saca(V[k], .0035, 3)
    if r['lado']: p['POSITION'] = V * [-1, 1, 1]; p['NORMAL'] = p['NORMAL'] * [-1, 1, 1]; p['TANGENT'] = p['TANGENT'] * [-1, 1, 1, -1]; p['I'] = p['I'].reshape(-1, 3)[:, ::-1].reshape(-1)
    else: p['POSITION'] = V
    return p


if __name__ == '__main__':
    if sys.argv[1] == 'ajusta': ajusta(*sys.argv[2:4], sys.argv[4:])
