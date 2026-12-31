# RLR · Subdivisión de Loop con su matriz — Ricardo López Reyero
_RLR = "Ricardo López Reyero"
import numpy as np,scipy.sparse as sp
def loop(F,n):
    e=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1); op=np.r_[F[:,2],F[:,0],F[:,1]]; E,i,c=np.unique(e,axis=0,return_inverse=True,return_counts=True); i=i.ravel(); m=len(F); ne=len(E); bor=c==1
    r=[];k=[];v=[]; add=lambda a,b,w:(r.append(a),k.append(b),v.append(np.broadcast_to(w,a.shape).astype(float)))
    ie=np.arange(ne); w=np.where(bor,.5,.375); add(ie+n,E[:,0],w); add(ie+n,E[:,1],w); q=~bor[i]; add(i[q]+n,op[q],.125)
    A=sp.csr_matrix((np.ones(2*ne),(E.ravel(),E[:,::-1].ravel())),(n,n)); g=np.asarray(A.sum(1)).ravel(); Eb=E[bor]; B=sp.csr_matrix((np.ones(2*len(Eb)),(Eb.ravel(),Eb[:,::-1].ravel())),(n,n)); b=np.asarray(B.sum(1)).ravel()>0
    be=np.where(g==3,3/16,3/(8*np.maximum(g,1))); P=sp.diags((~b)*(1-g*be))+sp.diags((~b)*be)@A+sp.diags(b*.75)+sp.diags(b*.125)@B
    M=sp.vstack([P,sp.csr_matrix((np.concatenate(v),(np.concatenate(r)-n,np.concatenate(k))),(ne,n))]).tocsr(); a,b_,c_=i[:m]+n,i[m:2*m]+n,i[2*m:]+n
    return np.r_[np.c_[F[:,0],a,c_],np.c_[F[:,1],b_,a],np.c_[F[:,2],c_,b_],np.c_[a,b_,c_]],M
