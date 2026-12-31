#!/bin/bash
# RLR · junta.sh SALIDA CARPETA…   todas las personas en una sola carpeta (con ligas) y sus paquetes — Ricardo López Reyero
S=$1; shift; PY=/opt/prueba/serie_h/v/bin/python; rm -rf $S; mkdir -p $S/mini; for f in /opt/prueba/serie_h/junto2/*; do case $f in */mini|*/lejos.*|*/gente.json) ;; *) ln -s $f $S/;; esac; done; ln -s /opt/prueba/serie_h/junto2/mini/* $S/mini/
for d in $*; do for f in $d/cuerpo*_[bcd].*glb; do [ -e "$f" ] && ln -sf $f $S/; done; for j in $d/[vh][0-9]*.json; do b=${j%.json}; ln -s $b.json $b.glb $b.ligera.glb $b.npz $S/; done; [ -d $d/../mini ] && ln -sf $d/../mini/*.webp $S/mini/; done
$PY - $S <<'P'
import json,glob,sys
N=dict(negro='negro',azabache='negro',cafe='castaño',chocolate='castaño',castano='castaño',avellana='castaño',cobrizo='rojo',pelirrojo='rojo',caoba='rojo',miel='rubio',rubio='rubio',platino='rubio',mechas='mechas'); s={}
for f in glob.glob('/opt/avatar/serie/fichas/5.*.json'): j=json.load(open(f)); s['v5'+j['version'][2:]]=dict(cabello=N.get(j['pelo'].get('nombre'),'castaño'),largo='largo')
for f in glob.glob('/opt/prueba/serie_h/f/H*.json'): j=json.load(open(f)); s[j['version'].lower()]=dict(cabello=N.get(j['peinado'].get('color'),'castaño'),largo='corto')
s.update({'h1':dict(cabello='castaño',largo='corto'),'v61':dict(cabello='castaño',largo='largo')}); s.update({f'v5{i}':dict(cabello='castaño',largo='largo') for i in range(1,7) if f'v5{i}' not in s}); json.dump(s,open(sys.argv[1]+'/senas.json','w'),ensure_ascii=False); print(len(s),'señas')
P
$PY /opt/prueba/serie_m/av/fabrica/web/isla.py junta $S /opt/prueba/serie_h/isla
