# RLR · Subir, bajar y trepar: alarga la captura, cambia el tamaño de los escalones y pisa exacto — Ricardo López Reyero
"""La persona capturada subió tres escalones altos. Aquí se repite su ciclo para una escalera completa, se lleva cada pie a un
escalón de medida normal y la cadera se ajusta en la misma proporción, así que el gesto sigue siendo el suyo."""
import numpy as np, pasa as mv
from pasa import I, Ro, gira, yaw, gaussian_filter1d
_RLR = 'Ricardo López Reyero'
suave = lambda x: (lambda q: q * q * (3 - 2 * q))(np.clip(x, 0, 1))
TALON, PUNTA = -.052, .075  # del tobillo al talón y del nudillo del pie a la punta (se miden en la suela)


def ciclo(M, c0, c1, veces, n=7):
    """Repite el tramo c0-c1 (cuadros), avanzando y subiendo lo mismo cada vez, y funde la unión."""
    if not veces: return M
    m = min(n, c0); w = suave(np.arange(1, m + 1) / (m + 1)); K = {k: g.as_quat() for k, g in M['G'].items()}; pin = {}
    for k, g in M['G'].items(): a, b = g[c1 - m:c1], g[c0 - m:c0]; pin[k] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_quat()
    v = np.diff(M['C'], axis=0, prepend=M['C'][:1]); vi = v.copy(); vi[c1 - m:c1] += (v[c0 - m:c0] - v[c1 - m:c1]) * w[:, None]; orden = [(0, c1, True)] + [(c0, c1, True)] * (veces - 1) + [(c0, len(v), False)]
    G = {k: Ro.from_quat(np.concatenate([np.concatenate([K[k][a:z - m], pin[k]]) if u else K[k][a:z] for a, z, u in orden])) for k in K}; V = np.concatenate([(vi if u else v)[a:z] for a, z, u in orden]); return dict(G=G, C=M['C'][0] + np.cumsum(V, 0) - V[0])


def ritmo(M, t):
    """Cambia el tiempo: t son los cuadros (con decimales) de donde sale cada cuadro nuevo."""
    n = np.arange(len(M['C'])); t = np.clip(t, 0, n[-1]); return dict(G={k: mv.Slerp(n, g)(t) for k, g in M['G'].items()}, C=np.stack([np.interp(t, n, M['C'][:, k]) for k in range(3)], 1))


def quietos(M, l, vel=.32, minimo=5, h='ball_'):
    """Ratos en que el pie (o la mano) está quieto: [desde, hasta, lugar]."""
    b = mv.puntos(M)[:, I[h + l]]; v = np.linalg.norm(np.gradient(gaussian_filter1d(b, 1, axis=0), axis=0), axis=1) * 30; o = []; i = 0
    while i < len(b):
        j = i
        while j < len(b) and v[j] < vel: j += 1
        if j - i >= minimo:
            c = np.median(b[i:j], 0)
            if o and np.linalg.norm(o[-1][2] - c) < .09: o[-1][1] = j - 1
            else: o.append([i, j - 1, c])
        i = max(j, i + 1)
    return o


def por_tramos(T, A, n):
    """Valor constante mientras pisa y paso suave de uno a otro. A: (k, d)."""
    A = np.asarray(A, float); o = np.zeros((n, A.shape[1])); o[:T[0][0]] = A[0]
    for i, (a, z, *_) in enumerate(T):
        o[a:z + 1] = A[i]; b = T[i + 1][0] if i + 1 < len(T) else n
        if i + 1 < len(T): s = suave(np.arange(1, b - z) / (b - z)); o[z + 1:b] = A[i] + (A[i + 1] - A[i]) * s[:, None]
        else: o[z + 1:] = A[i]
    return o


