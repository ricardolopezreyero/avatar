#!/bin/bash
# RLR · Un hombre de la serie, de su retrato ya hecho 3D a sus archivos para la isla — Ricardo López Reyero
# uno.sh CARPETA H2      usa CARPETA/{base,avatar,isla,p,f,pelo,v}; deja en SAL (o CARPETA/isla2) h2.glb, h2.ligera.glb, h2.json y h2.npz
D=$1; H=$2; SAL=${SAL:-$1/isla2}; h=${H,,}; B=$D/base; AVT=${AV:-$D/avatar}; ISL=${I:-$D/isla}; PY="${PY:-$D/v/bin/python}"; W=$D/w/$H; Q=$D/datos/hombre/$h; export PHOTOHUMAN=${PHOTOHUMAN:-/opt/prueba/photohuman} NUMBA_CACHE_DIR=${NUMBA_CACHE_DIR:-/dev/shm/nb} NUMBA_NUM_THREADS=3 OMP_NUM_THREADS=${HILOS:-4} OPENBLAS_NUM_THREADS=${HILOS:-4}; t=$SECONDS; [ -s $SAL/$h.json ] && exit 0
mkdir -p $W $SAL; cd $W; ln -sf $B/face_landmarker.task .; K=$(grep -oP '"retrato": "\K\d+' $D/f/$H.json); BA=$(grep -oP '"barba": \K[\d.]+' $D/f/$H.json); C=$AVT/fabrica/hombre/cuerpo; set -e
$PY $AVT/fabrica/hombre/serie/rasgos.py $D/f/$H.json $D/p/$K/forma.f32 forma.f32
$PY $C/amolda_cara.py $B/molde_h/ue $B/amolda.npz forma.f32 cara.npz
$PY -c "import numpy as np; a = dict(np.load('$B/molde_h/forma.npz')); a.update(np.load('cara.npz')); np.savez('forma.npz', **a)"
$PY $C/amolda_piel.py $B/molde_h/ue cara.npz forma.f32 $D/p/$K/${PIEL:-albedo.jpg} $B/barba.png cara_piel.png $BA
$PY $AVT/fabrica/web/arma_hombre.py $D/f/$H.json $B/molde_h $B/molde_m $D/datos $Q
$PY $AVT/fabrica/web/isla.py $H $D/datos $ISL $SAL
rm -f $W/*.ply $W/uv_cara.npy; [ -n "$LIMPIA" ] && cd $D && rm -rf $W $Q; echo "$H LISTO en $((SECONDS-t)) s"
