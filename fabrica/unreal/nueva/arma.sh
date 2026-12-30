#!/bin/bash
# RLR · Arma las que ya salieron de Unreal y se quedaron sin armar — Ricardo López Reyero
# arma.sh FICHAS/ MOLDE/ 5.52 5.53 …      (sin números: todas las que falten). De a A_LA_VEZ=6
cd "$(dirname "$0")"; F=$1; MO=$2; shift 2; W=${WEB:-$PWD/../../web}; PY=${PY:-python3}
[ $# = 0 ] && set -- $(for l in sal/*/listo; do v=$(basename $(dirname $l)); [ -f listas/$v.ok ] || echo $v; done)
una() { rm -rf listas/$1; $PY $W/clona.py $F/$1.json $PWD/sal/$1 $MO $PWD/listas/$1 > listas/$1.log 2>&1 && [ -s listas/$1/ella.json ] && touch listas/$1.ok && echo "$1 armada" || echo "$1 NO: $(grep -m1 Error listas/$1.log | cut -c1-200)"; }
for v in "$@"; do while [ $(jobs -rp | wc -l) -ge ${A_LA_VEZ:-6} ]; do sleep 1; done; una $v & done; wait
