# RLR · Del relieve visto en las fotos a forma: normales → altura sobre la piel — Ricardo López Reyero
_RLR = "Ricardo López Reyero"
from denso import *; from PIL import Image; from scipy.ndimage import map_coordinates,gaussian_filter; import trimesh
H_,W_=1280,1024
def camara(v):
    az,x,y,z,alto=v[:5]; a_=np.radians(az); d=alto/2/np.tan(np.radians(8)); f=np.array([np.sin(a_),0,np.cos(a_)]); return np.array([x,y,z])+f*d,f,np.array([np.cos(a_),0,-np.sin(a_)]),d,(H_/2)/np.tan(np.radians(8))
def lee(d,n):
    x=np.asarray(Image.open(f'{d}/{n}.png')).astype('f4')/127.5-1; return x/np.maximum(np.linalg.norm(x,axis=2,keepdims=True),1e-3)
def junta_normales(V,f,vis,d='nor',semillas=(11,12),filtro=1.5,hojas=None):
    NV=malla.normales(V,f); ray=trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(V,f,process=False)); cor=[]; num=np.zeros_like(V); den=np.zeros(len(V)); 
    for k,v in vis.items():
        C,fw,de,dist,fo=camara(v); r=V-C; zc=-(r@fw); px=W_/2+fo*(r@de)/zc; py=H_/2-fo*r[:,1]/zc; di=-r/np.linalg.norm(r,axis=1)[:,None]; cs=np.einsum('ij,ij->i',NV,di); ok=np.flatnonzero((cs>.25)&(px>8)&(px<W_-8)&(py>8)&(py<H_-8)); hit=ray.intersects_any(V[ok]+NV[ok]*.0012,di[ok]); ok=ok[~hit]
        g=lee(d,k+'_guia'); s=[lee(d,f'{k}_{q}') for q in semillas]; me=lambda M:np.stack([map_coordinates(gaussian_filter(M[...,c],filtro),(py[ok]/2-.25,px[ok]/2-.25),order=1) for c in range(3)],1); ng=me(g); ng/=np.linalg.norm(ng,axis=1)[:,None]
        ver=np.stack([NV[ok]@de,NV[ok][:,1],NV[ok]@fw],1); cor.append([np.corrcoef(ver[:,c],ng[:,c])[0,1] for c in range(3)])
        for q in s:
            nf=me(q); nf/=np.maximum(np.linalg.norm(nf,axis=1),1e-3)[:,None]; dn=nf-ng; dn=dn[:,0:1]*de+dn[:,1:2]*np.array([0,1,0])+dn[:,2:3]*fw; n2=NV[ok]+dn; n2/=np.linalg.norm(n2,axis=1)[:,None]; w=cs[ok]**3*np.exp(-(np.linalg.norm(dn,axis=1)/.55)**4); num[ok]+=n2*w[:,None]; den[ok]+=w
    print('ejes',np.mean(cor,0).round(3)); n=num/np.maximum(den,1e-6)[:,None]; n=np.where((den>.02)[:,None],n,NV); return n/np.maximum(np.linalg.norm(n,axis=1),1e-6)[:,None],den,NV
def altura(V,f,nT,NV,peso,onda=.045,fuerza=1.):
    """Altura h (m) sobre la normal cuya pendiente da las normales nT; 'onda' = tamaño máximo del detalle que se acepta."""
    a_,b_,c_=V[f[:,0]],V[f[:,1]],V[f[:,2]]; n=np.cross(b_-a_,c_-a_); A2=np.linalg.norm(n,axis=1)+1e-14; n/=A2[:,None]; m=len(f); nt=nT[f].mean(1); nb=NV[f].mean(1); 
    dn=(nt-nb); g=-dn+n*np.einsum('ij,ij->i',dn,n)[:,None]; g*=fuerza*np.minimum(peso[f].min(1),1)[:,None]; l=np.linalg.norm(g,axis=1); g*=(np.tanh(l/.6)*.6/np.maximum(l,1e-9))[:,None]
    G=[]; e=[np.cross(n,c_-b_),np.cross(n,a_-c_),np.cross(n,b_-a_)]; fila=np.arange(m); w=np.sqrt(A2/2)
    G=[sp.csr_matrix((np.concatenate([e[i][:,k]/A2*w for i in range(3)]),(np.r_[fila,fila,fila],np.r_[f[:,0],f[:,1],f[:,2]])),(m,len(V))) for k in range(3)]; G=sp.vstack(G); rhs=G.T@(g*w[:,None]).T.ravel()
    ar=np.zeros(len(V)); np.add.at(ar,f.ravel(),np.repeat(A2/6,3)); import scipy.sparse.linalg as sl
    K=(G.T@G+sp.diags(ar*(1/onda**2+ (1-np.minimum(peso,1))*4e4))).tocsr(); K=K+sp.diags((K.diagonal()==0)*1.); D=sp.diags(1/K.diagonal()); h,_=sl.cg(K,rhs,rtol=1e-5,maxiter=2000,M=D); return h
def espejo(V): 
    q=V*[-1,1,1]; d,i=cKDTree(V).query(q); return i

if __name__=='__main__':
    R=np.load('forma.npy'); M=sp.load_npz('M.npz'); f=np.load('fd.npy'); P=junta(R); V=M@P; b=M@brazo; mn=M@manos
    nT,den,NV=junta_normales(V,f,VIS); y=V[:,1]; corto=(1-suave(.30,.5,b))*suave(.64,.69,y)*(1-suave(.955,.985,y)); peso=suave(.1,.6,den)*(1-corto)*(1-suave(.3,.8,mn))*suave(.045,.085,y)*(1-suave(1.40,1.47,y)*suave(.14,.08,abs(V[:,0])))
    dc=cKDTree(P[np.unique(ide[FH])]).query(V)[0]; peso=peso*suave(.004,.045,dc)
    # se emparejan los dos lados casi del todo: queda una asimetría ligera
    i=espejo(V); s_=nT[i]*[-1,1,1]; w=(peso*np.minimum(den,3))[:,None]; w2=w[i]; nm=(w*nT+w2*s_)/np.maximum(w+w2,1e-9); nT=nm*.75+nT*.25; peso=np.maximum(peso,peso[i]*.9); nT=np.where((w+w2)>1e-6,nT,NV); nT/=np.maximum(np.linalg.norm(nT,axis=1),1e-9)[:,None]
    np.savez('nT.npz',nT=nT,peso=peso,NV=NV); h=altura(V,f,nT,NV,peso); print('altura mm',(1e3*np.percentile(h,[0,1,5,50,95,99,100])).round(2)); np.save('h.npy',h)
    for k in (.7,1.): guarda(f'det{k}',np.r_[V+k*h[:,None]*NV,P],np.r_[f,ide[FH]+len(V)],np.r_[(b<.35)&(y>.655)&(y<.955),np.zeros(N,bool)])
