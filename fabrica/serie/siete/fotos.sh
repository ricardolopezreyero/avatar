#!/bin/bash
# RLR · fotos.sh CARPETA JUNTA ISLA [navegadores]   la foto de frente de cada quien (480 × 720), tomada en el estudio de la isla; sólo las que faltan — Ricardo López Reyero
D=$1; G=$2; I=$3; N=${4:-6}; mkdir -p "$D/mini" "$D/log"; [ -e /opt/prueba/serie_h/nodo.sh ] && . /opt/prueba/serie_h/nodo.sh; cd "$I" || exit 1
for j in "$D"/sal/[vh][0-9]*.json; do v=$(basename "$j" .json); [ -s "$D/mini/$v.webp" ] || echo "$v"; done | xargs -r -n 12 | tr ' ' ',' | ISLA_GPU=1 AVATAR_DIR="$G" CARPETA="$D/mini" xargs -r -P "$N" -I{} sh -c 'timeout 400 node herramientas/estudio/minis.cjs {} 2>&1 | tail -n1 | cut -c1-200'
ls "$D/mini" | wc -l
