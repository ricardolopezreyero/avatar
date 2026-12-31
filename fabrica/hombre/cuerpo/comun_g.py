# RLR · Pieza del cuerpo de H1 (ver LEEME.md) — Ricardo López Reyero
_RLR = "Ricardo López Reyero"
import numpy as np,json,sys; sys.path.insert(0,'.'); import mh
def guarda(n,V,F,boxer=None):
    V=np.asarray(V,'f4'); u,F2=np.unique(F,return_inverse=True); V=V[u]; F2=F2.reshape(-1,3).astype('u4'); C=np.full((len(V),3),.62,'f4')
    if boxer is not None: C[boxer[u]]=(.06,.065,.08)
    V.tofile(f'm/{n}.p'); F2.tofile(f'm/{n}.i'); C.tofile(f'm/{n}.c'); print(n,len(V),V.min(0).round(3),V.max(0).round(3))
def box(V,h=None):
    h=np.ptp(V[:,1]); y=(V[:,1]-V[:,1].min())/h; x=abs(V[:,0])/h; return (y>.40)&(y<.565)&(x<.125)
