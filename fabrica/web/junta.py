# RLR · Junta las piezas de la persona en un solo archivo ligero para el navegador — Ricardo López Reyero
"""python3 junta.py CARPETA_PIEZAS SALIDA.glb · Quita la piel que queda bajo la ropa (no se publica) y baja los brazos a una postura relajada."""
import sys, os, json, struct, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import lee
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix, diags
from scipy.sparse.csgraph import connected_components
_RLR = "Ricardo López Reyero"
D, SAL = sys.argv[1], sys.argv[2]
POSE = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {}


def huesos(j, a):
    """Matrices de reposo de cada hueso (columna) y su padre."""
    s = j['skins'][0]; inv = a(s['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); N = j['nodes']; pa = {h: i for i, n in enumerate(N) for h in n.get('children', [])}
    idx = {q: k for k, q in enumerate(s['joints'])}; return [N[q].get('name') for q in s['joints']], [idx.get(pa.get(q), -1) for q in s['joints']], inv, np.linalg.inv(inv)


def rot(eje, g):
    x, y, z = np.array(eje, float) / np.linalg.norm(eje); c, s = np.cos(np.radians(g)), np.sin(np.radians(g)); K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + s * K + (1 - c) * K @ K


def posa(j, a, P):
    """Gira huesos en ejes del mundo: POSE = {hueso: [[eje, grados], ...]}"""
    n, pa, inv, rep = huesos(j, a); G = [None] * len(n)
    for i, h in enumerate(n):
        M = np.eye(4)
        for e, g in POSE.get(h, []):
            R = np.eye(4); R[:3, :3] = rot(e, g); p = rep[i][:3, 3]; T = np.eye(4); T[:3, 3] = p; U = np.eye(4); U[:3, 3] = -p; M = T @ R @ U @ M
        G[i] = (G[pa[i]] if pa[i] >= 0 else np.eye(4)) @ M
    G = np.array(G)
    for p in P:
        J = np.hstack([p[k] for k in ('JOINTS_0', 'JOINTS_1', 'JOINTS_2') if k in p]).astype(int); W = np.hstack([p[k] for k in ('WEIGHTS_0', 'WEIGHTS_1', 'WEIGHTS_2') if k in p]).astype(float)
        if W.max() > 1.5: W /= 255. if W.max() < 256 else 65535.
        t = W.sum(1, keepdims=True); W /= np.where(t == 0, 1, t); M = np.einsum('vk,vkab->vab', W, G[J]); M[t[:, 0] == 0] = np.eye(4)
        p['POSITION'] = np.einsum('vab,vb->va', M[:, :3, :3], p['POSITION']) + M[:, :3, 3]
        for k in ('NORMAL', 'TANGENT'):
            q = np.einsum('vab,vb->va', M[:, :3, :3], p[k][:, :3]); q /= np.linalg.norm(q, axis=1, keepdims=True) + 1e-9; p[k] = np.hstack([q, p[k][:, 3:]])


def tapado(V, N, Q, F, lejos=.07):
    """¿La tela tapa este punto de piel? Rayo hacia afuera contra los triángulos de la ropa."""
    A, B, C = Q[F[:, 0]], Q[F[:, 1]], Q[F[:, 2]]; e1, e2 = B - A, C - A; cen = (A + B + C) / 3; kd = cKDTree(cen); r = np.zeros(len(V), bool)
    for i, (v, n) in enumerate(zip(V, N)):
        c = kd.query_ball_point(v + n * lejos / 2, lejos / 2 + .02)
        if not c: continue
        h = np.cross(n, e2[c]); d = (e1[c] * h).sum(1); d = np.where(abs(d) < 1e-12, 1e-12, d); s = v - n * .012 - A[c]; u = (s * h).sum(1) / d; q = np.cross(s, e1[c]); w = (q * n).sum(1) / d; t = (e2[c] * q).sum(1) / d
        r[i] = ((u >= -.01) & (w >= -.01) & (u + w <= 1.01) & (t > 0) & (t < lejos)).any()
    return r


def recorta(p, Q, F, anillos=3):
    V, I = p['POSITION'], p['I'].reshape(-1, 3); z = np.where((V[:, 1] > Q[:, 1].min() - .03) & (V[:, 1] < Q[:, 1].max() + .03))[0]
    t = np.zeros(len(V), bool); t[z] = tapado(V[z], p['NORMAL'][z], Q, F)
    _, g = np.unique(np.round(V, 5), axis=0, return_inverse=True); g = g.ravel(); T = np.ones(g.max() + 1, bool); np.logical_and.at(T, g, t)
    for _ in range(anillos):  # deja un margen de piel bajo el borde de la tela
        k = T[g[I]].all(1); m = np.ones_like(T); m[g[I[~k]].ravel()] = False; T &= m
    f = T[g[I]].all(1); p['I'] = I[~f].ravel(); return {**p, 'I': I[f].ravel()}  # lo tapado, para la vista de gimnasio


def compacta(p):
    u, i = np.unique(p['I'], return_inverse=True); return {**{k: v[u] for k, v in p.items() if k != 'I'}, 'I': i.ravel()}


def retoca(P, L):
    """Mueve o escala zonas con caída suave; todas las piezas de la cara (cejas, pestañas, ojos) acompañan a la piel."""
    for p in P:
        V = p['POSITION'].astype(float); D = np.zeros_like(V)
        for r in L:
            for sx in ((1, -1) if r.get('espejo') else (1,)):
                e = np.array([sx, 1, 1]); c = np.array(r['centro']) * e; q = (V - c) / np.array(r['radio']); w = np.clip(1 - (q * q).sum(1), 0, 1)[:, None] ** 2
                D += w * (np.array(r.get('mueve', [0, 0, 0])) * e + (V - c) * (np.array(r.get('escala', [1, 1, 1])) - 1))
        p['POSITION'] = V + D


def sin_forro(p, V, N):
    """Quita la capa interior del dobladillo: pegada a la de afuera se encimaba y parpadeaba. La tela ya se ve por los dos lados."""
    I = p['I'].reshape(-1, 3); cen = p['POSITION'][I].mean(1); _, i = cKDTree(V).query(cen, 5); m = N[i].mean(1); n = p['NORMAL'][I][..., :3].mean(1); d = (m * n).sum(1) / (np.linalg.norm(m, axis=1) * np.linalg.norm(n, axis=1) + 1e-9); k = I[d > -.05]
    _, c = np.unique(np.round(p['POSITION'], 5), axis=0, return_inverse=True); T = c.ravel()[k]; n = T.max() + 1; _, L = connected_components(csr_matrix((np.ones(2 * len(T)), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), (n, n)), directed=False)
    q = L[T[:, 0]]; m = np.bincount(q); k = k[m[q] > 400]; p['I'] = k.ravel(); print('forro fuera', len(I) - len(k))  # y las tiritas sueltas


def separa(p, V, N, aire, vueltas=4):
    """Empuja la tela hacia afuera hasta dejar un poco de aire sobre la piel, con el empujón repartido para que no haga bolitas."""
    kd = cKDTree(V); X = p['POSITION'].astype(float); _, c = np.unique(np.round(X, 5), axis=0, return_inverse=True); c = c.ravel(); n = c.max() + 1; T = c[p['I'].reshape(-1, 3)]; a = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); a = np.vstack([a, a[:, ::-1]])
    A = csr_matrix((np.ones(len(a)), (a[:, 0], a[:, 1])), (n, n)); A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A; Z = np.zeros((n, 3)); Z[c] = X
    for v in range(vueltas):
        d, i = kd.query(Z, 5); m = N[i].mean(1); m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-9; h = ((Z - V[i].mean(1)) * m).sum(1); e = np.where(d[:, 0] < .05, np.clip(aire - h, 0, .03), 0)
        for _ in range(3): e = np.maximum(e, .9 * (A @ e))
        Z += m * e[:, None]
    p['POSITION'] = Z[c]


def amarra(R, jr, g):
    """La ropa sale de Unreal con amarras revueltas: se copian las de la piel más cercana (guía, no se publica) y se suavizan sobre la tela."""
    jg, G, _ = lee(g); G = G[0]; nr = [jr['nodes'][q].get('name') for q in jr['skins'][0]['joints']]; idx = {n: i for i, n in enumerate(nr)}; ng = [idx.get(jg['nodes'][q].get('name'), 0) for q in jg['skins'][0]['joints']]
    J = np.hstack([G[f'JOINTS_{i}'] for i in range(3)]).astype(int); W = np.hstack([G[f'WEIGHTS_{i}'] for i in range(3)]).astype(float); W /= W.sum(1, keepdims=True)
    M = np.zeros((len(J), len(nr))); np.add.at(M, (np.arange(len(J))[:, None], np.array(ng)[J]), W); esc = .05; kd = cKDTree(np.hstack([G['POSITION'], G['NORMAL'][:, :3] * esc]))
    for p in R:
        d, i = kd.query(np.hstack([p['POSITION'], p['NORMAL'][:, :3] * esc]), 6); w = 1 / (d + 1e-3); w /= w.sum(1, keepdims=True); X = (M[i] * w[..., None]).sum(1)
        _, c = np.unique(np.round(p['POSITION'], 5), axis=0, return_inverse=True); c = c.ravel(); n = c.max() + 1; Y = np.zeros((n, X.shape[1])); Y[c] = X; T = c[p['I'].reshape(-1, 3)]; a = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); a = np.vstack([a, a[:, ::-1]])
        A = csr_matrix((np.ones(len(a)), (a[:, 0], a[:, 1])), (n, n)); A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
        for _ in range(12): Y = .5 * Y + .5 * (A @ Y)
        k = np.argsort(-Y, 1)[:, :12]; k = k[c]; p.update({f'JOINTS_{q}': k[:, q * 4:q * 4 + 4] for q in range(3)}); v = np.take_along_axis(Y[c], k, 1); p.update({f'WEIGHTS_{q}': v[:, q * 4:q * 4 + 4] for q in range(3)})


