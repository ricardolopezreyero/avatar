# RLR · Pinta triángulos en el cuadro de la piel (con sus datos por esquina) — Ricardo López Reyero
_RLR = "Ricardo López Reyero"
import numpy as np,numba as nb,scipy.sparse as sp
@nb.njit(parallel=False,fastmath=True)
def pinta(uv,F,Fa,A,out,lleno,n):
    k=A.shape[1]
    for t in range(len(F)):
        x0,y0=uv[F[t,0],0]*n-.5,(1-uv[F[t,0],1])*n-.5; x1,y1=uv[F[t,1],0]*n-.5,(1-uv[F[t,1],1])*n-.5; x2,y2=uv[F[t,2],0]*n-.5,(1-uv[F[t,2],1])*n-.5
        d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(d)<1e-12: continue
        a,b=int(np.floor(min(x0,x1,x2)))-1,int(np.ceil(max(x0,x1,x2)))+1; c,e=int(np.floor(min(y0,y1,y2)))-1,int(np.ceil(max(y0,y1,y2)))+1
        for y in range(max(c,0),min(e+1,n)):
            for x in range(max(a,0),min(b+1,n)):
                w1=((x-x0)*(y2-y0)-(x2-x0)*(y-y0))/d; w2=((x1-x0)*(y-y0)-(x-x0)*(y1-y0))/d; w0=1-w1-w2; m=min(w0,w1,w2); 
                if m>=-1e-6: q=2
                elif m>-1.5: # orilla: hasta un texel afuera
                    s=np.sqrt(abs(d)); 
                    if m*s<-1.1: continue
                    q=1
                else: continue
                if q>lleno[y,x]:
                    lleno[y,x]=q
                    for j in range(k): out[y,x,j]=w0*A[Fa[t,0],j]+w1*A[Fa[t,1],j]+w2*A[Fa[t,2],j]
def medio(F,n):
    e=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1); E,i=np.unique(e,axis=0,return_inverse=True); i=i.ravel(); m=len(F); ne=len(E); M=sp.vstack([sp.identity(n),sp.csr_matrix((np.full(2*ne,.5),(np.repeat(np.arange(ne),2),E.ravel())),(ne,n))]).tocsr(); a,b,c=i[:m]+n,i[m:2*m]+n,i[2*m:]+n
    return np.r_[np.c_[F[:,0],a,c],np.c_[F[:,1],b,a],np.c_[F[:,2],c,b],np.c_[a,b,c]],M
def sangra(I,ll,pasos=6):
    """Extiende la orilla de cada isla para que no asome el fondo."""
    from scipy.ndimage import distance_transform_edt as D
    d,(i,j)=D(ll==0,return_indices=True); m=(ll==0); I=I.copy(); I[m]=I[i[m],j[m]]; return I
