# RLR · Junta a todos los que ya se hicieron para la isla: la lista y sus figuras de lejos, de 20 en 20 — Ricardo López Reyero
#   lo corre: python3 isla.py junta SALIDA/ ISLA      lee vNN.json y vNN.npz; escribe gente.json y lejos.0.glb, lejos.1.glb…
# En cada paquete van cinco mujeres y cinco hombres de visita, y otro tanto del equipo: un celular baja sólo los primeros y ya tiene de todos.
import json, struct, sys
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


def junta(SAL):
    fichas = sorted((json.loads(x.read_text()) for g in ('v[56]*.json', 'h[0-9]*.json') for x in SAL.glob(g)), key=lambda x: (x['sexo'], x['id'][:2] != 'v6', int(x['id'][2:] if x['sexo'] == 'f' else x['id'][1:]))); van = {}; P = {}
    for x in fichas: q = x['rol'] + ' ' + x['sexo']; x['lejos'] = van.get(q, 0) // POR_ROL; van[q] = van.get(q, 0) + 1; P.setdefault(x['lejos'], []).append(x['id'])
    for k, ids in P.items(): f = SAL / f'lejos.{k}.glb'; paquete(f, ids, SAL); print(f.name, len(ids), 'figuras', f.stat().st_size // 1024, 'KB')
    (SAL / 'gente.json').write_text(json.dumps(dict(autor='RLR · Ricardo López Reyero', formato=2, paquetes=len(P), personas=fichas), ensure_ascii=False, separators=(',', ':'))); print('gente.json', van)
