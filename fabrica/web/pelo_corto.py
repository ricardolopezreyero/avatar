# RLR · Pelo corto de hombre: toma las tarjetas que trae Unreal y las deja como las usa la página y la isla — Ricardo López Reyero
"""python3 pelo_corto.py ATRIBUTOS.png TARJETAS.glb SALIDA.webp   hace la textura (rojo: dónde hay hebra · verde: de la raíz a la punta · azul: cada mechón su tono)
Desde cinco.py (HOMBRE=1), tarjetas(TARJETAS.glb, cara) da la malla, las guías que lo mueven y el cuero cabelludo pintado."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import lee, cKDTree, csr_matrix, connected_components
_RLR = "Ricardo López Reyero"


def islas(p):
    I = p['I'].reshape(-1, 3).astype(int); n = len(p['POSITION']); return connected_components(csr_matrix((np.ones(2 * len(I)), (np.r_[I[:, 0], I[:, 1]], np.r_[I[:, 1], I[:, 2]])), (n, n)), directed=False)


def tarjetas(f, cara, antes=None, G9=10, ncl=110):
    p = dict(np.load(f)) if f.endswith('.npz') else lee(f)[1][0]; V, N, T, uv, I = p['POSITION'].astype(float), p['NORMAL'][:, :3].astype(float), p['TANGENT'].astype(float), p['TEXCOORD_0'].astype(float), p['I'].reshape(-1, 3); n, l = islas(p)
    if os.environ.get('ESPEJO') == '1': V, N, T, I = V * [-1, 1, 1], N * [-1, 1, 1], T * [-1, 1, 1, -1], I[:, ::-1]      # el mismo corte, peinado para el otro lado
    if antes is not None and len(antes) == len(cara['p']):      # si la cabeza cambió de forma, el peinado se va con ella
        d, q = cKDTree(antes).query(V, 24); w = 1 / (d + .004) ** 2; w /= w.sum(1, keepdims=True); V = V + ((cara['p'] - antes)[q] * w[..., None]).sum(1)
    v0, v1 = np.full(n, 9.), np.full(n, -9.); np.minimum.at(v0, l, uv[:, 1]); np.maximum.at(v1, l, uv[:, 1]); u = (uv[:, 1] - v0[l]) / np.maximum(v1 - v0, 1e-6)[l]
    # la hebra guía de cada mechón: su línea de en medio, en diez puntos
    H = np.zeros((n, G9, 3)); o = np.argsort(l, kind='stable'); c = np.r_[0, np.cumsum(np.bincount(l))]
    for k in range(n):
        q = o[c[k]:c[k + 1]]; y, i = np.unique(u[q].round(3), return_inverse=True); m = np.stack([np.bincount(i.ravel(), V[q, a]) / np.bincount(i.ravel()) for a in range(3)], 1); H[k] = np.stack([np.interp(np.linspace(0, 1, G9), y, m[:, a]) for a in range(3)], 1)
    piel = cKDTree(cara['p']); alreves = piel.query(H[:, 0])[0] > piel.query(H[:, -1])[0] + .004; print('mechones', n, 'puntos', len(V), 'con la raíz al revés', int(alreves.sum()))
    z = H[:, [0, 4, 9]].reshape(n, -1); rg = np.random.default_rng(5); e = [int(rg.integers(n))]; d = np.linalg.norm(z - z[e[0]], axis=1)
    while len(e) < ncl: e.append(int(d.argmax())); d = np.minimum(d, np.linalg.norm(z - z[e[-1]], axis=1))
    dg, kg = cKDTree(z[e]).query(z, 2); w = dg[:, 1] / (dg.sum(1) + 1e-9); g = np.c_[kg[l, 0], kg[l, 1], w[l], u].astype('f4')
    # el cuero: la piel donde nacen varias hebras (así la orilla del pelo se desvanece sola en vez de quedar como pintada)
    r = H[~alreves & (np.linalg.norm(H[:, -1] - H[:, 0], axis=1) > .013), 0]; tupe = 'ralo' in p and not p['ralo']; c = cKDTree(r).query_ball_point(cara['p'], .010 if tupe else .0075, return_length=True); cu = np.clip((c - 1) / 5, 0, 1) if tupe else np.clip((c - 5) / 14, 0, 1);      # en los de mujer el cuero va bien cubierto; entre trenzas sí se ve
    k = cKDTree(cara['p']); cu = np.array([cu[q].mean() for q in k.query_ball_point(cara['p'], .007)]) * .85 * (1 - .75 * np.clip((cara['p'][:, 2] - .02) / .03, 0, 1)); return V, N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9), uv, T, g, orden(I, V), H[e], ncl, G9, cu


def orden(I, V):
    """De adentro hacia afuera, para que las orillas suaves se encimen bien."""
    d = np.linalg.norm(V[I].mean(1) - [0, 1.74, -.01], axis=1); return I[np.argsort(d)].reshape(-1)


def textura(atr, f, sal):
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(atr).convert('RGBA'), float) / 255; L = a.shape[0]; p = dict(np.load(f)) if f.endswith('.npz') else lee(f)[1][0]; uv = p['TEXCOORD_0']; n, l = islas(p); u0, u1 = np.full((n, 2), 9.), np.full((n, 2), -9.); np.minimum.at(u0, l, uv); np.maximum.at(u1, l, uv)
    caja = np.unique(np.c_[u0, u1].round(2), axis=0); G = np.zeros((L, L)); B = np.full((L, L), .5); rg = np.random.default_rng(3)
    for x0, y0, x1, y1 in caja[np.argsort(-(caja[:, 3] - caja[:, 1]) * (caja[:, 2] - caja[:, 0]))]:
        i, j = slice(int(y0 * L), int(np.ceil(y1 * L))), slice(int(x0 * L), int(np.ceil(x1 * L))); h = i.stop - i.start; G[i, j] = np.linspace(0, 1, h)[:, None]
    B = np.clip(.5 + (a[..., 2] - .5) * .9, 0, 1); im = np.stack([a[..., 0], G, B], 2); Image.fromarray((im * 255).round().astype('u1')).save(sal, quality=93, method=5); print('cajas', len(caja), 'cubierto', (a[..., 0] > .3).mean().round(3))


if __name__ == '__main__': textura(*sys.argv[1:4])
