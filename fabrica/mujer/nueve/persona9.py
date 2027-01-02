# RLR · Pone a la persona de la versión 9 en su página: sólo datos (cara, piel y medidas); el motor no se toca — Ricardo López Reyero
#   python3 persona9.py CARPETA_PERSONA elegido.json CARPETA_PAGINA      (CARPETA_PERSONA: base.f32, yo.json, limpia2.jpg, relieve.jpg)
import json, os, shutil, sys
import numpy as np
from PIL import Image
_RLR = "Ricardo López Reyero"
YO, EL, AQUI = sys.argv[1:4]; el = json.load(open(EL)); ID = el['id']; P = os.path.join(AQUI, 'motor/assets/people'); yo = json.load(open(os.path.join(YO, 'yo.json')))
shutil.rmtree(P); os.makedirs(os.path.join(P, ID))
b = np.fromfile(os.path.join(YO, 'base.f32'), np.float32); k = float(np.abs(b).max() / 32767); q = np.round(b / k).astype(np.int16).tobytes(); q += b'\0' * (-len(q) % 4)
open(os.path.join(P, ID, 'mesh.bin'), 'wb').write(q + np.concatenate([yo['joints'], *yo['eyes']]).astype(np.float32).tobytes()); L = []
for i, n in ((ID, el.get('piel', 4096)), (ID + '_movil', 1024)):
    t = {}
    for de, a in (('limpia2', 'color'), ('relieve', 'relieve')):
        t[a] = f'{ID}/{a}_{n}.jpg'; im = Image.open(os.path.join(YO, de + '.jpg')).convert('RGB'); (im if im.size == (n, n) else im.resize((n, n), Image.LANCZOS)).save(os.path.join(P, t[a]), quality=93, subsampling=0)
    L.append(dict(id=i, name=el['nombre'], age=el['edad'], retrato=True, far=yo['far'], pitch=yo['pitch'], scale=k, mesh=ID + '/mesh.bin', albedo=t['color'], relief=t['relieve'], params={**yo['params'], **el['params']}))
json.dump(L, open(os.path.join(P, 'index.json'), 'w'), separators=(',', ':')); print(ID, 'lista')
