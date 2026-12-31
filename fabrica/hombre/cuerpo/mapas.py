# RLR · Los dos cuadros de la piel del cuerpo: relieve/palma/calor/cielo y color fino sacado de las fotos — Ricardo López Reyero
_RLR = "Ricardo López Reyero"
from detalle import *; from tela_uv import *; from PIL import Image; import os,sys
Image.MAX_IMAGE_PIXELS=None; S=int(sys.argv[1]) if len(sys.argv)>1 else 2048
z=np.load('fin.npz'); PT,T3,rUV,rGeo,FW,V,uvW,UV=z['PT'],z['T3'],z['rUV'],z['rGeo'].astype(int),z['FW'],z['V'],z['uvW'],z['UV']; Fg=rGeo[T3]; n0,GUP,GUM=int(z['n0']),int(z['GUP']),int(z['GUM']); NR=malla.normales(PT,Fg)
sinU=(Fg<GUP).all(1); Tb,Fb=T3[sinU],Fg[sinU]
# ---- lo que ve cada foto
def cam(az,x,y,z_,alto,el=0.):
    a_,e_=np.radians(az),np.radians(el); d=alto/2/np.tan(np.radians(8)); fw=np.array([np.sin(a_)*np.cos(e_),np.sin(e_),np.cos(a_)*np.cos(e_)]); de=np.array([np.cos(a_),0,-np.sin(a_)]); return np.array([x,y,z_])+fw*d,fw,de,np.cross(fw,de)
VIS={f'{p}{q}':[q,0,y,0.,h] for p,y,h in (('t',1.17,.80),('p',.36,.92)) for q in (0,40,90,140,180,220,270,320)}
BUENA=dict(t0=12,t40=11,t320=12,t90=12,t270=12,t140=12,t220=12,t180=12,p0=12,p40=11,p320=12,p90=11,p270=11,p140=12,p180=12,p220=12); GAN={'t0':5,'t180':5,'p0':4,'p180':4}
ray=trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(PT,Fg,process=False)); L=[('foto/'+k+'_'+str(BUENA[k])+'.jpg',cam(*v),GAN.get(k,1),0) for k,v in VIS.items()]
CER=dict(m90=12,m30=12,m150=11,m210=11,m270=11,m330=11,f0=11,f90=11,f45=12,f270=11,f320=11,fs=12); L+=[('foto2/'+k+'_'+str(q)+'.jpg',cam(*V2[k]),{'m150':3,'fs':3}.get(k,1),1 if k[0]=='m' else 2) for k,q in CER.items()]
ab=np.abs(PT[:,0]); esM=(ab>.20)&(PT[:,1]<.90)&(PT[:,1]>.62); PL_=PT*[1,1,1]; mano=np.where(esM,suave(.885,.850,PT[:,1]),0); pie=suave(.10,.04,PT[:,1])
vis=[]
for f,(C,fw,de,ar),g,tipo in L:
    P=PT.copy(); Nn=NR.copy()
    if tipo: s=np.where(P[:,0]<0,-1,1); P[:,0]*=s; Nn[:,0]*=s
    r=C-P; dd=np.linalg.norm(r,axis=1); di=r/dd[:,None]; c=np.einsum('ij,ij->i',Nn,di); w=np.where(c>.2,c,0)**(6 if tipo==0 else 7)*g; ok=np.flatnonzero(w>1e-4); w2=np.zeros(len(P)); w2[ok]=np.where(ray.intersects_any(P[ok]+Nn[ok]*.0015,di[ok]),0,w[ok]); w2*={0:(1-mano)*(1-pie)+1e-6*((mano>0)|(pie>0)),1:mano,2:pie}[tipo]; vis.append(w2)
