# RLR · Forma del cuerpo de H1: receta, cuello sin arruga y medidas en su punto — Ricardo López Reyero
_RLR = "Ricardo López Reyero"
from ajusta import *; import medidas
F=np.r_[FH,FB]
def soldada(V):
    u=np.unique(F); _,inv=np.unique(G0[u].round(6),axis=0,return_inverse=True); return u,inv.ravel()
u,inv=soldada(G0); N=inv.max()+1; ide=np.full(len(G0),-1); ide[u]=inv; Fs=ide[F]; E_,_,_=malla.lados(np.c_[Fs,Fs[:,2]]); E_=E_[E_[:,0]!=E_[:,1]]; Ad=sp.csr_matrix((np.ones(2*len(E_)),(E_.ravel(),E_[:,::-1].ravel())),(N,N)); Ad.data[:]=1; Me=sp.diags(1/np.maximum(np.asarray(Ad.sum(1)).ravel(),1))@Ad; La=(sp.identity(N)-Me).tocsr()
def junta(V): P=np.zeros((N,3)); P[inv]=V[u]; return P
def separa(P,V): V=V.copy(); V[u]=P[inv]; return V
def rellena(D,libre):
    """Suaviza un campo en la zona libre (curvatura mínima), con la orilla clavada."""
    B=(La.T@La).tocsr(); i=np.flatnonzero(libre); k=np.flatnonzero(~libre); D=D.copy(); D[i]=splu(B[i][:,i].tocsc()).solve(-(B[i][:,k]@D[k])); return D
def cuello(R):
    G=junta(G0); P=junta(R); D=P-G; z=(G[:,1]>1.415)&(G[:,1]<1.535)&(abs(G[:,0])<.150+.25*(1.47-G[:,1]).clip(-.1,.0)); return separa(G+rellena(D,z),R)
def anchos(R,o,k):
    """Ensancha por tramos sin tocar el largo: k = {tramo: factor}."""
    P=junta(R); G=junta(G0); X=P.copy(); br=abs(P[:,0])>.17+.0*P[:,1]
    W=a('skinWgt')/255.; I=a('skinIdx'); jn=mj['joints']; b=np.where(np.isin(I,[i for i,n in enumerate(jn) if n.endswith(('_arm','_elbow','_hand'))]),W,0).sum(1); bb=np.zeros(N); bb[inv]=b[u]; q=bb.copy()
    for _ in range(12): q=.5*q+.5*(Me@q)
    y=P[:,1]; d=np.zeros_like(P); tron=1-suave(.15,.75,q); g=lambda c,r:np.exp(-((y-c)/r)**2)
    for nombre,c,r in (('pecho',1.29,.085),('cintura',1.09,.07),('cadera',.90,.075)):
        f=k.get(nombre,1)-1; cz=np.interp(y,[.8,1.0,1.1,1.3],[0.,.005,.01,.01]); w=f*g(c,r)*tron; d[:,0]+=w*P[:,0]; d[:,2]+=w*(P[:,2]-cz)
    for s,sg in (('left',1),('right',-1)):
        H,K,T,S_,C,M=[o[s+'_'+z] for z in ('cadera','rodilla','tobillo','hombro','codo','muneca')]; lado=P[:,0]*sg>0
        for nombre,A,B,c,r in (('muslo',H,K,.38,.27),('pantorrilla',K,T,.30,.24),('tobillo',K,T,.92,.10),('brazo',S_,C,.55,.24),('antebrazo',C,M,.22,.22),('muneca',C,M,.96,.17)):
            f=k.get(nombre,1)-1; f=f+k.get(nombre+'_'+s,0); ax=B-A; t=(P-A)@ax/(ax@ax); rad=P-A-t[:,None]*ax; z=np.exp(-((t-c)/r)**2)*lado; z*=(suave(.5,.95,q) if nombre in('brazo','antebrazo','muneca') else (1-suave(.05,.4,q))*(1-suave(.80,.90,y))); d+=(f*z)[:,None]*rad
    X=P+d; return separa(X,R)
def muneca(R,o):
    P=junta(R); z=np.zeros(N,bool); X=P.copy()
    for s,sg in (('left',1),('right',-1)):
        C,M=o[s+'_codo'],o[s+'_muneca']; ax=M-C; t=(P-C)@ax/(ax@ax); r=np.linalg.norm(P-C-t[:,None]*ax,axis=1); z|=(t>.72)&(t<.92)&(r<.07)&(P[:,0]*sg>.18)
    return separa(rellena(P,z),R)
META=dict(pecho=104,cintura=80,cadera=97.5,brazo=38,antebrazo=29.5,muneca=17.2,muslo=57,pantorrilla=39,tobillo=22.6)
def talla(R,o,ver=1):
    k={n:1. for n in META}; k.update(brazo_right=.012,muslo_right=.006,pantorrilla_left=.008)   # diestro: ligera asimetría
    for _ in range(6):
        X=anchos(R,o,k); m=medidas.mide(X,F,o); 
        for n,q in META.items(): v=m.get(n) or (m[n+'_izq']+m[n+'_der'])/2; k[n]+=(q/v-1)*.95
    if ver: print({n:float(v) for n,v in m.items()}); print({n:round(v,3) for n,v in k.items()})
    return X
RECETA=mezcla(1,.42,1,[('pelvis/bulge-decr',.4),('stomach/stomach-tone-incr',1),('torso/torso-muscle-pectoral-incr',.35),('torso/torso-muscle-dorsi-incr',.3),*[(f'legs/{s}-lowerleg-muscle-incr',.4) for s in 'lr'],*[(f'legs/{s}-upperleg-muscle-incr',.5) for s in 'lr'],*[(f'arms/{s}-upperarm-muscle-incr',.3) for s in 'lr'],*[(f'arms/{s}-upperarm-shoulder-muscle-incr',.3) for s in 'lr'],*[(f'arms/{s}-lowerarm-muscle-incr',.5) for s in 'lr']])
if __name__=='__main__':
    X,F2,Q2,o,f,M=atleta(RECETA); T,o=al_espacio(X,F2,o,f); np.savez('T.npz',T=T,F=F2,**o); R=ajusta(T,F2,o,0); R=cuello(R); R=talla(R,o,0); R=muneca(R,o); R=talla(R,o); R=muneca(R,o); np.save('forma.npy',R)
    bx=lambda V:(V[:,1]>.68)&(V[:,1]<.97)&(abs(V[:,0])<.215); guarda('forma',R,F,bx(R))
