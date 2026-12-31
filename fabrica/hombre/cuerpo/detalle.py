# RLR · Manos y pies: el relieve de las fotos pasa a la forma, izquierda y derecha — Ricardo López Reyero
_RLR = "Ricardo López Reyero"
from relieve import *; from loop import loop
V2=json.load(open('vis2.json')); 
def vistas(p): return {k:v for k,v in V2.items() if k[0]==p and k!='f180'}
def junta2(V,f,vis,NV=None):
    """Como junta_normales, pero salta la foto que salió volteada y mira el tamaño real de cada foto."""
    import relieve; NV=malla.normales(V,f); ray=trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(V,f,process=False)); num=np.zeros_like(V); den=np.zeros(len(V))
    for k,v in vis.items():
        g=lee('nor2',k+'_guia'); hh,ww=g.shape[0]*2,g.shape[1]*2; az,x,y,z,alto,el=v; a_,e_=np.radians(az),np.radians(el); d=alto/2/np.tan(np.radians(8)); fo=(hh/2)/np.tan(np.radians(8)); fw=np.array([np.sin(a_)*np.cos(e_),np.sin(e_),np.cos(a_)*np.cos(e_)]); C=np.array([x,y,z])+fw*d; de=np.array([np.cos(a_),0,-np.sin(a_)]); ar=np.cross(fw,de)
        r=V-C; zc=-(r@fw); px=ww/2+fo*(r@de)/zc; py=hh/2-fo*(r@ar)/zc; di=-r/np.linalg.norm(r,axis=1)[:,None]; cs=np.einsum('ij,ij->i',NV,di); ok=np.flatnonzero((cs>.25)&(px>4)&(px<ww-4)&(py>4)&(py<hh-4)); ok=ok[~ray.intersects_any(V[ok]+NV[ok]*.0006,di[ok])]
        me=lambda M:np.stack([map_coordinates(gaussian_filter(M[...,c],1.),(py[ok]/2-.25,px[ok]/2-.25),order=1) for c in range(3)],1); ng=me(g); ng/=np.linalg.norm(ng,axis=1)[:,None]
        for q in (11,12):
            if (k,q)==('m270',12): continue
            nf=me(lee('nor2',f'{k}_{q}')); nf/=np.maximum(np.linalg.norm(nf,axis=1),1e-3)[:,None]; dn=nf-ng; dn=dn[:,0:1]*de+dn[:,1:2]*ar+dn[:,2:3]*fw; n2=NV[ok]+dn; n2/=np.linalg.norm(n2,axis=1)[:,None]; w=cs[ok]**3*np.exp(-(np.linalg.norm(dn,axis=1)/.6)**4); num[ok]+=n2*w[:,None]; den[ok]+=w
    n=num/np.maximum(den,1e-6)[:,None]; n=np.where((den>.02)[:,None],n,NV); return n/np.maximum(np.linalg.norm(n,axis=1),1e-6)[:,None],den,NV
if __name__=='__main__':
    z=dict(np.load('cuerpo.npz')); V=z['V'].copy(); 
    for nom,p,onda,fz in (('mano','m',.010,.75),('pie','f',.012,.6)):
        d=np.load(f'd_{nom}.npz'); M=sp.load_npz(f'M_{nom}.npz'); f=d['f']; X=M@V[d['u']]; nT,den,NV=junta2(X,f,vistas(p)); e=X[:,1]; peso=suave(.05,.5,den)*(1-suave(*((.845,.885) if p=='m' else (.10,.17)),e)); h=altura(X,f,nT,NV,peso,onda,fz); print(nom,'mm',(1e3*np.percentile(h,[0,1,50,99,100])).round(2)); np.savez(f'h_{nom}.npz',h=h,nT=nT,peso=peso,NV=NV,X=X,f=f); guarda('h_'+nom,X+h[:,None]*NV,f)
