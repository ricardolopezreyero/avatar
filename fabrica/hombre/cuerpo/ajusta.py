# RLR · Ajuste no rígido: malla de H1 → atleta, con la cabeza clavada — Ricardo López Reyero
_RLR = "Ricardo López Reyero"
from registro import *
def rampa(x,X,Y): return np.interp(x,X,Y)
def ajusta(T,FT,o,ver=1):
    """T: el atleta en el espacio de H1. Devuelve la malla de H1 con esa forma (cabeza idéntica)."""
    NT=malla.normales(T,FT); V=G0.copy(); F=np.r_[FH,FB]; u=np.unique(F); 
    # ---- soldar los vértices repetidos en la orilla
    n=len(V); _,inv=np.unique(V[u].round(6),axis=0,return_inverse=True); inv=inv.ravel(); id_=np.full(n,-1); id_[u]=inv; nn=inv.max()+1; P=np.zeros((nn,3)); P[inv]=V[u]; Fs=id_[F]; fija=np.zeros(nn,bool); 
    cab=np.zeros(nn,bool); cab[id_[Hv]]=1; W=a('skinWgt')/255.; I=a('skinIdx'); jn=mj['joints']; pes=lambda *k:sum(np.where(np.isin(I,[jn.index(q) for q in k]),W,0).sum(1) for _ in (0,)); 
    br={s:pes(s+'_arm',s+'_elbow',s+'_hand') for s in ('left','right')}; ma={s:pes(s+'_hand') for s in br}; w_=lambda x:(lambda r:(np.add.at(r,inv,x[u]),r/np.bincount(inv,minlength=nn))[1])(np.zeros(nn)); br={k:w_(v) for k,v in br.items()}; ma={k:w_(v) for k,v in ma.items()}
    # ---- primer acomodo: coyunturas
    P0=P.copy(); ini=P.copy(); mano=np.zeros(nn); 
    for s,sg in (('left',1),('right',-1)):
        gs,ge,gh=JN[s+'_arm'],JN[s+'_elbow'],JN[s+'_hand']; ts,te,th=o[s+'_hombro'],o[s+'_codo'],o[s+'_muneca']; t=np.where(P[:,1]>ge[1],(gs[1]-P[:,1])/(gs[1]-ge[1]),1+(ge[1]-P[:,1])/(ge[1]-gh[1])); 
        eje=lambda A,B,C,t:np.where(t[:,None]<1,A+(B-A)*np.clip(t,-.3,1)[:,None],B+(C-B)*np.clip(t-1,0,1)[:,None]); d=eje(ts,te,th,t)-eje(gs,ge,gh,t); k=suave(.1,.7,br[s])[:,None]; hh=ma[s]; E=1.09
        dm=th+(P-gh)*E-P; m=suave(.35,.95,hh)[:,None]; mano=np.maximum(mano,np.maximum(suave(.80,.985,hh),suave(1.76,1.90,t)*suave(.5,.9,br[s]))*(abs(P[:,0])>.18)); ini=ini+k*((1-m)*d+m*dm)
    Tu=T[np.unique(FT)]; Tc=Tu[(abs(Tu[:,0])<.004)&(Tu[:,1]<.95)][:,1].min(); b=br['left']+br['right']; pie=(b<.05)&(P[:,1]<.80); y=P[:,1]; yn=rampa(y,[0,.075,.48,.80,.95,1.459,2],[PISO,o['left_tobillo'][1]-.0,o['left_rodilla'][1],Tc,.96,1.459,2]); ini[:,1]+=(1-suave(.1,.7,b))*(yn-y)
    # centro de cada pierna, por alturas
    for sg in (1,-1):
        L=np.arange(PISO+.10,.78,.03); cg=[];ct=[]
        for q in L:
            m=(abs(ini[:,1]-q)<.035)&(ini[:,0]*sg>0)&(b<.05)&(abs(ini[:,0])<.24); mt=(abs(Tu[:,1]-q)<.035)&(Tu[:,0]*sg>0)&(abs(Tu[:,0])<.235-.0*q); ce=lambda A:(A.min(0)+A.max(0))/2; cg.append(ce(ini[m])); ct.append(ce(Tu[mt]))
        dd=np.array(ct)-np.array(cg); m=(P[:,0]*sg>0)&(b<.05)&(P[:,1]<.9); k=1-suave(.70,.86,ini[m][:,1]); 
        for c in (0,2): ini[m,c]+=k*np.interp(ini[m][:,1],L,dd[:,c])
    fija=suave(1.492,1.528,P[:,1])**2*(b<.3); N=nn; E,_,_=malla.lados(np.c_[Fs,Fs[:,2]]); E=E[E[:,0]!=E[:,1]]; A=sp.csr_matrix((np.ones(2*len(E)),(E.ravel(),E[:,::-1].ravel())),(N,N)); A.data[:]=1; D=np.asarray(A.sum(1)).ravel(); L=sp.identity(N)-sp.diags(1/np.maximum(D,1))@A; LL=(L.T@L).tocsc()
    kd=cKDTree(Tu); nu=NT[np.unique(FT)]; X=ini.copy(); base=ini.copy(); planta=1-suave(PISO+.06,PISO+.10,ini[:,1]); planta*=(b<.05)
    for vuelta,(lam,r) in enumerate([(400,.09),(150,.07),(60,.05),(25,.04),(10,.03),(4,.025),(2,.02),(1,.015),(.6,.012),(.6,.012)]):
        NX=malla.normales(X,Fs); d,i=kd.query(X,k=24); cs=np.einsum('ijk,ik->ij',nu[i],NX); c=d+np.where(cs<.5,9,(1-cs)*.03); q=c.argmin(1); k=np.arange(N); ok=c[k,q]<r; C=Tu[i[k,q]]; nn_=nu[i[k,q]]; C=X+nn_*np.einsum('ij,ij->i',C-X,nn_)[:,None]*.9+(C-X)*.1
        w=ok*(1-.97*suave(1.415,1.490,P0[:,1])*suave(.125,.085,abs(P0[:,0])))*(1-fija)*(1-mano)*(1-planta*.8); wf=fija*1e4+mano*300+planta*3; tgt=np.where((fija>0)[:,None],P0,base); S_=splu((sp.diags(w+wf)+lam*LL).tocsc()); R=w[:,None]*(C-base)+wf[:,None]*(tgt-base); X=base+S_.solve(R)
        if ver: print(vuelta,lam,'mm medio',round(1e3*d[(w>.5)].mean(),2),'p95',round(1e3*np.percentile(np.abs(np.einsum('ij,ij->i',Tu[i[k,q]]-X,nn_))[w>.5],95),2),int(ok.sum()))
        if vuelta<4: base=X.copy()
    sale=G0.copy(); sale[u]=X[inv]; quieta=np.isin(np.arange(n),Hv)&(G0[:,1]>1.53); print('cabeza: mayor cambio mm',1e3*np.abs(sale-G0)[quieta].max()); sale[quieta]=G0[quieta]; return sale
def al_espacio(X,F2,o,f):
    m=f[(f[:,1]>1.44)&(f[:,1]<1.475)]; q=m[m[:,2].argmin()]; s=(1.459-PISO)/q[1]; t=np.array([0,PISO,.063-s*q[2]]); print('escala',s,'z',t[2]); return X*s+t,{k:v*s+t for k,v in o.items()}
if __name__=='__main__':
    X,F2,Q2,o,f,_=atleta(mezcla(1,.35,1,[('pelvis/bulge-decr',.4)])); T,o=al_espacio(X,F2,o,f); np.savez('T.npz',T=T,F=F2,**o); R=ajusta(T,F2,o); np.save('R.npy',R)
    bx=lambda V:(V[:,1]>.68)&(V[:,1]<.97)&(abs(V[:,0])<.215); guarda('R',R,np.r_[FH,FB],bx(R)); guarda('T',T,F2,bx(T))