def pisa(M, T, meta, cadera, piso=None, abre=6., plano=True, arco=None, fuera=0.):
    """T: ratos quietos por pie; meta: lugar del nudillo del pie en cada uno (con y = altura del piso donde pisa); cadera: función que ajusta la cadera."""
    G, C = M['G'], M['C']; n = len(C); R = mv.REPOSO; P = mv.puntos(M); NU = {}; info = {}
    M['C'] = C = cadera(C)
    for l, s in (('l', 1), ('r', -1)):
        rf, rb = R[I['foot_' + l]], R[I['ball_' + l]]; F = G['foot_' + l]; b = P[:, I['ball_' + l]]; Ts, Ms = T[l], meta[l]; ab = abre if np.isscalar(abre) else abre[l]
        # giro del pie: en el momento más plano de cada pisada queda plano
        Q = []
        for a, z, _ in Ts:
            k = np.arange(a, z + 1); pit = F[k].apply([0, 0, 1.])[:, 1]; g = k[np.argsort(-pit)[:max(2, len(k) // 3)]]; f = F[g].mean(); fz = f.apply([0, 0, 1.]); y = np.arctan2(fz[0], fz[2]); y1 = np.clip(y, np.radians(s * ab) - .09, np.radians(s * ab) + .09); Q.append((yaw(y1) * f.inv()).as_rotvec())
        W = Ro.from_rotvec(por_tramos(Ts, Q, n)); F2 = W * F; 
        # mientras pisa, la punta no se levanta ni el pie se ladea
        dentro = np.zeros(n)
        for a, z, _ in Ts: dentro[a:z + 1] = 1
        dentro = gaussian_filter1d(dentro, 1.2); fz = F2.apply([0, 0, 1.]); y = np.arctan2(fz[:, 0], fz[:, 2]); pit = np.arcsin(np.clip(-fz[:, 1], -1, 1)); lat = Ro.from_rotvec(np.c_[np.zeros(n), y, np.zeros(n)]); limpio = lat * Ro.from_rotvec(np.c_[np.maximum(pit, 0), np.zeros((n, 2))]); F2 = F2 * Ro.from_rotvec((F2.inv() * limpio).as_rotvec() * dentro[:, None]); G['foot_' + l] = F2; pit = np.maximum(np.arcsin(np.clip(-F2.apply([0, 0, 1.])[:, 1], -1, 1)), 0)
        if plano: B = F2 * Ro.from_rotvec(np.c_[-pit * dentro, np.zeros((n, 2))]); G['ball_' + l] = B
        else: G['ball_' + l] = F2
        D = por_tramos(Ts, [np.array(m) + [0, rb[1], 0] - t[2] for t, m in zip(Ts, Ms)], n); q = b + D
        for (a, z, _), m in zip(Ts, Ms): q[a:z + 1] = np.array(m) + [0, rb[1], 0]
        q = q + (gaussian_filter1d(q, 1.1, axis=0) - q) * (1 - (dentro > .98))[:, None]
        if arco and l in arco: a, z, h = arco[l]; q[a:z + 1, 1] += h * np.sin(np.pi * np.linspace(0, 1, z - a + 1))
        if piso is not None:  # la punta y el talón libran el filo del escalón
            for _ in range(3):
                suelas = [q + G['ball_' + l].apply([0, -rb[1], PUNTA]), q + F2.apply([0, -rb[1], 0]), q + F2.apply([0, -rb[1], rf[2] - rb[2] + TALON])]; falta = np.max([piso(e[:, 2]) - e[:, 1] for e in suelas], 0) + .012 * (dentro < .5); falta[dentro > .5] = 0; f = np.maximum(falta, 0)
                if f.max() < .002: break
                e = np.array([max(f[max(0, i - 4):i + 5]) for i in range(n)]); q[:, 1] += gaussian_filter1d(e, 1.6) * (1 - dentro)
        NU[l] = q + F2.apply(rf - rb); info[l] = q
    # la pierna nunca se estira de más: si no alcanza, baja la cadera
    falta = np.zeros(n); P = mv.puntos(M)
    for l in 'lr': a = P[:, I['thigh_' + l]]; L = largo(l) * .992; dh = np.linalg.norm((NU[l] - a)[:, ::2], axis=1); falta = np.maximum(falta, a[:, 1] - NU[l][:, 1] - np.sqrt(np.maximum(L ** 2 - dh ** 2, 0)))
    e = np.maximum(falta, 0); C[:, 1] -= gaussian_filter1d(np.array([e[max(0, i - 2):i + 3].max() for i in range(n)]), 2); P = mv.puntos(M); info['baja'] = e.max()
    for l in 'lr':
        a, k, t = (P[:, I[h + '_' + l]] for h in ('thigh', 'calf', 'foot')); polo = k - (a + t) / 2 + G['thigh_' + l].apply([0, 0, 1.]) * .05 + G['pelvis'].apply([0, 0, 1.]) * .05 + np.array([fuera if l == 'l' else -fuera, 0, 0]) * np.clip((t[:, 1:2] - .12) / .15, 0, 1); k2, t2 = mv.dos(a, k, t, NU[l], polo); u = lambda x, y: Ro.concatenate([gira(p, q) for p, q in zip(x, y)]); G['thigh_' + l] = u(k - a, k2 - a) * G['thigh_' + l]; G['calf_' + l] = u(t - k, t2 - k2) * G['calf_' + l]
    return info


def largo(l): R = mv.REPOSO; return np.linalg.norm(R[I['calf_' + l]] - R[I['thigh_' + l]]) + np.linalg.norm(R[I['foot_' + l]] - R[I['calf_' + l]])


def inclina(M, tope):
    """Lleva la inclinación media de cada parte del tronco a un rango cómodo, sin quitarle su vaivén."""
    G = M['G']; f = G['spine_05'].apply([0, 0, 1.]); y = gaussian_filter1d(np.unwrap(np.arctan2(f[:, 0], f[:, 2])), 8); lat = yaw(y).apply([1., 0, 0])
    for h, r in tope.items():
        z = G[h].apply([0, 0, 1.])[:, 1]; a = np.degrees(np.median(np.arcsin(np.clip(z, -1, 1)))); q = np.clip(a, *r) - a; G[h] = Ro.from_rotvec(lat * np.radians(-q)) * G[h]
    return M


def alinea(M, y0=0.):
    """Avanza derecho: quita el rumbo medio, pero deja el balanceo de cadera y hombros."""
    f = M['G']['pelvis'].apply([0, 0, 1.]); y = gaussian_filter1d(np.unwrap(np.arctan2(f[:, 0], f[:, 2])), 18, mode='nearest'); q = yaw(y0 - y); M['G'] = {k: q * g for k, g in M['G'].items()}; return M


def fin_quieto(M, k0, Q, n=22, sigue=30):
    """Desde el cuadro k0 el tronco y los brazos pasan a estar de pie, tranquila (postura Q)."""
    m = k0 + n + sigue; T = len(M['C']); u = np.minimum(np.arange(m), T - 1); w = suave((np.arange(m) - k0) / n); f = np.arange(m) - k0; qi = np.clip(f, 0, len(Q['C']) - 1)
    for h in M['G']: a = M['G'][h][u]; b = Q['G'][h][qi]; M['G'][h] = a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])
    C = M['C'][u]; M['C'] = C; return w


def tramo(M, a, z): return dict(G={k: g[a:z] for k, g in M['G'].items()}, C=M['C'][a:z].copy())


def al_frente(M, a, z):
    """Gira toda la toma para que entre los cuadros a y z avance derecho hacia +Z, y empiece en el origen."""
    d = M['C'][z] - M['C'][a]; q = yaw(-np.arctan2(d[0], d[2])); M['G'] = {k: q * g for k, g in M['G'].items()}; M['C'] = q.apply(M['C'] - M['C'][a] * [1, 0, 1]); return M


def une(A, B, n=12):
    """A seguida de B: B se corre a donde terminó A y se funden n cuadros."""
    w = suave(np.arange(1, n + 1) / (n + 1)); C = B['C'] + (A['C'][-1] - B['C'][n - 1]) * [1, 0, 1]; G = {}
    for h in A['G']: a, b = A['G'][h][-n:], B['G'][h][:n]; G[h] = Ro.concatenate([A['G'][h][:-n], a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None]), B['G'][h][n:]])
    return dict(G=G, C=np.concatenate([A['C'][:-n], A['C'][-n:] * (1 - w[:, None]) + C[:n] * w[:, None], C[n:]]))


