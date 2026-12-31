# RLR · Ajusta la ropa al cuerpo nuevo: short a la cadera, pantalón que sigue la pierna, playera y camisa del largo correcto — Ricardo López Reyero
_RLR = "Ricardo López Reyero"
# python3 ropa.py CARPETA_PHOTOHUMAN SALIDA(garments)
import json,sys,os; import numpy as np,trimesh
PH,SAL=sys.argv[1:3]; BAJA,PEGA=.092,.50
T={'float32':'f4','uint32':'u4','int16':'i2','uint16':'u2','uint8':'u1','int8':'i1'}
def abre(j,b): return {k:np.frombuffer(b,T[v['dtype']],int(np.prod(v['shape'])),v['off']).reshape(v['shape']).copy() for k,v in j['arrays'].items()}
H=json.load(open(PH+'/assets/human.json')); h=abre(H,open(PH+'/assets/human.bin','rb').read()); fig=H['bodySliders'].index('figure'); B=h['base'].astype(float)+h['bodyDelta'][fig]*H['arrays']['bodyDelta']['scale']
F=h['rGeo'][h['idx_skinBody']].reshape(-1,3).astype(int); I,W=h['skinIdx'],h['skinWgt'].astype(float); br=(W*((I>8)&(I<12)|(I>12))).sum(1)>90; F=F[~br[F].any(1)]; F=F[(B[F][:,:,1]<1.3).all(1)]; m=trimesh.Trimesh(B,F,process=False); ry=trimesh.ray.ray_pyembree.RayMeshIntersector(m)
s=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
G=json.load(open(PH+'/assets/garments/index.json')); J=json.load(open(SAL+'/index.json'))
def int16(X): e=np.abs(X).max()/32767; return np.round(X/e).astype('i2'),float(e)
def guarda(n,g,raw,A):
    buf=bytearray(raw)
    for k,v in A.items(): v_=np.ascontiguousarray(v).tobytes(); o=g['arrays'][k]['off']; buf[o:o+len(v_)]=v_
    open(f'{SAL}/{n}.bin','wb').write(buf); J[n]=g
# ---- short
g=G['shorts']; raw=open(PH+'/assets/garments/shorts.bin','rb').read(); A=abre(g,raw); ar=g['arrays']; c=np.array(g['centre']); P=A['pos']*ar['pos']['scale']+c; Pf=A['posF']*ar['posF']['scale']+c
q,d,ti=trimesh.proximity.closest_point(m,P); off=P-q; y=P[:,1]; print('short: cintura',y.max().round(3),'orilla',y.min().round(3),'holgura mm',(1e3*np.percentile(d,[5,50,95])).round(1))
k=np.minimum(1,(.006+PEGA*np.maximum(d-.006,0))/np.maximum(d,1e-6)); P1=q+off*k[:,None]
# bajar la cintura: mismo ángulo alrededor del cuerpo, a otra altura, con la misma holgura
cz=lambda yy:np.interp(yy,np.linspace(.8,1.25,46),[ (lambda t:(t.min()+t.max())/2 if len(t) else 0)(B[np.unique(F)][abs(B[np.unique(F)][:,1]-v)<.01][:,2]) for v in np.linspace(.8,1.25,46)])
def radio(an,yy):
    o=np.c_[np.zeros(len(yy)),yy,cz(yy)]; dv=np.c_[np.sin(an),np.zeros(len(yy)),np.cos(an)]; t,r,loc=ry.intersects_id(o+dv*.6,-dv,multiple_hits=False,return_locations=True); R=np.full(len(yy),np.nan); R[r]=np.linalg.norm(loc-o[r],axis=1); return R
