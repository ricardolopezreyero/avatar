# RLR · Datos de la malla de la cabeza aprobada (GNM) — Ricardo López Reyero
_RLR = "Ricardo López Reyero"
import os, numpy as np,json
P=os.environ.get('PHOTOHUMAN','/home/user/super3/photohuman')+'/assets/'; mj=json.load(open(P+'human.json')); B=open(P+'human.bin','rb').read(); TT=dict(float32='f4',uint32='u4',uint16='u2',int16='i2',uint8='u1',int8='i1')
def a(k):
    m=mj['arrays'][k]; r=np.frombuffer(B,TT[m['dtype']],int(np.prod(m['shape'])),m['off']).reshape(m['shape']); return r*m['scale'] if m.get('scale') else r
