# RLR · Pieza del cuerpo de H1 (ver LEEME.md) — Ricardo López Reyero
_RLR = "Ricardo López Reyero"
import numpy as np,sys; from comun_g import guarda,box; import mh,malla
A='macrodetails/'; Y='male-young-'
def mezcla(m,w,ideal,extra=()):  # m músculo 0.5..1, w peso 0 (mín) .. .5 (medio)
    L=[(A+'caucasian-male-young',1)]; M=[('averagemuscle',2-2*m),('maxmuscle',2*m-1)]; W=[('minweight',1-2*w),('averageweight',2*w)]
    for a,x in M:
        for b,y in W:
            if x*y>0: L+=[(A+f'universal-{Y}{a}-{b}',x*y),(A+f'proportions/{Y}{a}-{b}-idealproportions',x*y*ideal)]
    return L+list(extra)
def quads(G): return np.array([f if len(f)==4 else f+[f[2]] for f in G['body']])
if __name__=='__main__':
  P={'t1':mezcla(1,.2,1,[('pelvis/bulge-decr',.5),('stomach/stomach-tone-incr',1)]),'t2':mezcla(1,.5,1,[('pelvis/bulge-decr',.5),('stomach/stomach-tone-incr',1),('torso/torso-muscle-pectoral-incr',.6),('torso/torso-muscle-dorsi-incr',.5),*[(f'legs/{s}-lowerleg-muscle-incr',.8) for s in 'lr'],*[(f'arms/{s}-upperarm-shoulder-muscle-incr',.5) for s in 'lr']])}
  for n,L in P.items():
    V,F,G=mh.arma(L); Q=quads(G); u=np.unique(Q); V-=[0,V[u][:,1].min(),0]; b=np.zeros(len(V)); b[u]=box(V[u]); M,Q2=malla.catmull(Q,len(V)); V2=M@V; b2=(M@b)>.5; F2=malla.tri(Q2); guarda(n,V2,F2,b2)
