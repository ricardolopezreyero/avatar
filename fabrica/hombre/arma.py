"""RLR · Arma la página de cerca de una persona (web/hombre, web/mujer) con las piezas de photohuman que de verdad usa — Ricardo López Reyero
Copia del motor (github.com/super3/photohuman, MIT) sólo lo que se importa al abrir, su ropa y la luz de estudio, y pone a nuestra persona.
    python3 fabrica/hombre/arma.py CARPETA_PHOTOHUMAN CARPETA_PERSONA elegido.json [CARPETA_CUERPO]
elegido.json dice quién es (id, nombre, edad, web, ropa); sin eso es H1. CARPETA_CUERPO sólo si trae cuerpo propio (H1); sin ella usa el del motor.
CARPETA_PERSONA trae lo que saca persona.cjs: base.f32, yo.json, limpia2.jpg (color sin lunares grandes ni manchas de luz) y relieve.jpg; elegido.json trae sus ajustes."""
import json, os, re, shutil, sys
import numpy as np
from PIL import Image
_RLR = "Ricardo López Reyero"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from parches import parches
PH, YO, EL = sys.argv[1:4]; CU = sys.argv[4] if len(sys.argv) > 4 else None; el = json.load(open(EL)); ID, NOMBRE = el.get('id', 'h1'), el.get('nombre', 'H1')
AQUI = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'web', el.get('web', 'hombre')); M = os.path.join(AQUI, 'motor')
ROPA = el.get('ropa', ['tee', 'shirt', 'hoodie', 'singlet', 'jeans', 'chinos', 'shorts', 'sneakers']); LUZ = ['softbox']
if os.path.isdir(M): shutil.rmtree(M)
def copia(f, a=None):
    d = os.path.join(M, a or f); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copyfile(os.path.join(PH, f), d)
vistos = set()
def sigue(f):
    f = os.path.normpath(f)
    if f in vistos: return
    vistos.add(f); copia(f); s = open(os.path.join(PH, f), encoding='utf8').read()
    for m in re.finditer(r"""(?:^|[;\s}])(?:from|import)\s*['"](\.{1,2}/[^'"]+\.js)['"]|(?:import|new URL)\(\s*['"](\./(?:groom|groom\.worker|nedo)\.js)['"]""", s): sigue(os.path.join(os.path.dirname(f), m[1] or m[2]))
for f in ['src/assemble.js', 'src/ui/quality.js', 'src/people.js', 'src/materials/skin.js', 'src/materials/eyes.js', 'src/hair/hair.js', 'src/clothes.js', 'src/acting/acting.js']: sigue(f)
# único cambio al motor: la gente que hicimos desde un retrato y viene en el sitio usa el mismo relieve fino que la hecha en el aparato
f = os.path.join(M, 'src/people.js'); s = open(f, encoding='utf8').read(); viejo = '...e, base: b, joints: f.slice(0, 48)'; assert viejo in s
open(f, 'w', encoding='utf8').write(s.replace(viejo, '...e, local: !!e.retrato, base: b, joints: f.slice(0, 48)'))
if el.get('vestidos'):   # es inventada, no de una foto de alguien: el motor le presta también los vestidos
    s = open(f, encoding='utf8').read(); v = 'const clothed = () => !!self.current?.local'; assert v in s; open(f, 'w', encoding='utf8').write(s.replace(v, 'const clothed = () => false'))
    g = os.path.join(M, 'src/clothes.js'); s = open(g, encoding='utf8').read(); v = '!!GARMENTS[id]?.cast && dressed()'; assert v in s; open(g, 'w', encoding='utf8').write(s.replace(v, 'false'))
copia('LICENSE'); copia('docs/CREDITS.md', 'CREDITS.md'); copia('docs/licenses/GNM.txt', 'licencias/GNM.txt')
for f in ['human.bin', 'human.json', 'fingers.bin']: copia('assets/' + f)
for d in ['tex', 'cloth']:
    for f in os.listdir(os.path.join(PH, 'assets', d)): copia(f'assets/{d}/{f}')
g = json.load(open(os.path.join(PH, 'assets/garments/index.json')))
for k in ROPA:
    for f in os.listdir(os.path.join(PH, 'assets/garments')):
        if re.fullmatch(k + r'(_sim)?\.(bin|jpg)', f): copia('assets/garments/' + f)
json.dump({k: v for k, v in g.items() if k in ROPA}, open(os.path.join(M, 'assets/garments/index.json'), 'w'), separators=(',', ':'))
e = json.load(open(os.path.join(PH, 'assets/env/index.json'))); e['envs'] = [x for x in e['envs'] if x['id'] in LUZ]
for f in os.listdir(os.path.join(PH, 'assets/env')):
    if re.match('|'.join(LUZ), f): copia('assets/env/' + f)
json.dump(e, open(os.path.join(M, 'assets/env/index.json'), 'w'), separators=(',', ':'))
# --- la persona
G = os.path.join(M, 'assets/people', ID); os.makedirs(G); yo = json.load(open(os.path.join(YO, 'yo.json')))
b = np.fromfile(os.path.join(YO, 'base.f32'), np.float32); k = float(np.abs(b).max() / 32767); q = np.round(b / k).astype(np.int16).tobytes(); q += b'\0' * (-len(q) % 4)
open(G + '/mesh.bin', 'wb').write(q + np.concatenate([yo['joints'], *yo['eyes']]).astype(np.float32).tobytes())
L = []
for i, n in ((ID, el.get('piel', 2048)), (ID + '_movil', 1024)):   # la V7 trae la piel a 4096
    t = {}
    for de, a in (('limpia2', 'color'), ('relieve', 'relieve')):
        t[a] = f'{ID}/{a}_{n}.jpg'; im = Image.open(os.path.join(YO, de + '.jpg')).convert('RGB'); im.resize((n, n), Image.LANCZOS).save(os.path.join(M, 'assets/people', t[a]), quality=93, subsampling=0)
    L.append(dict(id=i, name=NOMBRE, age=el.get('edad', 35), retrato=True, far=yo['far'], pitch=yo['pitch'], scale=k, mesh=ID + '/mesh.bin', albedo=t['color'], relief=t['relieve'], params={**yo['params'], **el['params']}))
json.dump(L, open(os.path.join(M, 'assets/people/index.json'), 'w'), separators=(',', ':'))
if CU: parches(M, CU)   # el cuerpo propio de H1
if el.get('version') == 7:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mujer', 'siete')); from parches7 import parches7; parches7(M)
print(len(vistos), 'archivos de código', '·', round(sum(os.path.getsize(os.path.join(d, f)) for d, _, F in os.walk(M) for f in F) / 1e6, 1), 'MB')
