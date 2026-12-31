# RLR · Pies con cinco dedos cosidos al tobillo de H1 — Ricardo López Reyero
_RLR = "Ricardo López Reyero"
from forma import *
CORTE=.062      # altura del corte (m, sobre el piso en 0 de H1; piso real en PISO)
def orilla(f):
    e=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]; s={tuple(x) for x in e.tolist()}; sig={a_:b_ for a_,b_ in s if (b_,a_) not in s}; L=[]
    while sig:
        k=next(iter(sig)); c=[k]; n=sig.pop(k)
        while n!=k and n in sig: c.append(n); n=sig.pop(n)
        L.append(c)
    return L
def uvmh():
    vt=[];Q=[];g=None
    for l in open(mh.T+'3dobjs/base.obj'):
        q=l.split()
        if not q: continue
        if q[0]=='vt': vt.append([float(q[1]),float(q[2])])
        elif q[0]=='g': g=q[1]
        elif q[0]=='f' and g=='body': c=[int(x.split('/')[1])-1 for x in q[1:]]; Q.append(c if len(c)==4 else c+[c[2]])
    return np.array(vt),np.array(Q)
def pies(R,T,Q2,o):
    """Devuelve (Vn, Fn, UVcorner, tri de H1 que se quedan, costuras) con los pies nuevos en el espacio de H1."""
    P=junta(R); vt,Qu=uvmh(); Mu,Qu2=malla.catmull(Qu,len(vt)); uv2=Mu@vt; F3=malla.tri(Q2); U3=malla.tri(Qu2)
    # ---- H1: se quitan los triángulos por debajo del corte
    fb=ide[FB]; mw=np.zeros(N,int); mw[ide[u]]=ide[a('mirror').astype(int)[u]]; y=(P[:,1]+P[mw][:,1])/2; queda=(y[fb].max(1)>CORTE)|(abs(P[fb][:,:,0]).min(1)>.28); quita=~queda
    Tn=T.copy(); pie=(T[:,1]<.25)&(abs(T[:,0])<.24)
    F2=F3[(T[F3][:,:,1].max(1)<CORTE-.006)]; 
    F2=F2[(T[F2][:,:,0]>0).all(1)]; sg=1; m=pie&(T[:,0]>0)
    def caja(A,q): k=A[(abs(A[:,1]-q)<.006)&(A[:,0]>0)&(abs(A[:,0])<.24)][:,[0,2]]; return k.min(0),k.max(0)
    t=[caja(T,q) for q in (.062,.075)]; g=[caja(P,q) for q in (.062,.075)]; ct=np.mean([(a_+b_)/2 for a_,b_ in t],0); cg=np.mean([(a_+b_)/2 for a_,b_ in g],0); e=np.mean([(b_-a_) for a_,b_ in g],0)/np.mean([(b_-a_) for a_,b_ in t],0); k=suave(-.035,.055,T[m][:,1])[:,None]; q=T[m][:,[0,2]]; Tn[np.ix_(np.flatnonzero(m),[0,2])]=q+k*((q-ct)*(e-1)+cg-ct)
    u2,fi=np.unique(F2,return_inverse=True); Vi=Tn[u2]; Fi=fi.reshape(-1,3); fk=fb[queda]; ni=len(Vi); mw=np.zeros(N,int); mw[ide[u]]=ide[a('mirror').astype(int)[u]]
    ca=[c for c in orilla(fk) if np.mean(P[c][:,1])<.2 and P[c][:,0].mean()>0][0]; cb=[c for c in orilla(Fi) if len(c)>20][0]; cen=P[ca].mean(0); an=lambda X:np.unwrap(np.arctan2(X[:,2]-cen[2],X[:,0]-cen[0])); cos=[]
    cb=cb[::-1]; pa,pb=P[ca],Vi[cb]; i0=np.linalg.norm(pb-pa[0],axis=1).argmin(); cb=cb[i0:]+cb[:i0]; pb=Vi[cb]; ta,tb=an(pa),an(pb); s=np.sign(ta[-1]-ta[0]); ta=(ta-ta[0])*s; tb=tb-tb[0]; tb=tb*np.sign(tb[-1]); na,nb=len(ca),len(cb); ta=np.r_[ta,2*np.pi]; tb=np.r_[tb,2*np.pi]; i=j=0
    while i<na or j<nb:
        if j>=nb or (i<na and ta[i+1]<=tb[j+1]): cos.append((ca[(i+1)%na],ca[i%na],N+cb[j%nb])); i+=1
        else: cos.append((ca[i%na],N+cb[j%nb],N+cb[(j+1)%nb])); j+=1
    cos=np.array(cos); Fl=np.r_[Fi+N,cos]; esp=np.r_[mw,np.arange(ni)+N+ni]; Fr=esp[Fl][:,[0,2,1]]; Vd=Vi*[-1,1,1]; Vd=Vd+[0,0,.0035]; Vd[:,0]*=1.004   # un pie apenas adelante del otro
    return np.r_[Vi,Vd],fk,Fl,Fr
