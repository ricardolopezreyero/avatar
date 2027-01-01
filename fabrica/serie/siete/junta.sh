#!/bin/bash
# RLR · junta.sh ANTERIOR SALIDA CARPETA…   la carpeta que ya estaba publicada más las personas nuevas (con ligas), su lista y sus paquetes de lejos — Ricardo López Reyero
#   ISLA=carpeta del repositorio de la isla
A=$1; S=$2; shift 2; PY=${PY:-/opt/prueba/serie_h/v/bin/python}; rm -rf "$S"; mkdir -p "$S/mini"
for f in "$A"/*; do case $f in */mini|*/lejos.*|*/gente.json) ;; *) ln -s "$(readlink -f "$f")" "$S/";; esac; done
for f in "$A"/mini/*; do ln -s "$(readlink -f "$f")" "$S/mini/"; done
if [ -e "$S/v71.json" ]; then sed 's/"rol"/"version": 7, "rol"/' "$(readlink -f "$S/v71.json")" > "$S/.v71" && mv "$S/.v71" "$S/v71.json"; fi      # la 7.1 se hizo antes de que las fichas dijeran su versión
for d in "$@"; do
  for f in "$d"/sal/cuerpo*.glb; do [ -e "$f" ] && [ ! -e "$S/$(basename "$f")" ] && ln -s "$f" "$S/"; done
  for j in "$d"/sal/[vh][0-9]*.json; do b=${j%.json}; ln -sf "$b.json" "$b.glb" "$b.ligera.glb" "$b.npz" "$S/"; done
  for f in "$d"/mini/*.webp; do [ -e "$f" ] && ln -sf "$f" "$S/mini/"; done
done
$PY "$(dirname "$0")/../../web/isla.py" junta "$S" "${ISLA:-/opt/prueba/serie_h/isla}"
