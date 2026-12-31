#!/bin/bash
# RLR · Una mujer de la serie, de su retrato ya hecho 3D a sus archivos para la isla — Ricardo López Reyero
# una.sh CARPETA M2      usa CARPETA/{p,f,datos,isla}; deja CARPETA/sal/v62.glb, v62.ligera.glb, v62.json y v62.npz.  AV: el código; SM: lo que no cambia (base/, isla/, molde, exportadas de Unreal)
D=$1; M=$2; v=v6${M#M}; AV=${AV:-/opt/prueba/serie_m/av}; PY=${PY:-/opt/prueba/serie_h/v/bin/python}; B=${B:-/opt/prueba/serie_h/base}; U=${U:-/opt/avatar/serie/fabrica/unreal/nueva/sal}; MO=${MO:-/opt/avatar/serie/molde}; I=${I:-/opt/prueba/serie_h/isla}
export NUMBA_CACHE_DIR=${NUMBA_CACHE_DIR:-/dev/shm/nb} NUMBA_NUM_THREADS=3 PHOTOHUMAN=${PHOTOHUMAN:-/opt/prueba/photohuman} OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2; t=$SECONDS; [ -s $D/sal/$v.json ] && exit 0
W=$D/w/$M; rm -rf $W; mkdir -p $W/s $D/sal; cd $W; ln -sf $B/face_landmarker.task .; F=$D/f/$M.json; K=$(grep -oP '"retrato": "\K\d+' $F); BA=$(grep -oP '"madre": "\K[\d.]+' $F); set -e
[ -s $D/p/$K/limpia2.jpg ] || $PY $AV/fabrica/mujer/limpia.py $D/p/$K
$PY $AV/fabrica/mujer/mueve.py $U/$BA $D/p/$K $F $B/barba.png s; a=$((SECONDS-t))
$PY $AV/fabrica/web/clona.py $F s $MO $D/datos/$v; b=$((SECONDS-t))
$PY $AV/fabrica/web/isla.py $M $D/datos $I $D/sal
cd $D; rm -rf $W $D/datos/$v; echo "$M LISTA en $((SECONDS-t)) s (cara $a, pelo y cuerpo $((b-a)), isla $((SECONDS-t-b)))"