jc, C, ac = lee(D + '/cara.glb'); jb, B, ab = lee(D + '/cuerpo.glb'); jr, R, ar = lee(D + '/ropa.glb')
if os.path.exists(D + '/guia.glb'): amarra(R, jr, D + '/guia.glb')
RT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'retoques.json'))); PELO = {n: lee(f'{D}/{n}.glb')[1][0] for n in ('pelo0', 'pelo1', 'cejas')}
retoca(C + [PELO['cejas']], RT['cara']); retoca([R[0]], RT['camisa']); retoca(B, RT['cuerpo'])
PV = np.vstack([B[0]['POSITION'], C[0]['POSITION']]); PN = np.vstack([B[0]['NORMAL'][:, :3], C[0]['NORMAL'][:, :3]])
[sin_forro(q, PV, PN) for q in R]; separa(R[1], PV, PN, .006); separa(R[0], PV, PN, .006); SN = R[1]['NORMAL'][:, :3]; hacia = ((R[1]['POSITION'] - np.array([0, 0, .02])) * [1, 0, 1] * SN).sum(1) > 0; separa(R[0], R[1]['POSITION'][hacia], SN[hacia], .004, 2)
todas = np.vstack([q['POSITION'] for q in R]); F = np.vstack([q['I'].reshape(-1, 3) + o for q, o in zip(R, np.cumsum([0] + [len(q['POSITION']) for q in R[:-1]]))])
antes = len(B[0]['I']) // 3; OC, OK = recorta(B[0], todas, F), recorta(C[0], todas, F); print('piel del cuerpo', antes, '->', len(B[0]['I']) // 3)
for x in ((jc, ac, C + [OK]), (jb, ab, B + [OC]), (jr, ar, R)): posa(*x)
nombres = ['piel_cara', 'dientes', 'saliva', 'ojo_i', 'ojo_d', 'sombra_ojo', 'pestanas', 'lagrimal', 'cartilago']
piezas = [(n, p) for n, p in zip(nombres, C) if n not in ('saliva',)] + [('piel_cuerpo', B[0]), ('gym_cuerpo', OC), ('gym_cuello', OK), ('camisa', R[0]), ('short', R[1])]
for n in ('pelo0', 'pelo1', 'cejas'): piezas.append((n, PELO[n]))

