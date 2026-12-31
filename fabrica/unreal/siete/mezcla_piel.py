# RLR · V7.1 en Unreal, paso 4: su piel sobre la de Unreal — Ricardo López Reyero
import numpy as np, sys; from PIL import Image; from scipy.ndimage import gaussian_filter as g
_RLR="Ricardo López Reyero"
E=np.asarray(Image.open('/tmp/epic_Basecolor.png').convert('RGB'),float)/255; H=np.asarray(Image.open('/dev/shm/v7/mv/ue1/cara_piel.png').convert('RGB'),float)/255; lin=lambda c:c**2.2; E,H=lin(E),lin(H); L=2048; yy,xx=np.mgrid[0:L,0:L]*(1932/2048)
el=lambda x,y,a,b,s=.25: np.clip((1-np.hypot((xx-x)/a,(yy-y)/b))/s,0,1); sv=lambda x:x*x*(3-2*x)
cach=(np.hypot(xx-560,yy-1050)<60)|(np.hypot(xx-1370,yy-1050)<60)|(np.hypot(xx-960,yy-420)<70); ga=np.median(E[cach],0)/np.median(H[cach],0); print('ajuste',ga.round(3)); H=H*ga
ojos=np.maximum(el(715,700,190,82,.45),el(1217,700,190,82,.45)); osc=g((H.mean(2)<.035).astype(float),5); osc=np.clip(osc*2.2,0,1); cejas=np.maximum(el(740,590,175,60,.35),el(1190,590,175,60,.35)); osc=osc*(1-cejas)
cara=sv(el(966,830,560,640,.35)); w=cara*.80; labio=el(966,1132,205,110,.2); w=np.maximum(w,labio*.72); w=np.maximum(w*(1-sv(ojos)*(1-cejas)),cejas*.95); w=w*(1-osc)
# lunares y manchas chicas de Unreal: fuera
S=np.dstack([g(E[...,k],9) for k in range(3)]); d=np.clip((S.mean(2)-E.mean(2))/S.mean(2)*6-.5,0,1)[...,None]*(1-np.maximum(np.maximum(ojos,labio),el(966,965,190,70,.3)))[...,None]; E=E*(1-d)+S*d
O=E*(1-w[...,None])+H*w[...,None]; Image.fromarray(((O.clip(0,1)**(1/2.2))*255).round().astype('u1')).save('/tmp/T_Siete_Piel.png'); Image.fromarray(((O.clip(0,1)**(1/2.2))*255).astype('u1')).resize((900,900)).save('sal/mez.jpg')
