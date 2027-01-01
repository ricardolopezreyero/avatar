#!/bin/bash
# RLR · hornea.sh CUANTAS_A_LA_VEZ CARPETA…    hace todas las fichas de la versión 7 que falten, mujeres y hombres parejo; sigue mirando mientras lleguen más — Ricardo López Reyero
N=$1; shift; A=$(cd "$(dirname "$0")"; pwd)
while true; do
  L=$(for D in $*; do i=0; for f in $(ls $D/f 2>/dev/null | sort -V); do m=${f%.json}; case $m in H*) s=${m,,};; *) s=v${m/./};; esac; K=$(grep -oP '"retrato": "\K\d+' $D/f/$f); [ -s $D/sal/$s.json ] || [ ! -s $D/p/$K/forma.f32 ] || [ $(cat $D/log/$m.veces 2>/dev/null || echo 0) -ge 2 ] || echo "$((i++)) $D $m"; done; done | sort -n | head -$((N*4)) | cut -d' ' -f2-)
  [ -z "$L" ] && { [ -f /dev/shm/s7/fin ] && break; sleep 3; continue; }
  echo "$L" | xargs -P $N -L1 sh -c 'D=$1; m=$2; mkdir -p $D/log; echo $(( $(cat $D/log/$m.veces 2>/dev/null || echo 0) + 1 )) > $D/log/$m.veces; bash '$A'/una.sh $D $m > $D/log/$m.log 2>&1' x
done; echo TODAS
