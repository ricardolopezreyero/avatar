# RLR · Herramientas de malla: subdividir, medir, normales, cortes — Ricardo López Reyero
import numpy as np, scipy.sparse as sp
_RLR="Ricardo López Reyero"
def tri(Q): return np.r_[Q[:,[0,1,2]],Q[:,[0,2,3]]]
def lados(Q):
    e=np.stack([Q,np.roll(Q,-1,1)],2).reshape(-1,2); s=np.sort(e,1); u,inv,c=np.unique(s,axis=0,return_inverse=True,return_counts=True); return u,inv.ravel(),c
def catmull(Q,n):
    """Matriz de una subdivisión de Catmull-Clark (orilla incluida) y los cuadros nuevos."""
    m=len(Q); E,inv,c=lados(Q); k=len(E); b=c==1
    F=sp.csr_matrix((np.full(4*m,.25),(np.repeat(np.arange(m),4),Q.ravel())),(m,n)); M=sp.csr_matrix((np.full(2*k,.5),(np.repeat(np.arange(k),2),E.ravel())),(k,n))
    EF=sp.csr_matrix((np.ones(4*m),(inv,np.repeat(np.arange(m),4))),(k,m)); d=sp.diags(np.where(b,0,.5)/1.); Ep=sp.diags(np.where(b,1,.5))@M+d@(sp.diags(1/np.maximum(np.asarray(EF.sum(1)).ravel(),1))@EF@F)
    VF=sp.csr_matrix((np.ones(4*m),(Q.ravel(),np.repeat(np.arange(m),4))),(n,m)); vf=np.maximum(np.asarray(VF.sum(1)).ravel(),1); VE=sp.csr_matrix((np.ones(2*k),(E.ravel(),np.repeat(np.arange(k),2))),(n,k)); ve=np.maximum(np.asarray(VE.sum(1)).ravel(),1)
    o=np.zeros(n,bool); o[E[b].ravel()]=True; I=sp.identity(n,format='csr'); N=vf
    dentro=sp.diags(1/N)@(sp.diags(1/vf)@VF@F)+sp.diags(2/N)@(sp.diags(1/ve)@VE@M)+sp.diags((N-3)/N)@I
    VB=sp.csr_matrix((np.ones(2*b.sum()),(E[b].ravel(),np.repeat(np.flatnonzero(b),2))),(n,k)); fuera=.75*I+.125*(sp.csr_matrix((np.ones(2*b.sum()),(E[b].ravel(),E[b][:,::-1].ravel())),(n,n)))
    Vp=sp.diags((~o).astype(float))@dentro+sp.diags(o.astype(float))@fuera
    A=sp.vstack([Vp,Ep,F]).tocsr(); e=inv.reshape(m,4)+n; f=np.arange(m)+n+k; q=np.stack([np.stack([Q[:,i],e[:,i],f,e[:,i-1]],1) for i in range(4)],1).reshape(-1,4); return A,q
def normales(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,i],n) for i in range(3)]; return N/np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
def vecinos(Q,n):
    E,_,_=lados(Q); A=sp.csr_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)); return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def corte(V,F,p,d,cerca=None):
    """Perímetro (casco convexo, como cinta métrica) del corte con el plano por p con normal d; `cerca`: sólo lo que esté a menos de ese radio."""
    from scipy.spatial import ConvexHull
    d=np.asarray(d,float)/np.linalg.norm(d); s=(V-p)@d; P=[]
    for a,b in ((0,1),(1,2),(2,0)):
        i,j=F[:,a],F[:,b]; k=(s[i]>0)!=(s[j]>0); t=s[i[k]]/(s[i[k]]-s[j[k]]); P.append(V[i[k]]+t[:,None]*(V[j[k]]-V[i[k]]))
    P=np.vstack(P); 
    if cerca: P=P[np.linalg.norm(P-p,axis=1)<cerca]
    u=np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0]); u/=np.linalg.norm(u); w=np.cross(d,u); q=np.c_[P@u,P@w]; h=ConvexHull(q); return h.area
