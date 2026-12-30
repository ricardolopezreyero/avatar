#!/bin/bash
# RLR · Prueba rápida de varias fichas: retrata.sh A.json B.json … → una foto y sus medidas de cada una — Ricardo López Reyero
cd "$(dirname "$0")"; S=$PWD/sal; mkdir -p $S; chmod 777 $S
for f in "$@"; do n=${f%.json}; t=$SECONDS; cat > c.py <<P
import sys, json; sys.path.insert(0, '$PWD')
for m in ('taller', 'recetas', 'molde', 'mujeres'): sys.modules.pop(m, None)
import molde, mujeres; F = json.load(open('$PWD/$f')); c = molde.crea('Prueba', mujeres.receta(F)); molde.retrato(190); json.dump(molde.mide(c), open('$S/$n.json', 'w'))
P
ue c.py 120 | grep -iE 'error|line'; sleep 5; toma $S/$n.png 1600 900; echo "$n en $((SECONDS-t)) s"; done
