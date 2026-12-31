#!/bin/bash
# RLR · hornea_h.sh CARPETA CUANTOS CUANTAS_FICHAS   hace los hombres que falten y sigue mirando si llegan más fichas — Ricardo López Reyero
cd $1; export HILOS=2 LIMPIA=1 SAL=$1/sal; mkdir -p sal log
while [ $(ls sal/h[0-9]*.json 2>/dev/null | wc -l) -lt $3 ]; do
  L=$(for f in $(ls f | sort -V); do h=${f%.json}; [ -s sal/${h,,}.json ] || echo $h; done | head -${T:-84}); [ -z "$L" ] && { sleep 3; continue; }
  echo "$L" | xargs -P $2 -I{} sh -c 'bash avatar/fabrica/hombre/serie/uno.sh '$1' {} > log/{}.log 2>&1; rm -rf w/{}'
done; touch todas