y1=P1[:,1]; ymax=y1.max(); y2=y1-BAJA*s(.80,ymax-.02,y1); an=np.arctan2(P1[:,0],P1[:,2]-cz(y1)); r=np.hypot(P1[:,0],P1[:,2]-cz(y1)); r1,r2=radio(an,y1),radio(an,y2); r1=np.where(np.isnan(r1),r,r1); r2=np.where(np.isnan(r2),r1,r2); w=s(.84,.90,y1); rn=r+(r2-r1)*w; P2=np.c_[np.sin(an)*rn,y2,cz(y2)+np.cos(an)*rn]; w0=s(.80,.90,y1)[:,None]; P2[:,[0,2]]=P1[:,[0,2]]*(1-w0)+P2[:,[0,2]]*w0
R=A['ring'].astype(int); 
for _ in range(3): D=P2-P; D=(D+D[R].mean(1))/2; P2=P+D
q,d,ti=trimesh.proximity.closest_point(m,P2); bc=trimesh.triangles.points_to_barycentric(B[F[ti]],q); bc=np.clip(np.nan_to_num(bc,nan=1/3),0,1); bc/=bc.sum(1)[:,None]; bi=np.c_[F[ti],F[ti][:,0]]; bw=np.c_[np.round(bc*65535),np.zeros(len(bc))]; fn=m.face_normals[ti]; gap=np.maximum(np.einsum('ij,ij->i',P2-q,fn),.0015); print('después: cintura',P2[:,1].max().round(3),'holgura',(1e3*np.percentile(gap,[5,50,95])).round(1))
Pf2=Pf+(P2-P); A['pos'],e1=int16(P2-c); A['posF'],e2=int16(Pf2-c); A['gap'],e3=int16(gap); A['bindIdx']=bi.astype('u2'); A['bindWgt']=bw.astype('u2')
ang=np.arctan2(P2[:,0],P2[:,2]); top=P2[:,1].max()-.022; bot=P2[:,1].min()+.045; hid=np.zeros(len(B),bool); us=np.unique(F); hid[us]=(B[us][:,1]<top)&(B[us][:,1]>bot); bits=np.zeros(ar['hidden']['shape'][0],np.uint8); ix=np.flatnonzero(hid); np.bitwise_or.at(bits,ix>>3,(1<<(ix&7)).astype(np.uint8)); A['hidden']=bits
ar['pos']['scale'],ar['posF']['scale'],ar['gap']['scale']=e1,e2,e3; guarda('shorts',g,raw,A)
# ---- pantalones: siguen muslo, rodilla y pantorrilla
for n,pg in (('jeans',.42),('chinos',.46)):
    g=G[n]; ar=g['arrays']; raw=open(f'{PH}/assets/garments/{n}.bin','rb').read(); A=abre(g,raw); c=np.array(g['centre']); P=A['pos']*ar['pos']['scale']+c; q,d,ti=trimesh.proximity.closest_point(m,P); y=P[:,1]; piso=.007+.017*s(.17,.07,y); k=np.minimum(1,(piso+pg*np.maximum(d-piso,0))/np.maximum(d,1e-6)); k=k*s(1.0,.88,y)+1-s(1.0,.88,y); P2=q+(P-q)*k[:,None]; R=A['ring'].astype(int)
    D=P2-P
    for _ in range(8): D=(D+D[R].mean(1))/2
    print(n,'holgura mm antes',(1e3*np.percentile(d,[50,95])).round(1),'movió',(1e3*np.linalg.norm(D,axis=1).max()).round(1)); A['pos'],e1=int16(P+D-c)
    if 'posF' in ar: A['posF'],e2=int16(A['posF']*ar['posF']['scale']+D); ar['posF']['scale']=e2
    A['gap'],e3=int16(np.maximum(A['gap']*ar['gap']['scale']*np.maximum(k,.3),.0015)); ar['pos']['scale'],ar['gap']['scale']=e1,e3
    # la bastilla va con la espinilla, no con el pie
    bj=np.flatnonzero((P+D)[:,1]<.17); Fp=F[(B[F][:,:,1]>.135).all(1)&(B[F][:,:,1]<.3).all(1)]; mp=trimesh.Trimesh(B,Fp,process=False); q2,_,t2=trimesh.proximity.closest_point(mp,(P+D)[bj]); b2=np.clip(np.nan_to_num(trimesh.triangles.points_to_barycentric(B[Fp[t2]],q2),nan=1/3),0,1); b2/=b2.sum(1)[:,None]; A['bindIdx'][bj]=np.c_[Fp[t2],Fp[t2][:,0]]; A['bindWgt'][bj]=np.c_[np.round(b2*65535),np.zeros(len(bj))]; A['gap'][bj]=0; guarda(n,g,raw,A)
# ---- de arriba: 5 a 6 cm más de largo; el cuerpo nuevo tiene el torso más alto que el molde
for n,la in (('tee',.055),('shirt',.06),('singlet',.05),('hoodie',.03)):
    g=G[n]; ar=g['arrays']; raw=open(f'{PH}/assets/garments/{n}.bin','rb').read(); A=abre(g,raw); c=np.array(g['centre']); P=A['pos']*ar['pos']['scale']+c; bra=(A['skinWgt'].astype(float)*((A['skinIdx']>8)&(A['skinIdx']<12)|(A['skinIdx']>12))).sum(1)/255; w=(1-s(.1,.5,bra)); D=np.zeros_like(P); D[:,1]=-la*w*np.clip((1.18-P[:,1])/(1.18-g['hem']),0,1)**1.3; R=A['ring'].astype(int)
    for _ in range(4): D=(D+D[R].mean(1))/2
    A['pos'],e1=int16(P+D-c); ar['pos']['scale']=e1
    if 'posF' in ar: A['posF'],e2=int16(A['posF']*ar['posF']['scale']+D); ar['posF']['scale']=e2
    g['hem']-=la; guarda(n,g,raw,A)
json.dump(J,open(SAL+'/index.json','w'),separators=(',',':'))
