# RLR · Reposo de los 83 huesos de un cuerpo nuevo, en ejes de Unreal: python3 referencia.py cuerpo.glb huesos83.json ref.json — Ricardo López Reyero
import sys, os, json, numpy as np
sys.path.insert(0, os.environ.get('WEB', os.path.dirname(os.path.abspath(__file__)) + '/../../web'))
from comun import lee, huesos
from scipy.spatial.transform import Rotation as Ro
j, B, a = lee(sys.argv[1]); nm, _, _, rep = huesos(j, a); N = json.load(open(sys.argv[2])); o = {}
for n, m in zip(nm, rep):
    if n in N or n == 'root': m = m.astype(float); q = Ro.from_matrix(m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0)).as_quat(); t = m[:3, 3] * 100; o[n] = [float(x) for x in (t[0], t[2], t[1], q[0], q[2], q[1], -q[3])]
json.dump(o, open(sys.argv[3], 'w')); print('huesos', len(o), 'puntos', len(B[0]['POSITION']), 'alto', round(float(rep[nm.index('head')][1, 3]), 3))
