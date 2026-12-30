# RLR · Biblioteca de movimientos: recorta, limpia, hace bucles, clava los pies y empaca — Ricardo López Reyero
"""python3 biblioteca.py CAPTURAS CUERPO.glb CARA.glb SALIDA [nombre ...]
Cada renglón de tabla.txt: nombre | captura | desde-hasta (s) | bucle o una | grupo | opciones"""
import sys, os, json, struct, numpy as np
from concurrent.futures import ProcessPoolExecutor
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ); import pasa as mv, escala
from pasa import yaw, Ro, I, gaussian_filter1d
_RLR = "Ricardo López Reyero"
LL = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'spine_04', 'spine_05', 'neck_01', 'neck_02', 'head'] + [h + '_' + l for l in 'lr' for h in ('clavicle', 'upperarm', 'lowerarm', 'hand', 'thigh', 'calf', 'foot', 'ball')]
GR = dict(pelvis=.105, spine_03=.10, spine_05=.105, head=.085, lowerarm_l=.045, lowerarm_r=.045, hand_l=.025, hand_r=.025, calf_l=.055, calf_r=.055, foot_l=.05, foot_r=.05, middle_02_l=.012, middle_02_r=.012)


def suaviza(M, s):
    """Quita el temblor de la captura sin comerse el movimiento."""
    for k, g in M['G'].items():
        q = g.as_quat(); sg = np.cumprod(np.where((q[1:] * q[:-1]).sum(1) < 0, -1, 1)); q[1:] *= sg[:, None]; q = gaussian_filter1d(q, s, axis=0); M['G'][k] = Ro.from_quat(q)
    M['C'] = gaussian_filter1d(M['C'], s, axis=0); return M


def corte(M, a, z): return dict(G={k: g[a:z] for k, g in M['G'].items()}, C=M['C'][a:z].copy())


def rumbo(M, a, z):
    """Hacia dónde camina entre dos cuadros, para que siempre avance derecho al frente (o de lado, o atrás)."""
    d = M['C'][z] - M['C'][a]; return np.arctan2(d[0], d[2])


def gira_y(M, y): q = yaw(y); return dict(G={k: q * g for k, g in M['G'].items()}, C=q.apply(M['C']))


def mejor_bucle(M, a, z, dmin, dmax, vmin=0.):
    """Busca los dos cuadros más parecidos (postura y velocidad) para que el bucle no se note."""
    P = mv.puntos(M); L = [I[h] for h in ('foot_l', 'foot_r', 'ball_l', 'ball_r', 'calf_l', 'calf_r', 'hand_l', 'hand_r', 'lowerarm_l', 'lowerarm_r', 'head', 'spine_05')]; y = np.unwrap(np.arctan2(*(M['G']['pelvis'].apply([0, 0, 1.])[:, [0, 2]].T))); y = gaussian_filter1d(y, 6); q = yaw(-y); X = np.stack([q.apply(P[:, k] - P[:, I['pelvis']] * [1, 0, 1]) for k in L], 1); Vv = np.gradient(X, axis=0) * 6; X = np.concatenate([X, Vv], 1).reshape(len(X), -1); m = (9e9, a, z)
    for i in range(a, z - dmin):
        j = np.arange(i + dmin, min(z, i + dmax)); 
        if len(j): d = np.linalg.norm(X[j] - X[i], axis=1) / np.sqrt(X.shape[1]) + .02 * abs(y[j] - y[i]) - 1e-4 * (j - i); d = d + 9 * (np.linalg.norm((M['C'][j] - M['C'][i])[:, [0, 2]], axis=1) < vmin * (j - i) / 30); k = d.argmin(); m = min(m, (float(d[k]), i, int(j[k])))
    return m


