# RLR · Junta a todos los que ya se hicieron para la isla: la lista y sus figuras de lejos, de 20 en 20 — Ricardo López Reyero
#   lo corre: python3 isla.py junta SALIDA/ ISLA      lee vNN.json y vNN.npz; escribe gente.json y lejos.0.glb, lejos.1.glb…
# La isla baja cada día unos distintos (paquetesDeHoy, en su gente/generador.js); el catálogo siempre los enseña a todos.
import hashlib, json, struct, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np

_RLR = "Ricardo López Reyero"; POR_ROL = 5


def paquete(f, ids, SAL):
    import glb
    J = {'asset': {'version': '2.0', 'generator': 'Avatar · isla_junta.py'}, 'scene': 0, 'scenes': [{'nodes': []}], 'nodes': [], 'meshes': [], 'accessors': [], 'bufferViews': [], 'buffers': [{}]}; B = bytearray()

    def acc(a, tipo, comp, destino=34962, norm=False, mm=False):
        B.extend(b'\0' * (-len(B) % 4)); a = np.ascontiguousarray(a, {5126: '<f4', 5121: 'u1', 5123: '<u2'}[comp]); J['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes, target=destino)); B.extend(a.tobytes())
        J['accessors'].append(dict(bufferView=len(J['bufferViews']) - 1, componentType=comp, count=len(a), type=tipo, **({'normalized': True} if norm else {}), **(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if mm else {}))); return len(J['accessors']) - 1
    for v in ids:
        Z = np.load(SAL / f'{v}.npz')
        for k in (0, 1):
            col = np.concatenate([np.clip(Z[f'c{k}'], 0, 1) * 255, Z[f'z{k}'] * 60.], 1).round(); w = Z[f'w{k}']; pes = np.round(w / w.sum(1, keepdims=True) * 255).astype(int); pes[np.arange(len(pes)), pes.argmax(1)] += 255 - pes.sum(1)
            J['meshes'].append({'name': f'{v}.{k}', 'primitives': [{'attributes': dict(POSITION=acc(Z[f'p{k}'], 'VEC3', 5126, mm=True), NORMAL=acc(Z[f'n{k}'], 'VEC3', 5126), COLOR_0=acc(col, 'VEC4', 5121, norm=True), JOINTS_0=acc(Z[f'b{k}'], 'VEC4', 5121), WEIGHTS_0=acc(pes, 'VEC4', 5121, norm=True)), 'indices': acc(Z[f'i{k}'], 'SCALAR', 5123, 34963)}]})
            J['nodes'].append({'name': f'{v}.{k}', 'mesh': len(J['meshes']) - 1}); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
    B.extend(b'\0' * (-len(B) % 4)); J['buffers'][0]['byteLength'] = len(B); js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
    f.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(js) + len(B), len(js), 0x4E4F534A) + js + struct.pack('<II', len(B), 0x004E4942) + B); glb.comprime(f)


def viste(x):
    """Ningún pantalón del tono de la piel de quien lo trae (beige en las claras, café en las morenas): de lejos parecía que no traía. Se cambia por el primero que contraste con su blusa."""
    t, claro = x['tintables'], lambda h: (np.dot([(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)], [.21, .72, .07])) ** (1 / 2.2); luz = float(np.dot(x['piel'], [.21, .72, .07]))
    if not x['uniforme'] and t['pantalon'] in (('#cfc6b4', '#b9b4a8') if luz > .75 else ('#5b4636',)): t['pantalon'] = next(p for p in ('#4d6f8f', '#dfe1e0', '#26262b') if abs(claro(p) - claro(t['camisa'])) > .16)


def junta(SAL):
    """En los primeros paquetes, el equipo con algunas visitas (5 y 5 de cada rol); en los demás, sólo visitas: 10 mujeres y 10 hombres. Las visitas van revueltas, para que en cada paquete haya de todas las series."""
    fichas = [json.loads(x.read_text()) for g in ('v[567]*.json', 'h[0-9]*.json') for x in SAL.glob(g)]; se = SAL / 'senas.json'; se = json.loads(se.read_text()) if se.exists() else {}      # señas de las que se hicieron antes de que hubiera filtros
    for x in fichas: x.update({k: v for k, v in se.get(x['id'], {}).items() if k not in x})
    for x in fichas: viste(x)
    az = lambda x: hashlib.md5(x['id'].encode()).hexdigest(); P = {}; cola = {(r, s): sorted((x for x in fichas if x['rol'] == r and x['sexo'] == s), key=az) for r in ('staff', 'huesped') for s in 'fm'}; k = 0
    while any(cola.values()):
        con = bool(cola['staff', 'f'] or cola['staff', 'm'])
        for q, l in cola.items():
            for x in l[:POR_ROL if con else 2 * POR_ROL]: x['lejos'] = k; P.setdefault(k, []).append(x['id'])
            del l[:POR_ROL if con else 2 * POR_ROL]
        k += 1
    with ThreadPoolExecutor(16) as T: list(T.map(lambda z: paquete(SAL / f'lejos.{z[0]}.glb', z[1], SAL), P.items()))
    for v in SAL.glob('lejos.*.glb'): (int(v.name.split('.')[1]) in P) or v.unlink()
    fichas.sort(key=lambda x: (x['sexo'], x['id'][0], int(x['id'][1:]))); van = {r + ' ' + s: sum(x['rol'] == r and x['sexo'] == s for x in fichas) for r in ('staff', 'huesped') for s in 'fm'}
    (SAL / 'gente.json').write_text(json.dumps(dict(autor='RLR · Ricardo López Reyero', formato=2, paquetes=len(P), personas=fichas), ensure_ascii=False, separators=(',', ':'))); print('gente.json', len(fichas), 'personas en', len(P), 'paquetes', van, 'KB', (SAL / 'gente.json').stat().st_size // 1024)
