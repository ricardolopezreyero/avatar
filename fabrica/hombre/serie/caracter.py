# RLR · Le da más carácter a cada cara de la serie: aleja su forma del promedio de todos, para que no parezcan hermanos — Ricardo López Reyero
"""python3 caracter.py CARPETA [1.3]     lee CARPETA/p/*/base.f32 y escribe CARPETA/p/*/forma.f32 (los mismos puntos)"""
import glob, sys, numpy as np
_RLR = "Ricardo López Reyero"
D = sys.argv[1]; K = float((sys.argv[2:] or [1.3])[0]); L = sorted(glob.glob(D + '/p/*/base.f32')); A = np.stack([np.fromfile(f, 'f4').reshape(-1, 3)[:37105] for f in L]); m = A.mean(0); d = A - m; r = np.linalg.norm(d, axis=2).max(1) * 1e3
for f, x in zip(L, m + d * K): x.astype('f4').tofile(f.replace('base.f32', 'forma.f32'))
print(len(L), 'caras; se alejan del promedio hasta (mm)', np.percentile(r, [10, 50, 90]).round(1))
