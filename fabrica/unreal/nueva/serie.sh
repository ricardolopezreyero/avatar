#!/bin/bash
# RLR · La línea de producción: hace en Unreal todas las fichas de una lista, en lotes de 5, y cada una se arma sola en cuanto sale — Ricardo López Reyero
# serie.sh FICHAS/ MOLDE/ LISTA.txt      Se puede parar (touch alto) y volver a correr: sigue donde se quedó. Avance en serie.log. Si Unreal se cae, lo vuelve a abrir (revive.sh)
cd "$(dirname "$0")"; F=$1; MO=$2; W=${WEB:-$PWD/../../web}; PY=${PY:-python3}; mkdir -p listas fichas_ue; exec >> serie.log 2>&1; rm -f alto
arma() { local v=$1 t=$SECONDS; $PY $W/clona.py $F/$v.json $PWD/sal/$v $MO $PWD/listas/$v > listas/$v.log 2>&1 && [ -s listas/$v/ella.json ] && touch listas/$v.ok && echo "  $v armada en $((SECONDS-t)) s" || echo "  $v NO SE ARMÓ: $(tail -1 listas/$v.log | cut -c1-200)"; }
n=0; for v in $(cat $3); do
  [ -f alto ] && { echo "alto"; break; }; [ -f listas/$v.ok ] && continue; t=$SECONDS
  if ! ls sal/$v/gestos/*.bin >/dev/null 2>&1 || [ ! -f sal/$v/listo ]; then for q in 1 2; do rm -rf sal/$v; cp $F/$v.json fichas_ue/; RAPIDO=' ' bash hazla.sh fichas_ue/$v.json $v > sal_$v.log 2>&1; [ "$(ls sal/$v/gestos/*.bin 2>/dev/null | wc -l)" = 52 ] && [ "$(ls sal/$v/b_*.jpg | wc -l)" = 11 ] && { touch sal/$v/listo; break; }; echo "$v intento $q falló: $(tail -2 sal_$v.log | tr '\n' ' ')"; bash revive.sh vive || { echo "Unreal no contesta: se vuelve a abrir"; bash revive.sh; }; done; fi
  [ -f sal/$v/listo ] || continue; n=$((n+1)); echo "$(date +%H:%M:%S) $v de Unreal en $((SECONDS-t)) s (va $n)"; while [ $(jobs -rp | wc -l) -ge ${A_LA_VEZ:-5} ]; do sleep 1; done; arma $v &
done; wait; echo "SERIE TERMINADA $(ls listas/*.ok | wc -l)"
