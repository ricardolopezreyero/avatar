# RLR · Isla La Encantada — Ricardo López Reyero
# Pasa la limpieza de labios (labios.py) a los .glb de las mujeres versión 7, completo y ligero. Lo viejo se guarda antes en guarda/v7_antes_labios.
#   python3 pasa.py <carpeta de la gente> <carpeta de guarda> [ids]
import io, json, os, shutil, struct, sys; from concurrent.futures import ProcessPoolExecutor; import numpy as np; from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from labios import limpia
_RLR = "Ricardo López Reyero"
def uno(a):
    D, G, n = a; f = f'{D}/{n}'; g = f'{G}/{n}'
    if os.path.exists(g): return n, 'ya', 0, 0
    b = open(f, 'rb').read(); k = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + k]); B = b[28 + k:]; im = next(x for x in j['images'] if x['name'] in ('cara', 'cara_lig')); vi = im['bufferView']; v = j['bufferViews'][vi]
    o = B[v.get('byteOffset', 0):][:v['byteLength']]; r, c = limpia(np.array(Image.open(io.BytesIO(o)).convert('RGB')))
    if c < 2: return n, 'limpia', 0, 0
    for q in (92, 88, 84, 80, 76, 70):
        s = io.BytesIO(); Image.fromarray(r).save(s, 'WEBP', quality=q, method=6); w = s.getvalue()
        if len(w) < len(o) * 1.12: break
    # se rearma el binario: las demás piezas, tal cual; todas a múltiplos de 4 (en el orden en que estaban)
    N = bytearray(); V = j['bufferViews']
    for i in sorted(range(len(V)), key=lambda i: (V[i].get('buffer', 0), V[i].get('byteOffset', 0))):
        x = V[i]; e = x.get('extensions', {}).get('EXT_meshopt_compression') or x.get('extensions', {}).get('KHR_meshopt_compression'); t = e or x
        if t.get('buffer', 0) != 0: continue
        d = w if i == vi else B[t.get('byteOffset', 0):][:t['byteLength']]; N += b'\0' * (-len(N) % 4); t['byteOffset'] = len(N); t['byteLength'] = len(d); N += d
    N += b'\0' * (-len(N) % 4); j['buffers'][0]['byteLength'] = len(N); J = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); J += b' ' * (-len(J) % 4)
    shutil.copy2(f, g); z = struct.pack('<4sII', b'glTF', 2, 28 + len(J) + len(N)) + struct.pack('<I4s', len(J), b'JSON') + J + struct.pack('<I4s', len(N), b'BIN\0') + bytes(N); open(f + '.tmp', 'wb').write(z); os.replace(f + '.tmp', f); return n, q, len(b), len(z)
if __name__ == '__main__':
    D, G = sys.argv[1:3]; os.makedirs(G, exist_ok=True); L = sys.argv[3].split(',') if len(sys.argv) > 3 else [p['id'] for p in json.load(open(f'{D}/gente.json'))['personas'] if p['id'].startswith('v7') and len(p['id']) > 2 and os.path.exists(f"{D}/{p['id']}.glb")]
    T = [(D, G, n + t) for n in L for t in ('.glb', '.ligera.glb')]
    with ProcessPoolExecutor(6) as p: R = list(p.map(uno, T, chunksize=4))
    print(len(R), 'archivos;', sum(isinstance(r[1], int) for r in R), 'limpiados;', sum(r[1] == 'limpia' for r in R), 'ya estaban bien; antes', sum(r[2] for r in R) // 1000, 'KB, ahora', sum(r[3] for r in R) // 1000, 'KB'); print(R[:4])
