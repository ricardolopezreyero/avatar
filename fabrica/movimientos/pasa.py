# RLR · Pasa una captura de movimiento (BVH de Carnegie Mellon) al esqueleto de 83 huesos — Ricardo López Reyero
"""Todos los huesos descansan sin giro (ejes del mundo), con la persona de pie y brazos a 45°. Un giro local de hueso es, entonces, un giro en ejes del cuerpo."""
import os, sys, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web'))
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d
_RLR = "Ricardo López Reyero"
AQ = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQ, '..', '..'); uni = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
ESQ = json.load(open(RAIZ + '/movimientos/esqueleto.json')); HUESOS = [h['nombre'] for h in ESQ['huesos']]; PADRE = [HUESOS.index(h['padre']) if h['padre'] else -1 for h in ESQ['huesos']]; I = {n: i for i, n in enumerate(HUESOS)}; REPOSO = None


def reposo(P):
    global REPOSO; REPOSO = np.asarray(P, float); return REPOSO


def lee_bvh(f):
    L = open(f).read().split('\n'); N, pa, of, ch, pila, i = [], [], [], [], [], 0; fin = False
    while not L[i].startswith('MOTION'):
        t = L[i].split(); i += 1
        if not t: continue
        if t[0] in ('ROOT', 'JOINT'): N.append(t[1]); pa.append(pila[-1] if pila else -1); of.append(None); ch.append([]); act = len(N) - 1
        elif t[0] == 'End': fin = True
        elif t[0] == '{': pila.append(-9 if fin else act)
        elif t[0] == '}':
            if pila.pop() == -9: fin = False
        elif t[0] == 'OFFSET' and not fin: of[act] = [float(x) for x in t[1:4]]
        elif t[0] == 'CHANNELS': ch[act] = t[2:]
    dt = float(L[i + 2].split(':')[1]); D = np.array([[float(x) for x in l.split()] for l in L[i + 3:] if l.strip()]); k = 0; W = []; pos = None; loc = []
    for a in range(len(N)):
        c = ch[a]; rr = Ro.identity(len(D)); eje = ''; col = []
        for q in c:
            if q.endswith('rotation'): eje += q[0]; col.append(k)
            elif a == 0 and q == 'Xposition': pos = D[:, k:k + 3]
            k += 1
        rr = Ro.from_euler(eje.upper(), D[:, col], degrees=True); loc.append(rr); W.append(rr if pa[a] < 0 else W[pa[a]] * rr)
    P = [None] * len(N)
    for a in range(len(N)): P[a] = pos.copy() if pa[a] < 0 else P[pa[a]] + W[pa[a]].apply(np.array(of[a]))
    return dict(n={x: i for i, x in enumerate(N)}, W=W, P=P, dt=dt)


def gira(a, b):
    """Giro más corto que lleva la dirección a hasta b."""
    a, b = uni(np.asarray(a, float)), uni(np.asarray(b, float)); c = np.cross(a, b); s = np.linalg.norm(c); return Ro.from_rotvec(c / (s + 1e-12) * np.arctan2(s, a @ b))


def marco(x, y):
    x = uni(np.asarray(x, float)); z = uni(np.cross(x, y)); return Ro.from_matrix(np.stack([x, np.cross(z, x), z], 1))


def yaw(y): return Ro.from_rotvec(np.asarray(y, float)[..., None] * [0., 1, 0])


def mitad(a, b, t=.5): return a * Ro.from_rotvec((a.inv() * b).as_rotvec() * t)


