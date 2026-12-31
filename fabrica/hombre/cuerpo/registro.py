# RLR · La malla de H1 toma la forma del atleta: mide, acomoda la postura y ajusta — Ricardo López Reyero
import numpy as np,json,sys,scipy.sparse as sp; from scipy.sparse.linalg import splu; from scipy.spatial import cKDTree
import mh,malla; from esc1 import mezcla,quads; from gnm import a,mj; from comun_g import guarda
_RLR="Ricardo López Reyero"; PISO=-.050; suave=lambda e0,e1,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x)-e0)/(e1-e0),0,1))
G0=np.fromfile('rest.f32','f4').reshape(-1,3).astype(float); J=np.array(json.load(open('saca.json'))['j']).reshape(-1,3); JN={n:J[i] for i,n in enumerate(mj['joints'])}
geo=a('rGeo'); FH=geo[a('idx_skinHead')].reshape(-1,3).astype(int); FB=geo[a('idx_skinBody')].reshape(-1,3).astype(int); Hv=np.unique(FH); Bv=np.unique(FB)
def rot(u,v):
    u=u/np.linalg.norm(u); v=v/np.linalg.norm(v); c=u@v; w=np.cross(u,v); K=np.array([[0,-w[2],w[1]],[w[2],0,-w[0]],[-w[1],w[0],0]]); return np.eye(3)+K+K@K/(1+c)
def atleta(receta,s=None):
    """El cuerpo CC0 ya subdividido, a escala, parado como H1. Devuelve vértices, cuadros, y sus coyunturas."""
    V,F,G=mh.arma(receta); Q=quads(G); u=np.unique(Q); V-=[0,V[u][:,1].min(),0]; j=lambda n:V[np.unique(np.array(G['joint-'+n]).ravel())].mean(0)
    W=json.load(open(mh.T+'rigs/standard/weights.default.json'))['weights']; n=len(V)
    def peso(*k):
        w=np.zeros(n)
        for b,L in W.items():
            if any(b.startswith(q[:-2]) and b.endswith(q[-2:]) for q in k):
                for i,x in L: w[i]+=x
        return w
    tot=np.zeros(n)
    for L in W.values():
        for i,x in L: tot[i]+=x
    P={}; 
    for l in 'LR': P['cla'+l]=peso('clavicle.'+l,'shoulder01.'+l); P['bra'+l]=peso('upperarm.'+l); P['ant'+l]=peso('lowerarm.'+l); P['man'+l]=peso('wrist.'+l,'finger.'+l,'metacarpal.'+l); P['mus'+l]=peso('upperleg.'+l); P['pie'+l]=peso('lowerleg.'+l); P['pta'+l]=peso('foot.'+l,'toe.'+l)
    P={k:v/np.maximum(tot,1e-6) for k,v in P.items()}; X=V.copy(); out={}
    for l,p,sg in (('L','l',1),('R','r',-1)):
        S,E,M,D=j(p+'-shoulder'),j(p+'-elbow'),j(p+'-hand'),j(p+'-finger-3-1'); C=j(p+'-clavicle'); side='left' if sg>0 else 'right'; gs,ge,gh=JN[side+'_arm'],JN[side+'_elbow'],JN[side+'_hand']
        A0=np.eye(3); th=np.radians(-9*sg); A0=np.array([[np.cos(th),-np.sin(th),0],[np.sin(th),np.cos(th),0],[0,0,1]]); T={}
        T['cla']=(A0,C-A0@C); S1=A0@S+T['cla'][1]; ub=np.array([sg*.17,-1,-.03]); A1=rot(E-S,ub); 
        # giro del brazo sobre sí mismo para que el codo mire atrás y la palma al muslo
        T['bra']=(A1,S1-A1@S); E1=A1@E+T['bra'][1]; ua=np.array([sg*.075,-1,.235]); A2=rot(A1@(M-E),ua)@A1; T['ant']=(A2,E1-A2@E); M1=A2@M+T['ant'][1]; A3=rot(A2@(D-M),np.array([sg*.03,-1,.20]))@A2; T['man']=(A3,M1-A3@M)
        H,K,T0=j(p+'-upper-leg'),j(p+'-knee'),j(p+'-ankle'); B1=rot(K-H,np.array([sg*.020,-.44,.000])); T['mus']=(B1,H-B1@H); K1=B1@K+T['mus'][1]; B2=rot(B1@(T0-K),np.array([sg*.014,-.44,-.022]))@B1; T['pie']=(B2,K1-B2@K); T1=B2@T0+T['pie'][1]; yy=np.radians(-sg*4); Rf=np.array([[np.cos(yy),0,np.sin(yy)],[0,1,0],[-np.sin(yy),0,np.cos(yy)]]); T['pta']=(Rf,T1-Rf@T0)
        for k,(A,t) in T.items(): X+=P[k+l][:,None]*(V@A.T+t-V)
        out.update({side+'_'+k:v for k,v in dict(hombro=S1,codo=E1,muneca=M1,cadera=H,rodilla=K1,tobillo=T1).items()})
    M,Q2=malla.catmull(Q,n); X=M@X; F2=malla.tri(Q2); u=np.unique(F2); y0=X[u][:,1].min(); X[:,1]-=y0; out={k:v-[0,y0,0] for k,v in out.items()}
    f=X[u]; f=f[(abs(f[:,0])<.012)&(f[:,2]>0)&(f[:,1]>1.30)&(f[:,1]<1.56)]; f=f[np.argsort(f[:,1])]; return X,F2,Q2,out,f,M
if __name__=='__main__':
    X,F2,Q2,o,f,_=atleta(mezcla(1,.35,1,[('pelvis/bulge-decr',.4)])); print('perfil mh',f[::4][:,1:].round(3).tolist()); print({k:v.round(3).tolist() for k,v in o.items()})
    u=np.unique(F2); c=X[u]; m=abs(c[:,0])<.004; print('entrepierna mh',c[m][:,1][c[m][:,1]<1.0].min()); g=G0[Bv]; m=abs(g[:,0])<.004; print('entrepierna gnm',g[m][:,1].min())
    b=np.zeros(len(X),bool); y=X[:,1]; b[(y>.70)&(y<.98)&(abs(X[:,0])<.21)]=1; guarda('pose',X,F2,b)
