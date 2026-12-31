# RLR · Hombre atlético a partir de las formas libres (CC0) de MakeHuman — Ricardo López Reyero
import gzip,numpy as np,sys,json,os
_RLR="Ricardo López Reyero"; T='mpfb/mpfb2-master/src/mpfb/data/'
def base():
    V=[];F=[];G={};g=None
    for l in open(T+'3dobjs/base.obj'):
        q=l.split()
        if not q: continue
        if q[0]=='v': V.append([float(x) for x in q[1:4]])
        elif q[0]=='g': g=q[1]; G.setdefault(g,[])
        elif q[0]=='f': G[g].append([int(x.split('/')[0])-1 for x in q[1:]])
    return np.array(V),G
def blanco(n):
    I=[];D=[]
    for l in gzip.open(T+'targets/'+n+'.target.gz','rt'):
        q=l.split()
        if len(q)==4 and q[0][0]!='#': I.append(int(q[0])); D.append([float(x) for x in q[1:]])
    return np.array(I,int),np.array(D).reshape(-1,3)
def arma(L):
    V,G=base()
    for n,w in L:
        I,D=blanco(n); V[I]+=D*w
    F=[]
    for f in G['body']: F+= [[f[0],f[1],f[2]]]+([[f[0],f[2],f[3]]] if len(f)==4 else [])
    return V*.1,np.array(F),G
if __name__=='__main__':
    V,F,G=arma([]); print(V.shape,F.shape,list(G)[:12],V[np.unique(F)].min(0),V[np.unique(F)].max(0))
