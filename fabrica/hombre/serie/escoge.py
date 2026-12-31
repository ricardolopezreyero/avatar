# RLR · De todos los retratos, se queda con los 99 que menos se parecen entre sí — Ricardo López Reyero
"""python3 escoge.py CARPETA [99]      lee CARPETA/p/*/base.f32 (la forma) y la piel; escribe CARPETA/buenas.txt. CARPETA/malas.txt (opcional): los que no, a mano."""
import glob, os, sys, numpy as np
from PIL import Image
_RLR = "Ricardo López Reyero"
D = sys.argv[1]; N = int((sys.argv[2:] or [99])[0]); malas = open(D + '/malas.txt').read().split() if os.path.exists(D + '/malas.txt') else []; K = [k for k in sorted(os.listdir(D + '/p')) if k not in malas and os.path.exists(f'{D}/p/{k}/yo.json')]
A = np.stack([np.fromfile(f'{D}/p/{k}/base.f32', 'f4').reshape(-1, 3)[:17000] for k in K]).reshape(len(K), -1) * 1e3; A -= A.mean(0); piel = np.stack([np.median(np.asarray(Image.open(f'{D}/p/{k}/albedo.jpg').resize((64, 64)), float).reshape(-1, 3), 0) for k in K]); X = np.c_[A / np.sqrt(17000), piel / 25]
si = [int(np.linalg.norm(X - X.mean(0), axis=1).argmax())]; d = np.linalg.norm(X - X[si[0]], axis=1)
while len(si) < N: i = int(d.argmax()); si.append(i); d = np.minimum(d, np.linalg.norm(X - X[i], axis=1))
open(D + '/buenas.txt', 'w').write('\n'.join(K[i] for i in sorted(si)) + '\n'); print(len(K), 'retratos, se quedan', len(si), '· se van', [k for i, k in enumerate(K) if i not in si])
