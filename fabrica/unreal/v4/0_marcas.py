# RLR · Paso de la V4 en Unreal — Ricardo López Reyero
# python3 deltas.py medidas.npz salida.json fuerza : pasa lo medido en la foto a los 81 puntos de control de Unreal (cm)
import sys, json, numpy as np; sys.path.insert(0,'/home/user/avatar/fabrica/web')
from moldea import campo, cae
L=np.array(json.load(open('v4/marcas81.json')) if len(sys.argv)<5 else json.load(open(sys.argv[4]))); V=np.c_[L[:,0],L[:,2],L[:,1]]/100
D=campo(np.load(sys.argv[1]))(V)*cae(V)*float(sys.argv[3])*100; json.dump(np.c_[D[:,0],D[:,2],D[:,1]].round(4).tolist(),open(sys.argv[2],'w')); print(np.abs(D).max(0).round(2))
