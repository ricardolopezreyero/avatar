#!/bin/bash
# RLR · Pasa a la isla todas las mujeres armadas que falten, varias a la vez, y arma la lista — Ricardo López Reyero
#   isla_todas.sh DATOS ISLA SALIDA LISTAS      DATOS: lo de la 5.1 en la raíz y v52…v56 · LISTAS: fabrica/unreal/nueva/listas (5.7/, 5.7.ok…)
# Sólo hace las nuevas (borra SALIDA/v57.json para rehacer una). TODO=1 las rehace todas. A_LA_VEZ=24, PY=python3
W=$(cd "$(dirname "$0")"; pwd); D=$1; I=$2; S=$3; L=$4; PY=${PY:-python3}; mkdir -p $S/log; export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 NUMBA_NUM_THREADS=2
for k in $L/*.ok; do v=$(basename $k .ok); i=v${v/./}; [ -e $D/$i ] || ln -s $L/$v $D/$i; done
[ -f $S/comun.json ] && [ -z "$TODO" ] || $PY $W/isla.py comun $D $I $S > $S/log/comun.log 2>&1
for v in 5.1 $(cd $D; ls -d v5* | sed 's/^v5/5./'); do i=v${v/./}; [ -f $S/$i.json ] && [ -f $S/$i.npz ] && [ -z "$TODO" ] && continue
  while [ $(jobs -rp | wc -l) -ge ${A_LA_VEZ:-24} ]; do sleep .3; done; { $PY $W/isla.py $v $D $I $S > $S/log/$i.log 2>&1 || { echo "$v NO: $(tail -1 $S/log/$i.log)"; rm -f $S/$i.json; }; } & done; wait
# los hombres (el molde está en DATOS/hombre y los demás en DATOS/hombre/h2…)
if [ -d $D/hombre ]; then [ -f $S/comun_h.json ] && [ -z "$TODO" ] || $PY $W/isla.py comun_h $D $I $S > $S/log/comun_h.log 2>&1
  for i in h1 $(cd $D/hombre; ls -d h[0-9]* 2>/dev/null); do [ -f $S/$i.json ] && [ -f $S/$i.npz ] && [ -z "$TODO" ] || $PY $W/isla.py ${i^^} $D $I $S > $S/log/$i.log 2>&1 || { echo "$i NO: $(tail -1 $S/log/$i.log)"; rm -f $S/$i.json; }; done; fi
$PY $W/isla.py junta $S $I
