# RLR · Arma los datos del cuerpo nuevo de H1 para el motor — Ricardo López Reyero
_RLR = "Ricardo López Reyero"
from detalle import *; from tela_uv import *; import xatlas,os
FORE=.027; UVB=a('rUV').astype(float); n0=len(G0); NT_=5
z=dict(np.load('cuerpo.npz')); V=z['V'].copy(); FW=z['F']; nfk,npie=int(z['nfk']),int(z['npie']); ni=(len(V)-N)//2; mw=np.zeros(N,int); mw[ide[u]]=ide[a('mirror').astype(int)[u]]; o={k[2:]:v for k,v in z.items() if k[:2]=='o_'}
esp=np.r_[mw,np.arange(ni)+N+ni,np.arange(ni)+N]; ys=(junta(z['R'])[:,1]); 
Vg=V.copy()                                      # la forma sin el detalle: sobre ésta se tomaron las fotos
for nom in ('mano','pie'):
    d=np.load(f'd_{nom}.npz'); h=np.load(f'h_{nom}.npz'); q=(h['h'][:,None]*h['NV'])[:len(d['u'])]*(.9 if nom=='mano' else .9); V[d['u']]+=q; V[esp[d['u']]]+=q*[-1,1,1]*[1,.97,1.03]
# ---- esquinas de cada triángulo en el cuadro: cuerpo (las suyas), pies (nuevas)
P0=junta(np.load('forma.npy')); 
def quedan():
    fb=ide[FB]; import pies as _p; y=(junta(z['R'])[:,1]); return None
fb=ide[FB]; clave={tuple(t):i for i,t in enumerate(fb.tolist())}; cual=np.array([clave[tuple(t)] for t in FW[:nfk].tolist()]); FBq=a('idx_skinBody').reshape(-1,3).astype(int)[cual]
Fl,Fr=FW[nfk:nfk+npie],FW[nfk+npie:]; cz=Vg[Fl].mean(1); dedo=cz[:,2]>np.percentile(cz[:,2],100)-.062
uvF=np.zeros((npie,3),int); UVn=[]; k0=len(UVB)
for g,(u0,v0) in ((~dedo,(.2525,.507)),(dedo,(.2525,.755))):
    f=Fl[g]; uu,fi=np.unique(f,return_inverse=True); at=xatlas.Atlas(); at.add_mesh(Vg[uu].astype('f4'),fi.reshape(-1,3).astype('u4')); co=xatlas.ChartOptions(); co.max_cost=6.; co.normal_deviation_weight=1.; co.normal_seam_weight=1.; po=xatlas.PackOptions(); po.resolution=980; po.padding=5; po.bilinear=True; at.generate(co,po); vm,idx,uv=at[0]; print('mapa del pie',len(vm),'islas',at.chart_count,'uso',round(at.utilization,2),at.width,at.height); uv=uv*[at.width,at.height]/max(at.width,at.height); UVn.append(uv*.238+[u0,v0]); uvF[g]=idx+k0; k0+=len(vm); 
    r=uu[vm]; UVn[-1]=(UVn[-1],r)
UVL=np.vstack([q[0] for q in UVn]); GL=np.concatenate([q[1] for q in UVn]); UVR=np.c_[.5-UVL[:,0],UVL[:,1]]; uvR=(uvF+len(UVL))[:,[0,2,1]]; UV=np.r_[UVB,UVL,UVR]; Gw=np.r_[np.full(len(UVB),-1),GL,esp[GL]]     # Gw: vértice soldado de cada esquina nueva
# ---- uñas: 20 placas con cuerpo propio; cada una tiene su cuadrito en la franja libre v .484–.5
import re; from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator; from scipy.sparse.csgraph import connected_components
SK=open('/home/user/super3/photohuman/src/materials/skin.js').read(); PL=np.array([float(x) for x in re.findall(r'-?\d+\.?\d*',re.search(r'const NAILS = \[ //.*?\n(.*?)\];',SK,re.S)[1])]).reshape(5,14); EN=.0042; PASO=.0122
def lugar(k,q): p=PL[k]; d=(q-p[:2])*100; m=np.c_[np.ones(len(d)),d,d[:,0]**2,d[:,0]*d[:,1],d[:,1]**2]; return np.c_[m@p[2:8],m@p[8:14]]
S_=np.r_[-1.04,-.97,-.88,-.72,-.45,-.1,.3,.65,.9,1.0,1.10]; TT=np.linspace(-1,1,9)
def rejilla(): 
    s,t=np.meshgrid(S_,TT,indexing='ij'); an=(1-np.clip(np.abs(np.where(s>.3,(s-.3)*.75+.15,s)),0,.985)**2.8)**(1/2.8); an=np.where(s>.3,np.maximum(an,.80),np.maximum(an,.30)); return s,t*an
