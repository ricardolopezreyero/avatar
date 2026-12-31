#!/bin/bash
# RLR · Un molde nuevo: saca de Unreal su cuerpo entero, cómo se dobla en 27 posturas y sus 52 gestos — Ricardo López Reyero
# En la computadora de Unreal, con la persona ya armada (hombre.py) y su ruta escrita en el archivo «nombre». Deja todo en sal/ y posturas/; después, fabrica/web/arma_hombre.py
cd /opt/avatar/hombre; S=/opt/avatar/hombre/sal; mkdir -p $S/gestos posturas; chmod -R 777 $S posturas; cp nombre $S/; t=$SECONDS
corre() { { echo "import sys, json; sys.path.insert(0, '/opt/avatar/hombre'); SAL = '$S'; $1"; cat $2; } > paso.py; ue paso.py ${3:-120}; }
corre '' entera.py | tail -4; WEB=${WEB:-/opt/avatar/serie/fabrica/web} ${PY:-python3} referencia.py $S/cuerpo.glb huesos83.json ref.json
rm -f posturas/*; ue posturas.py 60 | cut -c1-200 | tail -3; for i in $(seq 90); do [ -f posturas/listo ] && break; sleep 1; done; cat posturas/error.txt 2>/dev/null; echo "posturas $(ls posturas/*.bin | wc -l) $((SECONDS-t)) s"
rm -f $S/gestos/listo; corre '' gestos.py | tail -3; for i in $(seq 120); do [ -f $S/gestos/listo ] && break; sleep .5; done; cat $S/gestos/error.txt 2>/dev/null; echo "gestos $(ls $S/gestos/*.bin | wc -l) $((SECONDS-t)) s"; echo LISTO
