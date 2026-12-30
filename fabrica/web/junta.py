# RLR · Junta las piezas de la persona en un solo archivo ligero para el navegador — Ricardo López Reyero
"""python3 junta.py CARPETA_PIEZAS SALIDA.glb · Quita la piel que queda bajo la ropa (no se publica) y baja los brazos a una postura relajada."""
import sys, os, json, struct, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import lee
from comun import *
_RLR = "Ricardo López Reyero"
D, SAL = sys.argv[1], sys.argv[2]
POSE = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {}


jc, C, ac = lee(D + '/cara.glb'); jb, B, ab = lee(D + '/cuerpo.glb'); jr, R, ar = lee(D + '/ropa.glb')
if os.path.exists(D + '/guia.glb'): amarra(R, jr, D + '/guia.glb')
RT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'retoques.json'))); PELO = {n: lee(f'{D}/{n}.glb')[1][0] for n in ('pelo0', 'pelo1', 'cejas')}
if os.path.exists(D + '/mueve.npz'):  # cara moldeada a una referencia digital (ajusta_cara.py)
    from moldea import aplica; [aplica(C, [PELO['cejas']], np.load(D + '/' + m)) for m in ('mueve.npz', 'mueve2.npz', 'mueve3.npz') if os.path.exists(D + '/' + m)]
else: retoca(C + [PELO['cejas']], RT['cara'])
retoca([R[0]], RT['camisa']); retoca(B, RT['cuerpo'])
PV = np.vstack([B[0]['POSITION'], C[0]['POSITION']]); PN = np.vstack([B[0]['NORMAL'][:, :3], C[0]['NORMAL'][:, :3]])
[sin_forro(q, PV, PN) for q in R]; separa(R[1], PV, PN, .006); separa(R[0], PV, PN, .006); SN = R[1]['NORMAL'][:, :3]; hacia = ((R[1]['POSITION'] - np.array([0, 0, .02])) * [1, 0, 1] * SN).sum(1) > 0; separa(R[0], R[1]['POSITION'][hacia], SN[hacia], .004, 2)
todas = np.vstack([q['POSITION'] for q in R]); F = np.vstack([q['I'].reshape(-1, 3) + o for q, o in zip(R, np.cumsum([0] + [len(q['POSITION']) for q in R[:-1]]))])
antes = len(B[0]['I']) // 3; OC, OK = recorta(B[0], todas, F), recorta(C[0], todas, F); print('piel del cuerpo', antes, '->', len(B[0]['I']) // 3)
for x in ((jc, ac, C + [OK]), (jb, ab, B + [OC]), (jr, ar, R)): posa(*x, POSE)
nombres = ['piel_cara', 'dientes', 'saliva', 'ojo_i', 'ojo_d', 'sombra_ojo', 'pestanas', 'lagrimal', 'cartilago']
piezas = [(n, p) for n, p in zip(nombres, C) if n not in ('saliva',)] + [('piel_cuerpo', B[0]), ('gym_cuerpo', OC), ('gym_cuello', OK), ('camisa', R[0]), ('short', R[1])]
for n in ('pelo0', 'pelo1', 'cejas'): piezas.append((n, PELO[n]))

escribe(piezas, SAL)
