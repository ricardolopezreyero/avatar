# RLR · pone las tres fotos de 7.1 en una sola imagen, con la misma cara al mismo tamaño, y su letrero — Ricardo López Reyero
from PIL import Image, ImageDraw, ImageFont
_RLR='Ricardo López Reyero'; W,H,G,U=900,960,24,290
F='/usr/share/fonts/truetype/'; import glob
def f(n,b=0):
    c=[x for x in glob.glob(F+'**/*.ttf',recursive=True) if x.endswith('LiberationSans-Bold.ttf' if b else 'LiberationSans-Regular.ttf')] or [x for x in glob.glob(F+'**/*.ttf',recursive=True) if x.endswith('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf')]
    return ImageFont.truetype(c[0],n)
P=[('u',(1748,884),(2094,884),1470,'1 · Unreal Engine 5.8','≈ 260 MB',['Ya armada, lista para usarse. Medido en otra mujer','hecha igual; su archivo de trabajo pesa 80 MB.']),
   ('t00',(756,976),(1179,976),1629,'2 · Three.js, página de cerca','24 MB',['Todo lo que baja la página:','ella, su ropa, sus luces y el programa.']),
   ('i_cara',(733,1291),(1089,1288),1836,'3 · Isla (Three.js), de cerca','1.6 MB',['Sólo ella. Así caben cientos de personas','a la vez en el navegador.'])]
o=Image.new('RGB',(W*3+G*4,H+G*2+290),(20,21,25)); d=ImageDraw.Draw(o)
for k,(n,a,b,ch,t,p,s) in enumerate(P):
    i=Image.open(n+'.jpg').convert('RGB'); cx,cy=(a[0]+b[0])/2,(a[1]+b[1])/2; e=U/((b[0]-a[0])*(ch-cy))**.5; w,h=W/e,H/e; x,y=cx-w/2,cy-500/e
    print(n,round(e,3),[round(v) for v in (x,y,x+w,y+h)],i.size); c=i.crop(tuple(round(v) for v in (x,y,x+w,y+h))).resize((W,H),Image.LANCZOS); c.save(['1-unreal','2-pagina-de-cerca','3-isla'][k]+'.jpg',quality=95)
    X=G+k*(W+G); o.paste(c,(X,G)); Y=G+H+26; d.text((X+6,Y),t,font=f(42,1),fill=(240,240,242)); d.text((X+6,Y+54),p,font=f(92,1),fill=(246,196,120))
    for j,l in enumerate(s): d.text((X+6,Y+168+j*40),l,font=f(31),fill=(176,180,190))
o.save('V7-1-comparacion.jpg',quality=94); print(o.size)