def pasa(f, piso=True):
    """Devuelve giros del mundo de cada hueso y la cadera, a 30 cuadros por segundo, mirando al frente y desde el origen."""
    b = lee_bvh(f); n = b['n']; R = REPOSO; D = {k: b['W'][i][1:] * b['W'][i][0].inv() for k, i in n.items()}; T0 = {k: b['P'][i][0] for k, i in n.items()}; G = {}
    G['pelvis'] = D['Hips']; G['spine_01'] = mitad(D['Hips'], D['LowerBack']); G['spine_02'] = D['LowerBack']; G['spine_03'] = mitad(D['LowerBack'], D['Spine']); G['spine_04'] = D['Spine']; G['spine_05'] = D['Spine1']; G['neck_01'] = D['Neck']; G['neck_02'] = mitad(D['Neck1'], D['Head'], .3); G['head'] = D['Head']
    for l, L in (('l', 'Left'), ('r', 'Right')):
        p = lambda h: R[I[h + '_' + l]]; s = 1 if l == 'l' else -1; X = np.array([s, 0, 0.])
        G['clavicle_' + l] = D[L + 'Shoulder']; G['upperarm_' + l] = D[L + 'Arm'] * gira(p('lowerarm') - p('upperarm'), X); codo = gira(p('hand') - p('lowerarm'), X); G['lowerarm_' + l] = D[L + 'ForeArm'] * codo
        d = p('middle_01') - p('hand'); palma = np.cross(d, p('index_01') - p('pinky_01')) * s; A = marco(X, [0, -1, 0]) * marco(d, palma).inv(); G['hand_' + l] = D[L + 'Hand'] * A
        t0 = T0[L + 'Leg'] - T0[L + 'UpLeg']; G['thigh_' + l] = D[L + 'UpLeg'] * gira(p('calf') - p('thigh'), t0); t1 = T0[L + 'Foot'] - T0[L + 'Leg']; G['calf_' + l] = D[L + 'Leg'] * gira(p('foot') - p('calf'), t1); G['foot_' + l] = D[L + 'Foot']; G['ball_' + l] = D[L + 'ToeBase']
    pierna = np.linalg.norm(R[I['thigh_l']] - R[I['calf_l']]) + np.linalg.norm(R[I['calf_l']] - R[I['foot_l']]); pc = np.linalg.norm(T0['LeftLeg'] - T0['LeftUpLeg']) + np.linalg.norm(T0['LeftFoot'] - T0['LeftLeg']); e = pierna / pc; C = b['P'][n['Hips']][1:] * e
    fps = 1 / b['dt']; m = max(2, int(round(len(C) / fps * 30))); u = np.linspace(0, len(C) - 1, m); C = np.stack([np.interp(u, np.arange(len(C)), C[:, k]) for k in range(3)], 1); G = {k: Slerp(np.arange(len(v)), v)(u) for k, v in G.items()}
    return dict(G=G, C=C)


def coloca(M, a=None, z=None, piso=True, frente=True):
    """Recorta, pone la cadera a su altura, el primer cuadro en el origen y mirando a +Z."""
    G = {k: v[a:z] for k, v in M['G'].items()}; C = M['C'][a:z].copy()
    if frente:
        f = np.concatenate([G['pelvis'][:8].apply([0, 0, 1.]), G['spine_05'][:8].apply([0, 0, 1.])]).mean(0); y = np.arctan2(f[0], f[2]); q = yaw(-y); G = {k: q * v for k, v in G.items()}; C = q.apply(C - C[0] * [1, 0, 1])
    M = dict(G=G, C=C); P = puntos(M)
    if piso:
        s = np.min([P[:, I['ball_l'], 1] - REPOSO[I['ball_l'], 1], P[:, I['ball_r'], 1] - REPOSO[I['ball_r'], 1], P[:, I['foot_l'], 1] - REPOSO[I['foot_l'], 1], P[:, I['foot_r'], 1] - REPOSO[I['foot_r'], 1]], 0); C[:, 1] -= np.percentile(s, 6)
    return M


def puntos(M):
    """Posición de cada hueso en el mundo. C es la posición de la articulación de la cadera."""
    G, C = M['G'], M['C']; T = len(C); P = np.zeros((T, len(HUESOS), 3)); W = {}
    for i, h in enumerate(HUESOS):
        p = PADRE[i]
        if h == 'root': W[i] = Ro.identity(T); P[:, i] = C * [1, 0, 1]; continue
        if h == 'pelvis': P[:, i] = C; W[i] = G['pelvis']; continue
        P[:, i] = P[:, p] + W[p].apply(REPOSO[i] - REPOSO[p]); W[i] = G.get(h, W[p])
    return P


def dos(a, b, c, m, polo):
    """Pierna de dos huesos: devuelve la rodilla para que el tobillo c llegue a m, conservando hacia dónde apunta."""
    l1, l2 = np.linalg.norm(b - a, axis=-1), np.linalg.norm(c - b, axis=-1); d = m - a; L = np.linalg.norm(d, axis=-1); L2 = np.clip(L, abs(l1 - l2) + 1e-4, (l1 + l2) * .9995); d = uni(d); x = (l1 ** 2 - l2 ** 2 + L2 ** 2) / (2 * L2); h = np.sqrt(np.maximum(l1 ** 2 - x ** 2, 0)); q = polo - d * (polo * d).sum(-1, keepdims=True); return a + d * x[:, None] + uni(q) * h[:, None], a + d * L2[:, None]


