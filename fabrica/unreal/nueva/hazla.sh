#!/bin/bash
# RLR · Una mujer completa en Unreal desde su ficha: hazla.sh FICHA.json [CARPETA] → cara, 11 fotos de piel, 52 gestos y 3 retratos — Ricardo López Reyero
# RAPIDO=' ' toma un solo retrato (así lo usa serie.sh)
cd "$(dirname "$0")"; S=$PWD/sal${2:+/$2}; mkdir -p $S/gestos; chmod -R 777 $S; t=$SECONDS; F=$PWD/$1
corre() { { echo "import sys, json; sys.path.insert(0, '$PWD'); SAL = '$S'; $1"; cat $2; } > paso.py; ue paso.py ${3:-120} | grep -iE "error|line|hecha|cara|gestos"; }
cat > hace.py <<P
for m in ('taller', 'recetas', 'molde', 'mujeres'): sys.modules.pop(m, None)
import molde, mujeres; F = json.load(open('$F')); c = molde.crea('Mujer_' + F['version'].replace('.', '_'), mujeres.receta(F)); molde.retrato(190); json.dump(molde.mide(c), open(SAL + '/medidas.json', 'w')); open(SAL + '/nombre', 'w').write(c.get_path_name().split('.')[0])
P
rm -f $S/nombre; corre '' hace.py; [ -f $S/nombre ] || { echo "NO SE PUDO HACER"; exit 1; }; echo "hecha $((SECONDS-t)) s"
sleep 5; i=0; for v in 190,-3.2,0 ${RAPIDO:-150,0,32 420,-28,20}; do echo "import molde; molde.retrato($v)" > r.py; corre '' r.py; sleep 1; toma $S/retrato_$i.png 1600 900; i=$((i+1)); done; echo "retratos $((SECONDS-t)) s"
i=0; for v in 0,0 35,0 -35,0 70,0 -70,0 115,0 -115,0 0,-28 45,-25 -45,-25 0,30; do corre "GIRO, ALTO, N = $v, $i" foto.py 20; sleep 1.2; toma $S/b_$i.png 1920 1080; i=$((i+1)); done; echo "fotos $((SECONDS-t)) s"
rm -f $S/gestos/listo; corre '' gestos.py; [ -f $S/cara.glb ] || { echo "SIN CARA"; exit 1; }; for i in $(seq 120); do [ -f $S/gestos/listo ] && break; sleep .5; done; cat $S/gestos/error.txt 2>/dev/null; echo "gestos $(ls $S/gestos/*.bin | wc -l), $((SECONDS-t)) s"
for f in $S/*.png; do convert $f -alpha off -quality 95 ${f%.png}.jpg & done; wait; rm -f $S/*.png hace.py r.py paso.py; echo "TOTAL $((SECONDS-t)) s"
