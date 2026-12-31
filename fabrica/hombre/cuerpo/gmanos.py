# RLR · Pieza del cuerpo de H1 (ver LEEME.md) — Ricardo López Reyero
_RLR = "Ricardo López Reyero"
import json,subprocess
M={'m90':[90,.263,.768,.070,.262,4],'m30':[30,.263,.768,.070,.262,4],'m150':[150,.263,.768,.070,.262,4],'m210':[210,.263,.768,.070,.262,4],'m270':[270,.263,.768,.070,.262,4],'m330':[330,.263,.768,.070,.262,4]}
P={'f0':[8,.145,.045,.025,.30,40],'f90':[90,.145,.045,.025,.30,6],'f45':[50,.145,.045,.025,.30,25],'f270':[270,.145,.045,.025,.30,6],'f180':[185,.145,.045,.025,.30,10],'f320':[320,.145,.045,.025,.30,25],'fs':[4,.145,.02,.025,.34,-78]}
json.dump({**M,**P},open('vis2.json','w'))
for n,D in (('d_mano',M),('d_pie',P)):
    L=list(D.items())
    for i in range(0,len(L),4):
        g=L[i:i+4]; subprocess.run(['node','gris.cjs','guia2/x.png','1024','1280' if n=='d_mano' else '1024',json.dumps([v for _,v in g]),n],check=True)
        for j,(k,_) in enumerate(g): subprocess.run(['ffmpeg','-y','-loglevel','error','-i','guia2/x.png','-vf',f'crop=1024:{1280 if n=="d_mano" else 1024}:{1024*j}:0',f'guia2/{k}.png'],check=True)
