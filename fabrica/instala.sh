#!/bin/sh
# RLR · Avatar — Ricardo López Reyero
# Prepara la fábrica en una carpeta de trabajo (fuera del repositorio). Se corre una sola vez por máquina.
#   sh fabrica/instala.sh ~/avatar-fabrica
# Deja: venv (Python 3.11 con Blender adentro), mpfb2 (MakeHuman para Blender) y mhdata (assets CC0 ya convertidos).
set -e
D=${1:?carpeta de trabajo}; AQUI=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$D" && cd "$D"
[ -d venv ] || python3.11 -m venv venv
venv/bin/pip install -q bpy numpy pillow meshoptimizer
[ -d mpfb2 ] || git clone --depth 1 https://github.com/makehumancommunity/mpfb2 mpfb2
mkdir -p blender_user/extensions/user_default && ln -sfn "$D/mpfb2/src/mpfb" blender_user/extensions/user_default/mpfb
if [ ! -d mhdata ]; then
  mkdir -p deb && curl -sSf -o deb/mh.deb http://archive.ubuntu.com/ubuntu/pool/universe/m/makehuman/makehuman-data_1.1.1-1_all.deb
  if command -v dpkg-deb >/dev/null; then dpkg-deb -x deb/mh.deb deb/x; else (cd deb && ar x mh.deb && mkdir -p x && tar -xf data.tar.* -C x); fi
  venv/bin/python -I "$AQUI/prepara_assets.py" deb/x/usr/share/makehuman/data mhdata > prepara.log
fi
echo "Lista. Para construir:  sh fabrica/construye.sh $D ella"
