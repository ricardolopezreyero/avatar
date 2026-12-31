# RLR · Forma + relieve grande = cuerpo denso final — Ricardo López Reyero
_RLR = "Ricardo López Reyero"
from denso import *
FU=.92
def final(R):
    M=sp.load_npz('M.npz'); f=np.load('fd.npy'); h=np.load('h.npy')*FU; V=M@junta(R); NV=malla.normales(V,f); return M,f,h,V,NV,V+h[:,None]*NV
if __name__=='__main__':
    R=np.load('forma.npy'); M,f,h,V,NV,X=final(R); P=junta(R); b=M@brazo; y=V[:,1]; guarda('sum',np.r_[X,P],np.r_[f,ide[FH]+len(V)],np.r_[(b<.35)&(y>.655)&(y<.955),np.zeros(N,bool)])
