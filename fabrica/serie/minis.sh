#!/bin/bash
# RLR · minis.sh CARPETA_GENTE SALIDA GRANDE ids…   fotos de frente con los materiales de la isla, en 8 navegadores a la vez — Ricardo López Reyero
G=$1; S=$2; L=$3; shift 3; . /opt/prueba/serie_h/nodo.sh; I=${ISLA:-/opt/prueba/serie_h/isla}; H=$(mktemp -d); mkdir -p $S; cp $I/herramientas/estudio/minis.* $H/
sed -i "s#'../pruebas/navegador.cjs'#'$I/herramientas/pruebas/navegador.cjs'#; s#path.join(process.env.AVATAR_DIR, 'mini')#'$S'#" $H/minis.cjs
if [ $L -gt 0 ]; then sed -i "s#width: 336, height: 504#width: $L, height: $L#" $H/minis.cjs; sed -i "s#width=\"336\" height=\"504\"#width=\"$L\" height=\"$L\"#; s#336 / 504#1#; s#abajo = caja.min.y + alto \* 0.64#abajo = caja.min.y + alto * 0.80#" $H/minis.html; fi
cd $I; N=${NAV:-8}; for i in $(seq 0 $((N-1))); do q=$(echo $* | tr ' ' '\n' | awk -v n=$N -v i=$i 'NR%n==i' | paste -sd,); [ -n "$q" ] && ISLA_GPU=1 AVATAR_DIR=$G timeout ${TOPE:-240} node $H/minis.cjs $q > $S/.log$i 2>&1 & done; wait; tail -qn1 $S/.log* | cut -c1-200; rm -rf $H