s_,t_=rejilla(); ns,nt=s_.shape; NP=ns*nt; cuadro=np.array([[i*nt+j,i*nt+j+1,(i+1)*nt+j+1,(i+1)*nt+j] for i in range(ns-1) for j in range(nt-1)]); NU=[]; NN=[]; NS=[]; quien=[]
dm=np.load('d_mano.npz'); hm=np.load('h_mano.npz'); Xm=hm['X']+hm['h'][:,None]*hm['NV']*.9; Fm=hm['f']; Nm=malla.normales(Xm,Fm)
# cuadro de la mano densa: mismas mitades que la malla
def mitades(FwSub,uvSub,veces):
    uu,fi=np.unique(uvSub,return_inverse=True); f=fi.reshape(-1,3); M=sp.identity(len(uu),format='csr')
    for _ in range(veces): f,m=medio(f,M.shape[0]); M=m@M
    return uu,f,M
def cual_de(d):     # triángulos gruesos de una parte, en el orden en que se subdividió
    m=np.zeros(len(V),bool); m[d['u']]=1; return np.flatnonzero(m[FW].all(1))
uvW=np.r_[FBq,uvF,uvR]; cm=cual_de(dm); uu,fum,Mum=mitades(FW[cm],uvW[cm],2); UVm=Mum@UV[uu]; pv=np.zeros((len(Xm),2)); pv[Fm.ravel()]=UVm[fum.ravel()]
for k in range(5):
    m=np.linalg.norm(np.c_[.75+abs(pv[:,0]-.75),pv[:,1]]-PL[k][:2],axis=1)<.0135; q=lugar(k,np.c_[.75+abs(pv[m][:,0]-.75),pv[m][:,1]]); g=np.c_[s_.ravel(),t_.ravel()]; g2=np.c_[np.minimum(g[:,0],1.0),g[:,1]]; I=LinearNDInterpolator(q,np.c_[Xm[m],Nm[m]]); r=I(g2); J2=NearestNDInterpolator(q,np.c_[Xm[m],Nm[m]])(g2); r=np.where(np.isnan(r),J2,r); p,nn=r[:,:3],r[:,3:]; nn/=np.linalg.norm(nn,axis=1)[:,None]
    pp=p.reshape(ns,nt,3); eje=pp[-3].mean(0)-pp[4].mean(0); L_=np.linalg.norm(eje); eje/=L_; mid=nn.reshape(ns,nt,3)[3:8].mean((0,1)); mid/=np.linalg.norm(mid); lado=np.cross(mid,eje); nn=nn*.35+mid*.65; nn/=np.linalg.norm(nn,axis=1)[:,None]
    NU.append((p,nn,eje,mid)); quien.append((k,1)); NS.append(g)
# dedos del pie: cinco piezas sueltas por delante
dp=np.load('d_pie.npz'); hp=np.load('h_pie.npz'); Xp=hp['X']+hp['h'][:,None]*hp['NV']*.9; Fp=hp['f']; rp=trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(Xp,Fp,process=False)); best=None
for inc in np.arange(-.2,.9,.1):
    for c_ in np.arange(.012,.06,.003):
        w=Xp[:,2]+inc*(Xp[:,0]-Xp[:,0].min()); k=w>w.max()-c_-.0; ff=Fp[k[Fp].all(1)]; 
        if len(ff)<50: continue
        A_=sp.csr_matrix((np.ones(len(ff)*3),(ff.ravel(),np.roll(ff,1,1).ravel())),(len(Xp),len(Xp))); nc,lb=connected_components(A_,directed=False); cn=np.bincount(lb); gr=np.flatnonzero(cn>60)
        if len(gr)==5 and (best is None or cn[gr].min()>best[0]): best=(cn[gr].min(),[Xp[lb==g_] for g_ in gr],inc,c_)