FILO_SUBE, FILO_BAJA = .15, -.055  # del filo del escalón al nudillo del pie, al subir y al bajar
PECHO = dict(spine_01=(-8, 4), spine_02=(-9, 2), spine_03=(-9, 0), spine_04=(-9, 0), spine_05=(-9, 0), neck_01=(-14, -6), neck_02=(-11, -4), head=(-12, -4))


def cierra(M, Q, T, meta, piso=None, n=16, dur=40, vuelo=13, abre=6.):
    """Se detiene: el pie de atrás se junta con el que ya llegó y el cuerpo pasa a la postura tranquila Q."""
    u = max('lr', key=lambda l: T[l][-1][0]); o = 'r' if u == 'l' else 'l'; mu = np.array(meta[u][-1]); mo = np.array([meta[o][-1][0], mu[1], mu[2] - .035]); N = len(M['C']); k = N - n
    B = tramo(Q, 0, n + dur); P = mv.puntos(B); B['C'] = B['C'] - (P[0, I['ball_l']] + P[0, I['ball_r']]) / 2 * [1, 0, 1] + [(mu[0] + mo[0]) / 2, mu[1], (mu[2] + mo[2]) / 2]; w = suave(np.arange(1, n + 1) / (n + 1)); G = {}
    for h in M['G']: a, b = M['G'][h][-n:], B['G'][h][:n]; G[h] = Ro.concatenate([M['G'][h][:-n], a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None]), B['G'][h][n:]])
    M = dict(G=G, C=np.concatenate([M['C'][:-n], M['C'][-n:] * (1 - w[:, None]) + B['C'][:n] * w[:, None], B['C'][n:]])); L = len(M['C']); T = {l: [list(t) for t in T[l]] for l in 'lr'}; m = {l: [list(q) for q in meta[l]] for l in 'lr'}
    T[u][-1][1] = L - 1; sale = max(T[o][-1][0] + 3, min(T[o][-1][1], T[u][-1][0] + 8)); T[o][-1][1] = sale; T[o].append([sale + vuelo, L - 1, None]); m[o].append(mo); P = mv.puntos(M)
    for l in 'lr':
        for t in T[l]: t[2] = P[t[0], I['ball_' + l]]
    pisa(M, T, m, lambda C: C, piso, abre=abre, arco={o: (sale, sale + vuelo, .045)}); return M, k


