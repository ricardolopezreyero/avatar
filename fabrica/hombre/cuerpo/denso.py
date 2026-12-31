# RLR · Cuerpo denso de H1 (sin cabeza) y sus 16 vistas guía — Ricardo López Reyero
_RLR = "Ricardo López Reyero"
from forma import *; from loop import loop; import subprocess
def denso(R,veces=2):
    P=junta(R); Fb=ide[FB]; Fb=Fb[(Fb[:,0]!=Fb[:,1])&(Fb[:,1]!=Fb[:,2])&(Fb[:,2]!=Fb[:,0])]; M=sp.identity(N,format='csr'); f=Fb
    for _ in range(veces): f,m=loop(f,M.shape[0]); M=m@M
    return M,f,M@P
W=a('skinWgt')/255.; I=a('skinIdx'); jn=mj['joints']; _b=np.where(np.isin(I,[i for i,n in enumerate(jn) if n.endswith(('_arm','_elbow','_hand'))]),W,0).sum(1); brazo=np.zeros(N); brazo[inv]=_b[u]
_m=np.where(np.isin(I,[i for i,n in enumerate(jn) if n.endswith('_hand')]),W,0).sum(1); manos=np.zeros(N); manos[inv]=_m[u]
VIS={f'{p}{z}':[z,0,y,0.,h] for p,y,h in (('t',1.17,.80),('p',.36,.92)) for z in (0,40,90,140,180,220,270,320)}
if __name__=='__main__':
    R=np.load('forma.npy'); M,f,V=denso(R); sp.save_npz('M.npz',M); np.save('fd.npy',f); b=M@brazo; print(V.shape,f.shape)
    c=(b<.35)&(V[:,1]>.655)&(V[:,1]<.955); f2=f; P=junta(R); q=FH; 
    Va=np.r_[V,P]; Fa=np.r_[f,ide[FH]+len(V)]; guarda('denso',Va,Fa,np.r_[c,np.zeros(N,bool)]); json.dump(VIS,open('vis.json','w')); L=list(VIS.items())