print('dedos del pie: puntos',best[0],'inclinación',best[2],best[3]); TOES=sorted(best[1],key=lambda C:C[:,0].mean()); print([C.mean(0).round(3).tolist() for C in TOES])
LN=[.0145,.0098,.0090,.0082,.0072]
for k,C in enumerate(TOES):
    c0=C.mean(0); D_=C-c0; ev,Ev=np.linalg.eigh(np.cov(D_[:,[0,2]].T)); ax=np.array([.10 if k==0 else .0,0,1.]) if k==0 else np.array([Ev[0,1],0,Ev[1,1]]); ax*=np.sign(ax[2]); ax/=np.linalg.norm(ax); 
    if ax[2]<.9: ax=np.array([.0-.06*k,0,1.]); ax/=np.linalg.norm(ax)
    lat=np.array([ax[2],0,-ax[0]]); a1=(D_@ax); tip=a1.max(); w=(D_@lat); an=np.percentile(w,97)-np.percentile(w,3); cm_=(np.percentile(w,97)+np.percentile(w,3))/2; hw=an*(.37 if k==0 else .33); L_=LN[k]; g=np.c_[s_.ravel(),t_.ravel()]; along=tip-(.0030 if k==0 else .0022 if k<4 else .0034)-L_*(1-np.minimum(g[:,0],1.))/2; org=c0+along[:,None]*ax+(g[:,1]*hw+cm_)[:,None]*lat; org[:,1]=c0[1]+.05; dr=np.tile([0,-1.,0],(len(org),1)); t_i,r_i,loc=rp.intersects_id(org,dr,multiple_hits=False,return_locations=True); p=np.full((len(org),3),np.nan); p[r_i]=loc; nn=np.zeros_like(p); tn=np.cross(Xp[Fp[:,1]]-Xp[Fp[:,0]],Xp[Fp[:,2]]-Xp[Fp[:,0]]); tn/=np.linalg.norm(tn,axis=1)[:,None]; nn[r_i]=tn[t_i]; fal=np.isnan(p[:,0]); print('dedo',k,'an mm',round(an*1e3,1),'faltan',fal.sum(),g[fal][:6].round(2).tolist()); assert fal.sum()<20; ce=np.array([np.flatnonzero(~fal)[np.linalg.norm(org[~fal][:,[0,2]]-org[j_][[0,2]],axis=1).argmin()] for j_ in np.flatnonzero(fal)],int); p[fal]=np.c_[org[fal][:,0],p[ce][:,1],org[fal][:,2]]; nn[fal]=nn[ce]
    mid=nn.reshape(ns,nt,3)[3:8,2:7].mean((0,1)); mid/=np.linalg.norm(mid); eje=ax-mid*(ax@mid); eje/=np.linalg.norm(eje)
    # placa pareja: se ajusta una superficie suave (cuadrática) a la piel de abajo y se deja arquear a lo ancho
    B_=np.c_[np.ones(len(g)),g,g[:,0]**2,g[:,0]*g[:,1],g[:,1]**2]; co_=np.linalg.lstsq(B_,p@mid,rcond=None)[0]
    if k==4: co_[4]*=.3; co_[3]=min(co_[3],-.0002); co_[5]=min(co_[5],-.0004); co_[0]+=np.percentile(p@mid-B_@co_,85)   # dedo chico: siempre abombada, nunca hundida
    al=B_@co_; p=p+(al-p@mid)[:,None]*mid*.85; nn=nn*.2+mid*.8; nn/=np.linalg.norm(nn,axis=1)[:,None]; NU.append((p,nn,eje,mid)); quien.append((5+k,1)); NS.append(g); print('uña pie',k,'ancho mm',round(2e3*hw,1),'largo',1e3*L_)
