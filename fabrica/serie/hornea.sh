#!/bin/bash
# RLR · hornea.sh CARPETA CUANTAS   hace todas las fichas que falten — Ricardo López Reyero
cd $1; for f in $(ls f | sort -V); do m=${f%.json}; [ -s sal/v6${m#M}.json ] || echo $m; done | xargs -P $2 -I{} sh -c 'bash /opt/prueba/serie_m/av/fabrica/mujer/serie/una.sh '$1' {} > log/{}.log 2>&1; rm -rf w/{}'; touch hecho.$(date +%s)
