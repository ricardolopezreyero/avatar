# RLR · Mueve la nariz, la boca, los ojos y la mandíbula de un hombre según su ficha, para que ninguno se parezca a otro — Ricardo López Reyero
"""python3 rasgos.py FICHA.json forma.f32 SALIDA.f32      sin «rasgos» en la ficha, sale igual"""
import json, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../cuerpo'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../web'); from gnm import a, mj
_RLR = "Ricardo López Reyero"
f = json.load(open(sys.argv[1])).get('rasgos', {}); G = np.fromfile(sys.argv[2], 'f4').reshape(-1, 3).astype(float); D = a('faceDelta').astype(float); n = D.shape[1]
for k, nom in enumerate(mj['faceSliders']): G[:n] += f.get(nom, 0) * D[k]
G.astype('f4').tofile(sys.argv[3])