A=np.c_[PT,np.array(vis).T].astype('f4'); out=np.zeros((S,S,A.shape[1]),'f4'); ll=np.zeros((S,S),np.uint8); pinta(rUV,Tb,Fb,A.astype(float),out,ll,S); m=ll>0; print('cubierto',m.mean().round(3)); pos=out[m][:,:3]; num=np.zeros((len(pos),3),'f4'); den=np.zeros(len(pos),'f4')+2e-2
for j,(f,(C,fw,de,ar),g,tipo) in enumerate(L):
    im=np.asarray(Image.open(f).convert('RGB')).astype('f4')/255; im=im**2.2; h,w_=im.shape[:2]; esc=h/960 if tipo==0 else 1
    lin=np.log(im+.012); fondo=(np.abs(im-im.mean(2,keepdims=True)).max(2)<.018); negro=im.max(2)<.035; from scipy.ndimage import binary_dilation,binary_opening; ok=~(binary_dilation(binary_opening(fondo,iterations=2),iterations=3)|binary_dilation(binary_opening(negro,iterations=3),iterations=26 if tipo==0 else 6)); okf=ok.astype('f4'); mar=np.minimum(np.minimum(*np.meshgrid(np.minimum(np.arange(w_),w_-1-np.arange(w_)),np.minimum(np.arange(h),h-1-np.arange(h)))),1e9); suv=np.clip((gaussian_filter(okf,14 if tipo==0 else 5)-.55)/.42,0,1)*suave(2,60,mar.astype(float))
    def pasa(x,s): return gaussian_filter(x*okf,s)/np.maximum(gaussian_filter(okf,s),.02)
    lum=lin@np.array([.3,.55,.15],'f4'); s=(20 if tipo==0 else 34); Lh=lum-pasa(lum,s); cro=lin-lum[...,None]; Ch=np.stack([cro[...,c]-np.median(cro[...,c][ok]) for c in range(3)],2); Ch=np.stack([.55*pasa(Ch[...,c],1.2)+.45*(Ch[...,c]-pasa(Ch[...,c],60)) for c in range(3)],2); D=np.tanh(Lh/.55)[...,None]*.55+np.tanh(Ch/.35)*.35; D[~ok]=0; D*={0:1.,1:.9,2:.62}[tipo]
    P=pos.copy(); P[:,0]=np.where((P[:,0]<0)&(tipo>0),-P[:,0],P[:,0]); r=P-C; zc=-(r@fw); fo=(h/2)/np.tan(np.radians(8)); px=w_/2+fo*(r@de)/zc-.5; py=h/2-fo*(r@ar)/zc-.5; w=out[m][:,3+j].copy(); w*=(px>3)&(px<w_-4)&(py>3)&(py<h-4); k=w>1e-7; oo=map_coordinates(suv,(py[k],px[k]),order=1); w=w[k]*oo*oo; 
    for c in range(3): num[k,c]+=w*map_coordinates(D[...,c],(py[k],px[k]),order=1)
    den[k]+=w
D=np.zeros((S,S,3),'f4'); D[m]=num/den[:,None]; med=np.median(D[m],0); print('mediana',med); D[m]-=med; D=sangra(D,ll); C3=np.round(np.clip(.5+D*.5,0,1)*255).astype(np.uint8); 
Image.fromarray(C3).save(f'motor/piel_color_{S}.webp',quality=88,method=5)
# ---- cuadro de relieve
B=np.asarray(Image.open('/home/user/super3/photohuman/assets/tex/skin_body.png').resize((S,S),Image.LANCZOS)).astype('f4').copy(); W4=None
def detalle_de(nom):
    d=np.load(f'd_{nom}.npz'); h=np.load(f'h_{nom}.npz'); q=np.zeros(len(V),bool); q[d['u']]=1; ct=np.flatnonzero(q[FW].all(1)); uu,fi=np.unique(uvW[ct],return_inverse=True); f=fi.reshape(-1,3); M=sp.identity(len(uu),format='csr')
    for _ in range(2): f,mm=medio(f,M.shape[0]); M=mm@M
    lugar_=np.full(len(V),-1); lugar_[d['u']]=np.arange(len(d['u'])); fc=lugar_[FW[ct]]; Mc=sp.identity(len(d['u']),format='csr'); f2=fc
    for _ in range(2): f2,mm=medio(f2,Mc.shape[0]); Mc=mm@Mc
    hh=h['h']; assert (f2==h['f']).all(),nom; res=(hh-Mc@hh[:len(d['u'])])*1e3; return M@UV[uu],f,h['f'],res