def tiempos(n, v, k):
    """Va a su ritmo y al detenerse baja la velocidad."""
    t = [0.]
    while t[-1] < n - 1: t.append(t[-1] + v + (1 - v) * suave((t[-1] - k) / 14))
    return np.array(t)


def escalera(M, Q, c, a, z, veces, v, alto=.175, huella=.29, sube=True, ancho=.07):
    """Un pie por escalón, todos iguales. Al subir, el filo del escalón q queda en z = q·huella; al bajar, en (N-q+1)·huella."""
    R = mv.REPOSO; M = ciclo(tramo(al_frente(M, *c), a, z), c[0] - a, c[1] - a, veces); M = inclina(M, PECHO if sube else {k: (max(r[0], -5), r[1]) for k, r in PECHO.items()}); T = {l: quietos(M, l) for l in 'lr'}
    K = sorted([(t[0], l, i, t[2]) for l in 'lr' for i, t in enumerate(T[l])], key=lambda k: k[0]); y0 = min(k[3][1] for k in K); paso = np.median([abs(p[3][1] - q[3][1]) for p, q in zip(K, K[1:]) if abs(p[3][1] - q[3][1]) > .12]); niv = [int(round((k[3][1] - y0) / paso)) for k in K]; N = max(niv)
    hz = (lambda q: q * huella + FILO_SUBE) if sube else (lambda q: (N - q + 1) * huella + FILO_BAJA); en = [i for i, q in enumerate(niv) if 0 < q < N]; m = np.polyfit([K[i][3][2] for i in en], [hz(niv[i]) for i in en], 1); meta = {l: [None] * len(T[l]) for l in 'lr'}; llego = False
    for (t, l, i, c_), q in zip(K, niv): esc = 0 < q < N or (q == (N if sube else 0) and not llego and i > 0); llego |= esc and q in (0, N); meta[l][i] = [ancho if l == 'l' else -ancho, q * alto, hz(q) if esc else np.polyval(m, c_[2])]
    x0 = gaussian_filter1d(M['C'][:, 0], 25, mode='nearest'); yp = R[I['pelvis'], 1]
    cad = lambda C: np.stack([(C[:, 0] - x0) * .9, yp + (C[:, 1] - yp - y0 + R[I['ball_l'], 1]) * alto / paso, np.polyval(m, C[:, 2])], 1)
    piso = (lambda q: np.clip(np.floor(q / huella), 0, N) * alto) if sube else (lambda q: np.clip(N - np.floor(q / huella), 0, N) * alto)
    inf = pisa(M, T, meta, cad, piso); print('baja cadera', round(inf['baja'], 3), 'paso toma', round(paso, 3), 'niveles', niv, 'mapa z', m.round(2)); M, k = cierra(M, Q, T, meta, piso); M = ritmo(M, tiempos(len(M['C']), v, k)); return M, dict(escalones=[N, alto, huella])


