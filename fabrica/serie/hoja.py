# RLR · Junta en una hoja las fotos de una carpeta, para revisarlas a ojo — Ricardo López Reyero
"""python3 hoja.py CARPETA SALIDA.jpg COLUMNAS ANCHO ALTO [desde hasta]"""
import sys,glob,os,re; from PIL import Image,ImageDraw
D,sal,n,w,h=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); L=sorted(glob.glob(D+'/*.webp'),key=lambda f:int(re.sub(r'\D','',os.path.basename(f)))); a,b=(int(x) for x in (sys.argv[6:8] or (0,999))); L=L[a:b]
o=Image.new('RGB',(n*w,-(-len(L)//n)*h),(96,120,130)); d=ImageDraw.Draw(o)
for i,f in enumerate(L): x=Image.open(f).convert('RGBA').resize((w,h)); o.paste(x,(i%n*w,i//n*h),x); d.text((i%n*w+4,i//n*h+4),os.path.basename(f)[:-5],fill='white')
o.save(sal,quality=88)