for nom in ('mano','pie'):
    uv,f,ff,res=detalle_de(nom); print(nom,'detalle mm',np.percentile(res,[1,50,99]).round(3))
    for der in (0,1):
        q=uv.copy(); 
        if der: q[:,0]=(1.5 if nom=='mano' else .5)-q[:,0]
        o=np.zeros((S,S,2),'f4'); l=np.zeros((S,S),np.uint8); ed=np.zeros(len(res)); X=np.load(f'h_{nom}.npz')['X']; ed=suave(.88,.86,X[:,1]) if nom=='mano' else suave(.17,.12,X[:,1]); pinta(q,f,ff,np.c_[res,ed],o,l,S); k=l>0
        viejo=(B[...,0]-128)/127; 
        if nom=='mano': B[...,0]=np.where(k,128+127*(viejo*(1-.45*o[...,1])+np.tanh(o[...,0]*1.2)*o[...,1]),B[...,0])
        else: B[...,0]=np.where(k,128+127*np.tanh(o[...,0]*1.2),B[...,0])
# pies: palma, calor y cielo
esF=(Fb[:,0]>=n0)|(Fb[:,1]>=n0)|(Fb[:,2]>=n0); ny=NR[:,1]; y=PT[:,1]+.05; zf=PT[:,2]; pal=.45*suave(-.45,-.8,ny)*suave(.022,.012,y); pal=np.maximum(pal,.45*suave(.0125,.006,y)*suave(-.1,-.6,ny)); dedo=suave(.10,.125,zf); talon=suave(-.085,-.105,zf)*suave(.05,.02,y); tob=np.exp(-((y-.085)/.018)**2)*suave(.6,.9,abs(NR[:,0])); cal=np.clip(.10+.40*dedo+.42*talon+.22*tob+.18*(pal>.1),0,.75)
rng=np.random.default_rng(5); ds=rng.normal(size=(64,3)); ds/=np.linalg.norm(ds,axis=1)[:,None]; idf=np.unique(Fb[esF]); s_=np.zeros(len(idf)); t_=np.zeros(len(idf)); 
for dv in ds: c=np.maximum(NR[idf]@dv,0); s_+=c*~ray.intersects_any(PT[idf]+NR[idf]*.001,np.tile(dv,(len(idf),1))); t_+=c
cie=np.ones(len(PT)); cie[idf]=s_/t_; o=np.zeros((S,S,3),'f4'); l=np.zeros((S,S),np.uint8); pinta(rUV,Tb[esF],Fb[esF],np.c_[pal,cal,cie],o,l,S); arr=l.copy(); vv,uu_=np.mgrid[0:S,0:S]; cuad=(uu_<S*.5)&(vv<S*.5); o2=sangra(o,l); k=cuad; 
R0=np.zeros((S,S,1),'f4'); R0[...,0]=B[...,0]; ll2=((l>0)&cuad).astype(np.uint8); Rs=sangra(R0,ll2)[...,0]; B[...,0]=np.where(cuad,Rs,B[...,0]); 
for c,q in ((1,o2[...,0]),(2,o2[...,1]),(3,o2[...,2])): B[...,c]=np.where(k,np.round(255*q),B[...,c])
Image.fromarray(np.clip(np.round(B),0,255).astype(np.uint8),'RGBA').save(f'motor/skin_body_{S}.png',optimize=S<4096); print({f:round(os.path.getsize('motor/'+f)/1e6,2) for f in os.listdir('motor')})
