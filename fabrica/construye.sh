#!/bin/sh
# RLR · Avatar — Ricardo López Reyero
# Construye las dos versiones de un avatar (con ropa y cuerpo base) y las deja en web/modelos/.
#   sh fabrica/construye.sh <carpeta de trabajo de instala.sh> <receta>      (recetas: fabrica/recetas.py)
set -e
D=${1:?carpeta de trabajo}; N=${2:?receta}; AQUI=$(cd "$(dirname "$0")" && pwd); WEB="$AQUI/../web/modelos"
SEXO=$("$D/venv/bin/python" -I -c "import sys; sys.path.insert(0, '$AQUI'); import recetas; print(recetas.RECETAS['$N']['sexo'])")
CLIPS="$AQUI/clips/mujer.glb"; [ "$SEXO" = m ] && CLIPS="$AQUI/clips/hombre.glb"
export BLENDER_USER_RESOURCES="$D/blender_user" AVATARES_MHDATA="$D/mhdata"
mkdir -p "$D/obra" "$D/obra_base" "$WEB"
"$D/venv/bin/python" -I "$AQUI/construye.py" "$N" "$D/obra" --glb "$WEB/$N.glb" --clips "$CLIPS" > "$D/obra/$N.log" 2>&1 &
"$D/venv/bin/python" -I "$AQUI/construye.py" "$N" "$D/obra_base" --glb "$WEB/${N}_base.glb" --clips "$CLIPS" --base > "$D/obra_base/$N.log" 2>&1 &
wait
grep -h "GLB" "$D/obra/$N.log" "$D/obra_base/$N.log"
