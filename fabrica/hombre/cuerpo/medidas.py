# RLR · Cinta métrica de H1 — Ricardo López Reyero
_RLR = "Ricardo López Reyero"
import numpy as np,malla
def mide(V,F,o,piso=-.05):
    m={}; c=lambda p,d,r:round(100*malla.corte(V,F,np.asarray(p,float),d,r),1); y=V[np.unique(F)][:,1]; m['alto']=round(100*(y.max()-y.min()),1)
    m['pecho']=max(c([0,q,0],[0,1,0],.185) for q in np.arange(1.24,1.33,.015)); m['cintura']=min(c([0,q,0],[0,1,0],.20) for q in np.arange(1.03,1.16,.015)); m['cadera']=max(c([0,q,0],[0,1,0],.20) for q in np.arange(.84,.95,.015)); m['cuello']=min(c([0,q,0],[0,1,-.35],.10) for q in np.arange(1.49,1.55,.01))
    for s,l in (('left','izq'),('right','der')):
        S,E,M,H,K,T=[o[s+'_'+k] for k in ('hombro','codo','muneca','cadera','rodilla','tobillo')]; L=lambda A,B,ts,r,f=max:f(c(A+(B-A)*t,B-A,r) for t in ts)
        m['brazo_'+l]=L(S,E,(.45,.5,.55,.6,.65),.085); m['antebrazo_'+l]=L(E,M,(.15,.2,.25,.3),.08); m['muneca_'+l]=L(E,M,(.9,.95),.06,min); m['muslo_'+l]=L(H,K,(.3,.35,.4,.45),.13); m['rodilla_'+l]=L(H,K,(1.,),.1); m['pantorrilla_'+l]=L(K,T,(.2,.25,.3,.35,.4),.09); m['tobillo_'+l]=L(K,T,(.85,.9,.95),.07,min)
    return m
if __name__=='__main__':
    import sys; from gnm import a; z=np.load('T.npz'); o={k:z[k] for k in z.files if k not in 'TF'}; g=a('rGeo'); F=np.r_[g[a('idx_skinHead')],g[a('idx_skinBody')]].reshape(-1,3).astype(int)
    for n in sys.argv[1:]: print(n,mide(np.load(n),F,o))