def planta(M, alto=.035, vel=.35, pisos=None):
    """Pies que no patinan: donde el pie está bajo y casi quieto se clava, y la pierna se acomoda. Devuelve cuánto se movía antes y después (m)."""
    G, C = M['G'], M['C']; T = len(C); P = puntos(M); antes, des = [], []; nuevo = {}; f0 = REPOSO
    for l in 'lr':
        t, b = P[:, I['foot_' + l]].copy(), P[:, I['ball_' + l]].copy(); hb, ht = b[:, 1] - f0[I['ball_' + l], 1], t[:, 1] - f0[I['foot_' + l], 1]; v = np.linalg.norm(np.gradient(gaussian_filter1d(b, 1, axis=0), axis=0), axis=1) * 30; ok = (hb < alto) & (v < vel) if pisos is None else v < vel * .7; ok = np.convolve(ok, np.ones(3), 'same') >= 2; m = b.copy(); i = 0; peso = np.zeros(T)
        while i < T:
            if not ok[i]: i += 1; continue
            j = i
            while j < T and ok[j]: j += 1
            if j - i >= 3: c = np.median(b[i:j], 0); c[1] = f0[I['ball_' + l], 1] + (0 if pisos is None else min(pisos, key=lambda q: abs(c[1] - f0[I['ball_' + l], 1] - q))); antes.append(np.linalg.norm(b[i:j, ::2] - c[::2], axis=1).max()); m[i:j] = c; peso[i:j] = 1
            i = j
        delta = m - b; w = gaussian_filter1d(peso, 1.6); D = gaussian_filter1d(delta * peso[:, None], 1.6, axis=0) / np.maximum(w, 1e-3)[:, None]; D = np.where(peso[:, None] > 0, delta, D * np.clip(w * 1.6, 0, 1)[:, None])
        bajo = np.minimum(np.minimum(hb + D[:, 1], ht + D[:, 1] + .012), 0); D[:, 1] -= bajo if pisos is None else 0; nuevo[l] = t + D
    # si la pierna no alcanza, baja un poco la cadera
    falta = np.zeros(T)
    for l in 'lr':
        a = P[:, I['thigh_' + l]]; L = (np.linalg.norm(f0[I['calf_' + l]] - f0[I['thigh_' + l]]) + np.linalg.norm(f0[I['foot_' + l]] - f0[I['calf_' + l]])) * .998; dh = np.linalg.norm((nuevo[l] - a)[:, ::2], axis=1); falta = np.maximum(falta, (a[:, 1] - nuevo[l][:, 1]) - np.sqrt(np.maximum(L ** 2 - dh ** 2, 0)))
    C[:, 1] -= gaussian_filter1d(np.maximum(falta, 0), 1.2); P = puntos(M)
    for l in 'lr':
        a, k, t = (P[:, I[h + '_' + l]] for h in ('thigh', 'calf', 'foot')); k2, t2 = dos(a, k, t, nuevo[l], k - (a + t) / 2 + G['thigh_' + l].apply([0, 0, 1.]) * .03); g1 = [gira(x, y) for x, y in zip(k - a, k2 - a)]; g2 = [gira(x, y) for x, y in zip(t - k, t2 - k2)]
        G['thigh_' + l] = Ro.concatenate(g1) * G['thigh_' + l]; G['calf_' + l] = Ro.concatenate(g2) * G['calf_' + l]
    return antes


def resbala(M, alto=.02, vel=.35):
    """Cuánto se mueve, como máximo, un pie mientras está apoyado (m)."""
    P = puntos(M); r = []
    for l in 'lr':
        b = P[:, I['ball_' + l]]; v = np.linalg.norm(np.gradient(gaussian_filter1d(b, 1, axis=0), axis=0), axis=1) * 30; ok = (b[:, 1] - REPOSO[I['ball_' + l], 1] < alto) & (v < vel * .6); i = 0
        while i < len(b):
            j = i
            while j < len(b) and ok[j]: j += 1
            if j - i >= 4: r.append(np.linalg.norm(b[i + 1:j - 1, ::2] - np.median(b[i + 1:j - 1, ::2], 0), axis=1).max())
            i = max(j, i + 1)
    return r


def desde_glb(pcuerpo, pcara):
    """Lugar real de cada articulación en el cuerpo del creador."""
    from comun import huesos
    from glb import lee
    P = {}
    for f in (pcara, pcuerpo):
        j, _, a = lee(f); n, _, _, rep = huesos(j, a); P.update({q: m[:3, 3] for q, m in zip(n, rep)})
    al = dict(jaw='FACIAL_C_Jaw', eye_l='FACIAL_L_Eye', eye_r='FACIAL_R_Eye'); return reposo([P[al.get(h, h)] if h != 'root' else np.zeros(3) for h in HUESOS])