def revisa(M, piso=None):
    """Lo que se mide: rodillas, estiramiento de piernas, giro entre cadera y pecho, y qué tanto se entierra la suela."""
    P = mv.puntos(M); o = {}; R = mv.REPOSO; G = M['G']
    for l in 'lr':
        a, k, t, b = (P[:, I[h + '_' + l]] for h in ('thigh', 'calf', 'foot', 'ball')); u, f = mv.uni(k - a), mv.uni(t - k); fl = np.degrees(np.arccos(np.clip((u * f).sum(1), -1, 1))); frente = G['pelvis'].inv().apply(mv.uni(k - (a + t) / 2 + 1e-9)); o['rodilla_' + l] = [round(float(fl.min())), round(float(fl.max()))]; o['atras_' + l] = int(((frente[:, 2] < 0) & (fl > 15)).sum())
        if piso is not None: s = [b + G['ball_' + l].apply([0, -R[I['ball_' + l], 1], PUNTA]), t + G['foot_' + l].apply([0, -R[I['foot_' + l], 1], TALON])]; o['entierra_mm_' + l] = round(float(max((piso(e[:, 2]) - e[:, 1]).max() for e in s)) * 1000)
    g = (G['pelvis'].inv() * G['spine_05']).as_euler('YXZ', degrees=True); o['pecho_cadera'] = np.abs(g).max(0).round().tolist(); o['pelvis'] = np.abs(G['pelvis'].as_euler('YXZ', degrees=True)).max(0).round().tolist(); v = np.diff(M['C'], axis=0) * 30; o['tiron'] = round(float(np.abs(np.diff(v, axis=0) * 30).max()), 1); return o


# El árbol: inclinación, lugar del tronco y una rama por cada apoyo (altura de la suela o de la mano).
ARBOL = dict(z0=.865, tan=.27, radio=.125, pies=dict(l=[.36, .64, .99], r=[.31, .70, .94]), manos=dict(l=[1.24, 1.52, 1.84, 2.13], r=[1.50, 1.82, 2.16]), x=dict(pies=.155, manos=.165), dz=dict(pies=-.13, manos=-.11))