NVv=[];NFf=[];NUV=[];NQ=[]
for i,((p,nn,eje,mid),(k,_)) in enumerate(zip(NU,quien)):
    g=NS[i]; al=.00042 if k<5 else .0005 if k<9 else .00045; libre=np.maximum(g[:,0]-1.,0)*(.010 if k<5 else .008 if k<9 else .002); top=p+nn*(al*suave(-1.06,-.86,g[:,0])+.00004)[:,None]-nn*(.00016*np.abs(g[:,1])**3)[:,None]+eje*libre[:,None]; 
    # faldón: la orilla baja hasta meterse en la piel
    T3=top.reshape(ns,nt,3); N3=nn.reshape(ns,nt,3); bor=[(r_,0) for r_ in range(ns)]+[(ns-1,c_) for c_ in range(1,nt)]+[(r_,nt-1) for r_ in range(ns-2,-1,-1)]+[(0,c_) for c_ in range(nt-2,0,-1)]; ib=[r_*nt+c_ for r_,c_ in bor]; bajo=np.array([T3[r_,c_]-N3[r_,c_]*(.0009 if r_<ns-1 else .0006) for r_,c_ in bor]); b0=NP; nb_=len(bor)
    q=[*cuadro]; f=malla.tri(np.array(q)); tn=np.cross(top[f[:,1]]-top[f[:,0]],top[f[:,2]]-top[f[:,0]]); 
    if (tn@mid).sum()<0: f=f[:,[0,2,1]]; gir=False
    else: gir=True
    fs=[]; 
    for j in range(nb_): A1,B1=ib[j],ib[(j+1)%nb_]; C1,D1=b0+(j+1)%nb_,b0+j; fs+=[[A1,D1,C1],[A1,C1,B1]]
    fs=np.array(fs); cen=top.mean(0); tn=np.cross(np.r_[top,bajo][fs[:,1]]-np.r_[top,bajo][fs[:,0]],np.r_[top,bajo][fs[:,2]]-np.r_[top,bajo][fs[:,0]]); ou=np.r_[top,bajo][fs].mean(1)-cen; 
    if (tn*ou).sum()<0: fs=fs[:,[0,2,1]]
    pv_=np.r_[top,bajo]; NVv.append(pv_); NFf.append(np.r_[f,fs]); c=np.array([.004+PASO*(k+.5),.492]); gg=np.r_[g,g[ib]]; NUV.append(c+gg*[EN,EN]*[.97,.97]); 
