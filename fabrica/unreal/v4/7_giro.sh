#!/bin/bash
# RLR · Vuelta de 72 fotos de la V4 en Unreal — Ricardo López Reyero
exec >/tmp/giro5.log 2>&1; cd /opt/avatar/orden6; mkdir -p /tmp/g5 /tmp/w5; chmod 777 /tmp/g5; rm -f /tmp/g5/* /tmp/w5/*
sed "s/%G%/0/" gira.py.t > g.py; ue g.py 15; sleep 2; toma /tmp/g5/x.png 1920 1080; echo PRUEBA
for i in $(seq 0 71); do g=$((i*5)); sed "s/%G%/$g/" gira.py.t > g.py; ue g.py 15 >/dev/null; sleep 1.9; f=/tmp/g5/$(printf %02d $i).png; toma $f 1920 1080 >/dev/null; [ -f $f ] || { sleep 1; toma $f 1920 1080 >/dev/null; }; done
sed "s/%G%/0/" gira.py.t > g.py; ue g.py 15; rm -f /tmp/g5/x.png; echo GIRO $(ls /tmp/g5 | wc -l)
for f in /tmp/g5/*.png; do convert $f -alpha off -gravity center -crop 1600x1080+0+0 +repage -quality 84 /tmp/w5/$(basename ${f%.png}).webp & [ $(jobs -r | wc -l) -ge 24 ] && wait -n; done; wait; echo FOTOS
