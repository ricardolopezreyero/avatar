#!/bin/bash
# RLR · Una persona de la versión 7, de su retrato ya hecho 3D a sus archivos para la isla — Ricardo López Reyero
# una.sh CARPETA 7.2 | H401      usa CARPETA/{p,f}; deja CARPETA/sal/v72.glb (o h401.glb), su ligera, su ficha y su figura de lejos. AV: este código; lo demás, lo que no cambia
D=$1; V=$2; AV=${AV:-/dev/shm/s7/av}; export SIETE=1 PY=${PY:-/opt/prueba/serie_h/v/bin/python} PHOTOHUMAN=${PHOTOHUMAN:-/opt/prueba/photohuman} NUMBA_CACHE_DIR=${NUMBA_CACHE_DIR:-/dev/shm/nb} NUMBA_NUM_THREADS=${HILOS:-2} OMP_NUM_THREADS=${HILOS:-2} OPENBLAS_NUM_THREADS=${HILOS:-2}; export AV I=${I:-/opt/prueba/serie_h/isla}; t=$SECONDS
F=$D/f/$V.json; K=$(grep -oP '"retrato": "\K\d+' $F); mkdir -p $D/sal; B=${B:-/opt/prueba/serie_h/base}
case $V in H*)
  [ -s $D/sal/${V,,}.json ] && exit 0
  [ -s $D/p/$K/limpia2.jpg ] || HOMBRE=1 $PY $AV/fabrica/mujer/siete/limpia7.py $D/p/$K $F || exit 1
  SIETE=h SAL=$D/sal LIMPIA=1 HILOS=${HILOS:-2} PIEL=limpia2.jpg bash $AV/fabrica/hombre/serie/uno.sh $D $V; exit;;
esac
v=v${V/./}; [ -s $D/sal/$v.json ] && exit 0
U=${U:-/opt/avatar/serie/fabrica/unreal/nueva/sal}; MO=${MO:-/opt/avatar/serie/molde}; W=$D/w/$V; rm -rf $W; mkdir -p $W/s; cd $W; ln -sf $B/face_landmarker.task .; BA=$(grep -oP '"madre": "\K[\d.]+' $F); set -e
[ -s $D/p/$K/limpia2.jpg ] || $PY $AV/fabrica/mujer/siete/limpia7.py $D/p/$K $F
$PY $AV/fabrica/mujer/mueve.py $U/$BA $D/p/$K $F $B/barba.png s
$PY $AV/fabrica/web/clona.py $F s $MO $D/datos/$v
$PY $AV/fabrica/web/isla.py $V $D/datos $I $D/sal
cd $D; rm -rf $W $D/datos/$v; echo "$V LISTA en $((SECONDS-t)) s"
