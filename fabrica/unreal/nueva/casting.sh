#!/bin/bash
# RLR · Clonar y mejorar: casting.sh ABUELA.json MADRE.json VERSION [cuántas] [semilla] → N hijas con foto, medidas y nota contra su madre — Ricardo López Reyero
cd "$(dirname "$0")"; S=$PWD/sal; mkdir -p $S; chmod 777 $S; N=${4:-4}
for i in $(seq 0 $((N-1))); do t=$SECONDS; cat > c.py <<P
import sys, json; sys.path.insert(0, '$PWD')
for m in ('taller', 'recetas', 'molde', 'mujeres'): sys.modules.pop(m, None)
import molde, mujeres; lee = lambda f: json.load(open('$PWD/' + f)); a, m = lee('$1'), lee('$2')
F = mujeres.hijas(m, '$3', $N, ${5:-1})[$i]; c = molde.crea('Casting', mujeres.receta(F)); molde.retrato(190); F['medidas'] = molde.mide(c); F['nota'] = mujeres.nota(F['medidas'], m['medidas'], a['medidas']); json.dump(F, open('$S/hija_$i.json', 'w'), ensure_ascii=False); print('hija $i nota', F['nota'], F['prueba'], F['mezcla'])
P
ue c.py 120 | grep -iE 'error|line|nota'; sleep 5; toma $S/hija_$i.png 1600 900; echo "hija $i en $((SECONDS-t)) s"; done
