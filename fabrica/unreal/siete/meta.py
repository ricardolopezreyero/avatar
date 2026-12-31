# RLR · V7.1 en Unreal, paso 2: la forma de su cara, en el orden de puntos de Unreal (cm) — Ricardo López Reyero
import numpy as np, sys; sys.path.insert(0,'/dev/shm/v7/mv/av/fabrica/web')
from glb import lee; from scipy.spatial import cKDTree
_RLR="Ricardo López Reyero"
C=[x['POSITION'].astype(float) for x in lee('/opt/avatar/serie/fabrica/unreal/nueva/sal/5.26/cara.glb')[1]]; z=np.load('/dev/shm/v7/mv/ue1/.w/cara.npz'); N=[z[f'c{i}'].astype(float) for i in range(9)]
B=np.fromfile('/tmp/base_v.f32','f4').reshape(-1,3).astype(float); m=B[:,[0,2,1]]/100; T=B.copy(); n=24049
def pon(a,b,i):
    d,k=cKDTree(C[i]).query(m[a:b]); T[a:b]+=((N[i]-C[i])[k]*100)[:,[0,2,1]]; print(i,a,b,'mm',(d*1e3).max().round(3), 'mueve', np.linalg.norm((N[i]-C[i])[k],axis=1).max().round(4))
pon(0,n,0)
# partes: dientes, ojos (cada una se reconoce por cercanía)
q=[cKDTree(c).query(m[n:])[0] for c in C]; q=np.argmin(q,0); s=np.r_[0,np.flatnonzero(np.diff(q))+1,len(q)]; print([(int(a+n),int(b+n),int(q[a])) for a,b in zip(s,s[1:]) if b-a>200])
for i in (3,4,1):
    k=np.flatnonzero(q==i); a,b=k.min()+n,k.max()+1+n; print('parte',i,a,b,len(k)); 
for i in (3,4):
    a=28955+770*(i-3); pon(a,a+770,i)
pon(24049,28295,1); T.astype('f4').tofile('/tmp/meta.f32')