def bucle(M, i, j, n=9):
    """Cierra el bucle: los últimos cuadros se funden con los que venían antes del inicio."""
    n = min(n, i, (j - i) // 3); f0, f1 = M['G']['pelvis'][i].apply([0, 0, 1.]), M['G']['pelvis'][j].apply([0, 0, 1.]); dy = np.arctan2(f1[0], f1[2]) - np.arctan2(f0[0], f0[2]); dy = (dy + np.pi) % (2 * np.pi) - np.pi; o = corte(M, i, j + 1); T = j - i + 1
    g = yaw(-dy * np.linspace(0, 1, T)); o['G'] = {k: g * v for k, v in o['G'].items()}; dC = np.gradient(o['C'], axis=0); dC = g.apply(dC); C = np.cumsum(np.vstack([[0, 0, 0], (dC[1:] + dC[:-1]) / 2]), 0); C[:, 1] = o['C'][:, 1]; o['C'] = C
    if n < 2: return o
    w = np.linspace(0, 1, n + 1)[1:]; w = w * w * (3 - 2 * w)
    for k, v in o['G'].items():
        a = M['G'][k][i - n + 1:i + 1]; b = v[T - n:]; o['G'][k] = Ro.concatenate([v[:T - n], b * Ro.from_rotvec((b.inv() * a).as_rotvec() * w[:, None])])
    o['C'][T - n:, 1] += (M['C'][i - n + 1:i + 1, 1] - o['C'][T - n:, 1]) * w; return o


def al_piso(M, ref=0.):
    """Acostada o sentada en el piso: que nada quede bajo el suelo ni flotando."""
    P = mv.puntos(M); b = np.min([P[:, I[h], 1] - r for h, r in GR.items()], 0); M['C'][:, 1] += gaussian_filter1d(np.maximum(-b, 0), 3); return M


def apoyos(M, vel=.16):
    """Lugares donde el pie se queda quieto: sirven para poner escalones y para medir."""
    P = mv.puntos(M); o = []
    for l in 'lr':
        b = P[:, I['ball_' + l]]; v = np.linalg.norm(np.gradient(gaussian_filter1d(b, 1, axis=0), axis=0), axis=1) * 30; i = 0
        while i < len(b):
            j = i
            while j < len(b) and v[j] < vel: j += 1
            if j - i >= 5: o.append([l, i, j, *np.median(b[i:j], 0).round(3).tolist()])
            i = max(j, i + 1)
    return o


def hace(r):
    n, f, ran, tipo, grupo, op = r; mv.REPOSO = R0
    if tipo == 'receta': M, inf = escala.RECETAS[op](lambda q: mv.pasa(f'{BVH}/{q}.bvh')); inf['resbala_mm'] = round(float(np.max(mv.resbala(M) or [0])) * 1000, 1); return empaca(n, f, grupo, {}, M, inf, 'una', 30)
    op = dict((q.split('=') + ['1'])[:2] for q in op.split()); M = mv.pasa(f'{BVH}/{f}.bvh'); T = len(M['C']); a, z = [min(T - 1, max(0, int(float(q) * 30))) for q in ran.split('-')] if ran else (2, T - 1); M = suaviza(M, float(op.get('suave', .8))); inf = {}
    if 'espejo' in op: M = espejo(M)
    if tipo == 'bucle':
        dmin, dmax = [int(float(q) * 30) for q in op.get('dura', '.7-1.5').split('-')]; d, i, j = mejor_bucle(M, max(a, 10), z, dmin, dmax, float(op.get('minimo', .45)) if 'anda' in op else 0.); inf['parecido'] = round(d, 4); M = bucle(M, i, j, int(op.get('funde', 9)))
    else: M = corte(M, a, z + 1)
    if grupo in ('pie', 'andar') and 'libre' not in op or 'derecha' in op: M = endereza(M)
    if 'libre' not in op: M = pega_brazos(M)
    M = mv.coloca(M)
    if 'anda' in op or op.get('va'):  # avanza en línea recta
        y = rumbo(M, 0, -1); quiere = dict(frente=0, lado=np.pi / 2, atras=np.pi).get(op.get('va', 'frente'), 0); M = gira_y(M, quiere - y) if op.get('va') != 'lado' else gira_y(M, (np.pi / 2 if np.cos(y - np.pi / 2) > 0 else -np.pi / 2) - y); M['C'] -= M['C'][0] * [1, 0, 1]
        if tipo == 'bucle': t = np.linspace(0, 1, len(M['C']))[:, None]; q = 0; e = M['C'][-1] * [1, 0, 0]; M['C'] -= t * (e if op.get('va') != 'lado' else M['C'][-1] * [0, 0, 1])
    if 'piso' in op: M = al_piso(M)
    if 'quieto' in op: M['C'][:, [0, 2]] -= np.linspace(0, 1, len(M['C']))[:, None] * (M['C'][-1] - M['C'][0])[[0, 2]]
    if 'escalon' in op:
        if 'pisos' in op: mv.planta(M, vel=.35, pisos=[float(q) for q in op['pisos'].split(',')])
        inf['apoyos'] = apoyos(M)
    elif 'libre' not in op: antes = mv.planta(M, float(op.get('alto', .035)), float(op.get('vel', .5))); inf['resbalaba_mm'] = round(float(np.max(antes or [0])) * 1000)
    r_ = mv.resbala(M); inf['resbala_mm'] = round(float(np.max(r_ or [0])) * 1000, 1); P = mv.puntos(M)
    if 'asiento' in op: k = int(np.argmin(P[:, I['pelvis'], 1])); s = slice(max(0, k - 6), k + 7); inf['asiento'] = np.median(P[s, I['pelvis']], 0).round(3).tolist()
    return empaca(n, f, grupo, op, M, inf, tipo, 30 if 'rapido' in op or grupo in ('andar', 'baile', 'deporte') else 20)


def empaca(n, f, grupo, op, M, inf, tipo, fps):
    T = len(M['C']); m = max(2, int(round((T - 1) / 30 * fps)) + 1); u = np.linspace(0, T - 1, m); C = np.stack([np.interp(u, np.arange(T), M['C'][:, k]) for k in range(3)], 1); W = {k: mv.Slerp(np.arange(T), v)(u) for k, v in M['G'].items()}; Q = np.zeros((m, len(LL), 3))
    for i, h in enumerate(LL):
        p = mv.HUESOS[mv.PADRE[I[h]]]
        while p != 'root' and p not in W: p = mv.HUESOS[mv.PADRE[I[p]]]
        q = (W[p].inv() * W[h] if p != 'root' else W[h]).as_quat(); q *= np.where(q[:, 3:] < 0, -1, 1); Q[:, i] = q[:, :3]
    paso = C[-1] - C[0]; return n, dict(dura=round((T - 1) / 30, 3), cuadros=m, bucle=tipo == 'bucle', grupo=grupo, captura=f, paso=[round(float(q), 4) for q in paso], **inf, **{k: v for k, v in op.items() if k in ('va', 'base')}), np.round(np.c_[Q.reshape(m, -1), C / 8] * 32767).astype('<i2')


def endereza(M, cuales=('spine_03', 'spine_04', 'spine_05', 'neck_01', 'neck_02', 'head')):
    """Quita la inclinación fija que traía cada actor: de pie, la cabeza mira al frente y el pecho va derecho."""
    tope = dict(spine_03=(-3, 3), spine_04=(-4, 2), spine_05=(-5, 2), neck_01=(-9, -4), neck_02=(-6, -2), head=(-3, 1)); G = M['G']; f = G['spine_05'].apply([0, 0, 1.]); y = np.unwrap(np.arctan2(f[:, 0], f[:, 2])); y = gaussian_filter1d(y, 8); lat = yaw(y).apply([1., 0, 0])
    for h in cuales: z = G[h].apply([0, 0, 1.])[:, 1]; a = np.degrees(np.median(np.arcsin(np.clip(z, -1, 1)))); q = np.clip(a, *tope[h]) - a; G[h] = Ro.from_rotvec(lat * np.radians(-q)) * G[h]
    return M


def pega_brazos(M, quiere=8., tope=11.):
    """Los actores traían los brazos despegados del cuerpo: cuando cuelgan, se acercan unos grados."""
    G = M['G']
    for l, s in (('l', 1), ('r', -1)):
        d0 = mv.uni(mv.REPOSO[I['lowerarm_' + l]] - mv.REPOSO[I['upperarm_' + l]]); d = G['spine_04'].inv().apply(G['upperarm_' + l].apply(d0)); a = np.degrees(np.arctan2(s * d[:, 0], -d[:, 1])); f = np.degrees(np.arccos(np.clip(-d[:, 1], -1, 1))); w = np.clip((62 - f) / 30, 0, 1); q = gaussian_filter1d(np.clip(a - quiere, 0, tope) * w, 2); e = Ro.from_rotvec(G['spine_04'].apply([0, 0, 1.]) * np.radians(-s * q)[:, None])
        for h in ('upperarm_', 'lowerarm_', 'hand_'): G[h + l] = e * G[h + l]
    return M


def espejo(M):
    o = {}
    for k, g in M['G'].items(): q = g.as_quat() * [1, -1, -1, 1]; o[k[:-2] + ('_r' if k.endswith('_l') else '_l') if k[-2:] in ('_l', '_r') else k] = Ro.from_quat(q)
    return dict(G=o, C=M['C'] * [-1, 1, 1])


def _ini(b, r): global BVH, R0; BVH, R0 = b, r


if __name__ == '__main__':
    BVH, gb, gc, SAL = sys.argv[1:5]; R0 = mv.desde_glb(gb, gc); T = [[c.strip() for c in l.split('|')] for l in open(AQ + '/tabla.txt') if l.strip() and l[0] != '#']; T = [(t + [''] * 6)[:6] for t in T]
    if sys.argv[5:]: T = [t for t in T if t[0] in sys.argv[5:]]
    with ProcessPoolExecutor(initializer=_ini, initargs=(BVH, R0)) as ex: S = list(ex.map(hace, T))
    b, C = bytearray(), {}
    for n, i, q in S: i['en'] = len(b) // 2; C[n] = i; b += q.tobytes()
    h = json.dumps(dict(autor='RLR · Ricardo López Reyero', huesos=LL, clips=C, partes=dict(d=[0, len(b) // 2, 'h'])), ensure_ascii=False, separators=(',', ':')).encode(); h += b' ' * (-(len(h) + 8) % 4); open(SAL, 'wb').write(b'RLR5' + struct.pack('<I', len(h)) + h + b); print(len(S), 'movimientos', round(sum(i['dura'] for i in C.values())), 's', round(os.path.getsize(SAL) / 1e6, 2), 'MB')
    for n, i in C.items(): print(n, i['dura'], 'paso', i['paso'], *(f'{k}={i[k]}' for k in ('parecido', 'resbalaba_mm', 'resbala_mm') if k in i))