nn1=[len(x) for x in NVv]; print('placas',nn1[0],'puntos cada una; esquina más afuera',np.abs(np.vstack(NS)).max(0))
# ---- todo junto en la numeración del motor: viejos 0..n0-1 · pies · uñas de pie · uñas de mano
NU_=nn1[0]; VP=V[N:]; giro=np.array([-1,1,1]); 
def par(L): return [x for x in L]+[x*giro for x in L]
unasP=[NVv[k] for k in range(5,10)]; unasM=[NVv[k] for k in range(5)]
GP=n0+len(VP); GUP=GP; GUM=GP+10*NU_; nT=GUM+10*NU_; rep=np.full(N,-1); rep[inv]=u; aG=lambda w:np.where(w<N,rep[np.minimum(w,N-1)],n0+w-N)
Rn=separa(V[:N],z['R']); PT=np.vstack([Rn,VP,*unasP,*[x*[-1.004,1,1]+[0,0,.0035] for x in unasP],*unasM,*[x*giro for x in unasM]])
TriB=a('idx_skinBody').reshape(-1,3).astype(int)[cual]; rg=[a('rGeo').astype(int),aG(GL),aG(esp[GL])]; ruv=[UVB,UVL,UVR]; tris=[TriB,uvF,uvR]; k0=len(UVB)+2*len(UVL); FG=[aG(FW)]
# esquinas de uñas: cada placa su cuadrito; derecha e izquierda comparten
for i in range(20):
    k=(5+i%5) if i<10 else i%5; de=(i//5)%2; g0=n0+len(VP)+i*NU_; f=NFf[k][:,[0,2,1]] if de else NFf[k]; rg.append(np.arange(NU_)+g0); ruv.append(NUV[k]); tris.append(f+k0); FG.append(f+g0); k0+=NU_
rGeo=np.concatenate(rg); rUV=np.vstack(ruv); T3=np.vstack(tris); FG=np.vstack(FG); assert nT<65536 and (rGeo>=0).all(); print('vértices',nT,'esquinas',len(rGeo),'triángulos cuerpo',len(T3))
# ---- anillo de 8 vecinos en orden, soldado
def anillo(F,quien,W=None):
    from collections import defaultdict
    sig=defaultdict(dict)
    for p,q,r in F.tolist(): sig[p][q]=r; sig[q][r]=p; sig[r][p]=q
    out=np.zeros((len(quien),8),int)
    for j,v in enumerate(quien.tolist()):
        s=sig[v]; 
        if not s: out[j]=v; continue
        ini=[x for x in s if x not in s.values()]; x=ini[0] if ini else next(iter(s)); L=[x]
        while x in s and s[x]!=L[0] and len(L)<24: x=s[x]; L.append(x)
        out[j]=np.array(L)[np.round(np.linspace(0,len(L),8,endpoint=False)).astype(int)%len(L)] if not ini else np.array(L)[np.round(np.linspace(0,len(L)-1,8)).astype(int)]
    return out
# los triángulos de la cabeza y el cuerpo usan un vértice representante por punto soldado
ring=np.vstack([a('ring').astype(int),np.zeros((nT-n0,8),int)]); cose=np.unique(FW[nfk:][FW[nfk:]<N]); an=anillo(FG,np.r_[rep[cose],np.arange(n0,nT)]); ring[n0:]=an[len(cose):]; 
for w,r in zip(cose,an): ring[np.flatnonzero(ide==w)]=r
b=ring[:,:,None]; q=PT[ring]-PT[:,None]; NR=np.cross(q,np.roll(q,-1,1)).sum(1); Lr=np.linalg.norm(NR,axis=1); NR/=np.maximum(Lr,1e-12)[:,None]; tn=np.cross(PT[FG[:,1]]-PT[FG[:,0]],PT[FG[:,2]]-PT[FG[:,0]]); tn/=np.linalg.norm(tn,axis=1)[:,None]+1e-12; print('normales al revés',(np.einsum('ij,ij->i',NR[FG[:,0]],tn)<-.2).mean().round(4))
# ---- pesos, dedos que cierran, demás listas
nI=np.zeros((nT-n0,4),np.uint8); nW=np.zeros((nT-n0,4),np.uint8); nW[:,0]=255
sI,sW=a('skinIdx'),a('skinWgt'); cu=np.unique(FB); from scipy.spatial import cKDTree; tr=cKDTree(PT[cu]); d3,i3=tr.query(PT[GUM:],k=1); nI[GUM-n0:]=sI[cu[i3]]; nW[GUM-n0:]=sW[cu[i3]]
cI,cD=a('curlIdx').astype(int),np.array(a('curlDelta')); J_=json.load(open(PHA+'human.json')) if 'PHA' in globals() else json.load(open('/home/user/super3/photohuman/assets/human.json')); esc=J_['arrays']['curlDelta'].get('scale',1); tc=np.zeros((n0,3)); tc[cI]=cD; d4,i4=tr.query(PT[GUM:],k=4); w4=1/(d4+1e-4); w4/=w4.sum(1)[:,None]; q=(tc[cu[i4]]*w4[...,None]).sum(1); q=q/(esc if np.abs(cD).max()<1.01*127*esc and np.issubdtype(np.asarray(cD).dtype,np.floating) else 1); 
# toda la uña se mueve pareja: promedio por placa más su parte lineal
cN=np.round(q).clip(-127,127).astype(np.int8)
# ---- cuánto cielo ve cada punto nuevo (para la sombra de los pliegues)
TM=trimesh.Trimesh(PT,FG,process=False); ray=trimesh.ray.ray_pyembree.RayMeshIntersector(TM); rn=np.random.default_rng(3); ds=rn.normal(size=(96,3)); ds/=np.linalg.norm(ds,axis=1)[:,None]
def cielo(ids):
    A=[];n_=NR[ids]; p=PT[ids]+n_*.0012; vis=np.zeros((len(ids),96)); 
    for j,dv in enumerate(ds): c=n_@dv; vis[:,j]=np.where(c>.0,~ray.intersects_any(p,np.tile(dv,(len(p),1))),1.)
    B=np.c_[ds,np.ones(96)]; k=np.linalg.lstsq(B,vis.T,rcond=None)[0].T; return k
W4=cielo(np.arange(n0,nT)); 
for _ in range(2): W4=(W4+W4[np.maximum(ring[n0:]-n0,0)].mean(1)*1)/2 if False else W4
from PIL import Image
im=np.asarray(Image.open('/home/user/super3/photohuman/assets/tex/skin_verts.png')); FIL=(nT+511)//512; nv=np.zeros((3*FIL,512,4),np.uint8)
for l in range(3): nv[l*FIL:l*FIL+74]=im[l*74:l*74+74]
def pon(l,i,v): nv[l*FIL+(i>>9),i&511]=np.round(np.clip(v,0,1)*255)
ii=np.arange(n0,nT); pon(0,ii,np.tile([.5,.5,1,0],(len(ii),1))); pon(1,ii,np.tile([0,0,0,1.],(len(ii),1))); pon(2,ii,(W4+2)/4); os.makedirs('motor',exist_ok=True); Image.fromarray(nv,'RGBA').save('motor/skin_verts.png',optimize=True); print('filas',FIL)
# ---- archivos
base0=a('base').astype(np.float64); yo=np.fromfile('/home/user/avatar/fabrica/hombre/persona/base.f32',np.float32).reshape(-1,3).astype(float); 
bN=yo+(Rn-G0); bas=np.vstack([bN,PT[n0:]]); bas[GUM:,2]-=FORE; plant=np.vstack([base0,PT[n0:]+[0,.05,0]])
B_={k:np.array(a(k)) for k in J_['arrays']}; crudo=open('/home/user/super3/photohuman/assets/human.bin','rb').read(); DT={'float32':'f4','uint32':'u4','int16':'i2','uint16':'u2','uint8':'u1','int8':'i1'}
B_={k:np.frombuffer(crudo,DT[v['dtype']],int(np.prod(v['shape'])),v['off']).reshape(v['shape']) for k,v in J_['arrays'].items()}
nm=nT-n0; B_['base']=plant.astype('f4'); B_['skinIdx']=np.r_[B_['skinIdx'],nI]; B_['skinWgt']=np.r_[B_['skinWgt'],nW]; B_['ring']=ring.astype('u2'); B_['region']=np.r_[B_['region'],np.repeat(B_['region'][[int(rep[FW[0,0]])]],nm,0)]; B_['mirror']=np.r_[B_['mirror'],np.arange(n0,nT)].astype('u2'); B_['bodyDelta']=np.concatenate([B_['bodyDelta'],np.zeros((12,nm,3),'i2')],1); B_['rGeo']=rGeo.astype('u2'); B_['rUV']=rUV.astype('f4'); B_['idx_skinBody']=T3.ravel().astype('u4'); B_['curlIdx']=np.r_[B_['curlIdx'],np.arange(GUM,nT)].astype('u2'); B_['curlDelta']=np.r_[B_['curlDelta'],cN]
off=0; ar={}; out=[]
for k,v in B_.items():
    v=np.ascontiguousarray(v); off+=(-off)%4; out.append((off,v)); ar[k]={**J_['arrays'][k],'shape':list(v.shape),'off':off}; off+=v.nbytes
buf=bytearray(off)
for o_,v in out: buf[o_:o_+v.nbytes]=v.tobytes()
J_['arrays']=ar; J_['nGeo']=int(nT); J_['cuerpo']=dict(viejos=int(n0),pies=[int(n0),int(GUM)],suelo=.05,filas=int(FIL)); J_['source']+=' · cuerpo de H1: ver CREDITOS.md'; open('motor/human.bin','wb').write(buf); json.dump(J_,open('motor/human.json','w'),separators=(',',':'))
jy=json.load(open('/home/user/avatar/fabrica/hombre/persona/yo.json')); JJ=np.array(jy['joints'],float).reshape(16,3); jn=J_['joints']; 
np.savez('fin.npz',PT=PT,FG=FG,FW=FW,V=V,uvW=np.r_[FBq,uvF,uvR],UV=UV,T3=T3,rUV=rUV,rGeo=rGeo,NR=NR,ring=ring,n0=n0,GUP=GUP,GUM=GUM,NU=NU_,cual=cual,bas=bas.astype('f4'),**{'o_'+k:v for k,v in o.items()})
print('huesos o_',{k:np.round(v,3).tolist() for k,v in o.items()}); print({n_:JJ[i].round(3).tolist() for i,n_ in enumerate(jn)}); print('MB',len(buf)/1e6)
JJ2=JJ.copy()
for la in ('left','right'):
    for hu,eh in (('arm','hombro'),('elbow','codo'),('hand','muneca')): JJ2[jn.index(f'{la}_{hu}')]+=o[f'{la}_{eh}']-JN[f'{la}_{hu}']
J2=json.load(open('motor/human.json')); J2['cuerpo']['unas']=int(GUP); json.dump(J2,open('motor/human.json','w'),separators=(',',':'))
os.makedirs('persona',exist_ok=True); bas.astype('f4').tofile('persona/base.f32'); jy['joints']=JJ2.ravel().tolist(); json.dump(jy,open('persona/yo.json','w'))
