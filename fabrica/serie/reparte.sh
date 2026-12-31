# RLR · reparte los retratos entre N navegadores — Ricardo López Reyero
# reparte.sh CARPETA NAVEGADORES PESTAÑAS
M=$1; N=$2; cd $M; . /opt/prueba/serie_h/nodo.sh; mkdir -p log
while true; do
  L=$(for f in r/*.json; do k=$(basename $f .json); [ -s p/$k/yo.json ] || grep -qx $k malas.txt || echo $k; done); [ -z "$L" ] && [ -f r.fin ] && break; [ -z "$L" ] && { sleep 4; continue; }
  for i in $(seq 0 $((N-1))); do q=$(echo "$L" | awk -v n=$N -v i=$i 'NR%n==i' | head -${T:-6}); [ -n "$q" ] && A=$3 timeout 400 node personas.cjs $M $q >> log/pers.$i.log 2>&1 & done; wait
done; echo TODAS