def arma_cuerpo():
    from suma import final
    X,F2,Q2,o,f,_=atleta(RECETA); T,o=al_espacio(X,F2,o,f); R=np.load('forma.npy'); M,fd,h,_,NV,_=final(R); P=junta(R); cu=np.unique(ide[FB]); P[cu]+=(h[:,None]*NV)[cu]; q=ide[u][G0[u][:,1]>1.53]; P[np.unique(q)]=junta(R)[np.unique(q)]; R=separa(P,R)
    Vn,fk,Fl,Fr=pies(R,T,Q2,o); V=np.r_[P,Vn]; Fa=np.r_[fk,Fl,Fr]
    E,_,_=malla.lados(np.c_[Fa,Fa[:,2]]); E=E[E[:,0]!=E[:,1]]; m=len(V); A=sp.csr_matrix((np.ones(2*len(E)),(E.ravel(),E[:,::-1].ravel())),(m,m)); A.data[:]=1; A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A; w=np.exp(-((V[:,1]-CORTE+.003)/.012)**2)*(abs(V[:,0])<.25); w[ide[Hv]]=0
    for _ in range(14): V+=.5*w[:,None]*(A@V-V)
    ni=len(Vn)//2; V[N+ni:]=V[N:N+ni]*[-1.004,1,1]+[0,0,.0035]
    np.savez('cuerpo.npz',V=V,F=Fa,nfk=len(fk),npie=len(Fl),R=separa(V[:N],R),**{'o_'+k:v for k,v in o.items()}); return V,Fa
def partes(V,Fa,brz):
    """Malla densa de la mano y el pie izquierdos (los derechos son su espejo)."""
    m=(brz>.5)&(V[:,0]>0)&(V[:,1]<o_mano+.05); p=(V[:,1]<.20)&(V[:,0]>0)&(brz<.3); return m,p
if __name__=='__main__':
    V,Fa=arma_cuerpo(); z=np.load('cuerpo.npz'); br=np.r_[brazo_:=__import__('denso').brazo,np.zeros(len(V)-N)]; b=(br<.35)&(V[:,1]>.655)&(V[:,1]<.955); guarda('cuerpo',np.r_[V,junta(z['R'])],np.r_[Fa,ide[FH]+len(V)],np.r_[b,np.zeros(N,bool)])
    ym=z['o_left_muneca'][1]; print('muñeca y',ym,z['o_left_muneca']); from loop import loop
    for nom,m in (('mano',(br>.5)&(V[:,0]>0)&(V[:,1]<ym+.05)),('pie',(V[:,1]<.20)&(V[:,0]>0)&(br<.3))):
        f=Fa[m[Fa].all(1)]; u_,f=np.unique(f,return_inverse=True); f=f.reshape(-1,3); M=sp.identity(len(u_),format='csr')
        for _ in range(2): f,k=loop(f,M.shape[0]); M=k@M
        X=M@V[u_]; sp.save_npz(f'M_{nom}.npz',M); np.savez(f'd_{nom}.npz',f=f,u=u_,V=X); guarda('d_'+nom,X,f); print(nom,len(X),X.min(0),X.max(0))