def trepa(M, Q, a=20, z=330, v=1.12):
    """Sube al árbol, se queda arriba un momento y baja: pie y mano contrarios, siempre tres apoyos."""
    A = ARBOL; M = tramo(al_frente(M, 30, 150), a, z); M = inclina(M, dict(neck_01=(-16, 4), neck_02=(-12, 8), head=(-10, 14))); T = {l: quietos(M, l) for l in 'lr'}; H = {l: [t for t in quietos(M, l, vel=.22, minimo=7, h='middle_01_') if t[2][1] > 1.12] for l in 'lr'}; eje = lambda y: A['z0'] + A['tan'] * y; R = mv.REPOSO
    elige = lambda op, y: min(op, key=lambda q: abs(q - y)); meta = {l: [] for l in 'lr'}
    for l, s in (('l', 1), ('r', -1)):
        for i, t in enumerate(T[l]): y = t[2][1] - R[I['ball_l'], 1]; piso = y < .15; h = 0. if piso else elige(A['pies'][l], y); meta[l].append([s * (.085 if piso else A['x']['pies']), h, t[2][2] if piso else eje(h) + A['dz']['pies']])
    n = len(M['C']); d = np.mean([por_tramos(T[l], [np.array(m) + [0, R[I['ball_l'], 1], 0] - t[2] for t, m in zip(T[l], meta[l])], n) for l in 'lr'], 0); d = gaussian_filter1d(d, 7, axis=0, mode='nearest'); x0 = gaussian_filter1d(M['C'][:, 0], 25, mode='nearest')
    inf = pisa(M, T, meta, lambda C: np.c_[(C[:, 0] - x0) * .9, C[:, 1:] + d[:, 1:]], None, abre=dict(l=14., r=14.), plano=False, fuera=.10); print('baja cadera', round(inf['baja'], 3)); M, k = cierra(M, Q, T, meta)
    arriba = max(T['l'][2 if len(T['l']) > 4 else 1][0], 0); t = [0.]; j0, j1 = [q for q in T['r'] if q[2][1] > .9][0][:2]
    while t[-1] < len(M['C']) - 1: w = suave((t[-1] - j0 - 4) / 8) * (1 - suave((t[-1] - j1 + 10) / 8)); t.append(t[-1] + v + (.42 - v) * w + (1 - v) * suave((t[-1] - k) / 14))
    t = np.array(t); M = ritmo(M, t); seg = lambda q: round(float(np.interp(q, t, np.arange(len(t))) / 30), 2); ag = {}
    for l, s in (('l', 1), ('r', -1)):
        ag[l] = []
        for a_, z_, c in H[l]:
            h = elige(A['manos'][l], c[1])
            if ag[l] and ag[l][-1][2] == h: ag[l][-1][1] = seg(z_)
            else: ag[l].append([seg(a_), seg(z_), h])
    ramas = [[round(s * A['x'][q], 3), h, round(eje(h) + A['dz'][q], 3), q[0]] for q in ('pies', 'manos') for l, s in (('l', 1), ('r', -1)) for h in A[q][l]]
    return M, dict(arbol=dict(z0=A['z0'], tan=A['tan'], radio=A['radio'], ramas=ramas, agarra=ag, arriba=[seg(j0), seg(j1)], pies={l: [[seg(q[0]), seg(q[1]), m[1]] for q, m in zip(T[l], meta[l])] for l in 'lr'}))


def tranquila(M):
    """La postura de pie con la que termina."""
    Q = inclina(mv.coloca(M, 15), dict(spine_03=(-3, 3), spine_04=(-4, 2), spine_05=(-5, 2), neck_01=(-9, -4), neck_02=(-6, -2), head=(-3, 1))); f = Q['G']['pelvis'][:60].mean().apply([0, 0, 1.]); q = yaw(-np.arctan2(f[0], f[2])); return dict(G={k: q * g for k, g in Q['G'].items()}, C=q.apply(Q['C']))


# nombre de la receta: toma, cuadros del ciclo, tramo, veces que se repite, velocidad
RECETAS = dict(sube=lambda lee: escalera(mv.coloca(lee('14_23'), 2), tranquila(lee('139_02')), (52, 105), 22, 132, 2, 1.42), baja=lambda lee: escalera(mv.coloca(lee('14_21'), 2), tranquila(lee('139_02')), (192, 245), 160, 276, 2, 1.42, sube=False), trepa=lambda lee: trepa(mv.coloca(lee('14_34'), 2), tranquila(lee('139_02'))))