bins, vistas, acc, mallas = [], [], [], []; off = 0


def mete(x, tipo, comp, destino, norm=False):
    global off
    x = np.ascontiguousarray(x); b = x.tobytes(); b += b'\0' * (-len(b) % 4); paso = x.itemsize * (x.shape[1] if x.ndim > 1 else 1); v = dict(buffer=0, byteOffset=off, byteLength=len(b), target=destino)
    if destino == 34962: v['byteStride'] = paso
    vistas.append(v); bins.append(b); off += len(b); A = dict(bufferView=len(vistas) - 1, componentType=comp, count=len(x), type=tipo)
    if norm: A['normalized'] = True
    if tipo == 'VEC3' and comp == 5126: A.update(min=x.min(0).tolist(), max=x.max(0).tolist())
    acc.append(A); return len(acc) - 1


for n, p in piezas:
    p = compacta(p); at = dict(POSITION=mete(p['POSITION'].astype('f4'), 'VEC3', 5126, 34962))
    for k in ('NORMAL', 'TANGENT'):
        q = np.zeros((len(p[k]), 4)); q[:, :p[k].shape[1]] = p[k]; q = np.round(np.clip(q, -1, 1) * 32767).astype('i2'); at[k] = mete(q if k == 'TANGENT' else q, 'VEC4' if k == 'TANGENT' else 'VEC3', 5122, 34962, True)
        if k == 'NORMAL': vistas[-1]['byteStride'] = 8
    at['TEXCOORD_0'] = mete(p['TEXCOORD_0'].astype('f4'), 'VEC2', 5126, 34962)
    I = p['I']; g = len(p['POSITION']) > 65535; mallas.append((n, dict(attributes=at, indices=mete(I.astype('u4' if g else 'u2'), 'SCALAR', 5125 if g else 5123, 34963))))
J = dict(asset=dict(version='2.0', generator='RLR'), scene=0, scenes=[dict(nodes=list(range(len(mallas))))], nodes=[dict(name=n, mesh=i) for i, (n, _) in enumerate(mallas)], meshes=[dict(name=n, primitives=[m]) for n, m in mallas], accessors=acc, bufferViews=vistas, buffers=[dict(byteLength=off)])
s = json.dumps(J, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4); b = b''.join(bins)
open(SAL, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(s) + len(b)) + struct.pack('<II', len(s), 0x4E4F534A) + s + struct.pack('<II', len(b), 0x004E4942) + b); print(SAL, os.path.getsize(SAL) // 1024, 'KB')
