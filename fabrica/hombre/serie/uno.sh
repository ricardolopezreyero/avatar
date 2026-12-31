#!/bin/bash
# RLR · Un hombre de la serie, de su retrato ya hecho 3D a sus archivos para la isla — Ricardo López Reyero
# uno.sh CARPETA H2      usa CARPETA/{base,avatar,isla,p,f,pelo,v}; deja CARPETA/isla2/h2.glb, h2.ligera.glb, h2.json y h2.npz
D=$1; H=$2; h=${H,,}; B=$D/base; PY="$D/v/bin/python"; W=$D/w/$H; Q=$D/datos/hombre/$h; export PHOTOHUMAN=${PHOTOHUMAN:-/opt/prueba/photohuman} OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4; t=$SECONDS; [ -s $D/isla2/$h.json ] && exit 0
mkdir -p $W $D/isla2; cd $W; ln -sf $B/face_landmarker.task .; K=$(grep -oP '"retrato": "\K\d+' $D/f/$H.json); BA=$(grep -oP '"barba": \K[\d.]+' $D/f/$H.json); C=$D/avatar/fabrica/hombre/cuerpo; set -e
$PY $C/amolda_cara.py $B/molde_h/ue $B/amolda.npz $D/p/$K/forma.f32 cara.npz
$PY -c "import numpy as np; a = dict(np.load('$B/molde_h/forma.npz')); a.update(np.load('cara.npz')); np.savez('forma.npz', **a)"
$PY $C/amolda_piel.py $B/molde_h/ue cara.npz $D/p/$K/forma.f32 $D/p/$K/albedo.jpg $B/barba.png cara_piel.png $BA
$PY $D/avatar/fabrica/web/arma_hombre.py $D/f/$H.json $B/molde_h $B/molde_m $D/datos $Q
$PY $D/avatar/fabrica/web/isla.py $H $D/datos $D/isla $D/isla2
rm -f $W/*.ply $W/uv_cara.npy; echo "$H LISTO en $((SECONDS-t)) s"
