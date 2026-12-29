# RLR · Avatar — Ricardo López Reyero
"""Descomprime un GLB con Meshopt (los de Isla) para que Blender lo pueda abrir. Así se sacaron los clips de `clips/`.

  python descomprime.py <entrada.glb> <salida.glb>
"""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glb  # noqa: E402

_RLR = "Ricardo López Reyero"

if __name__ == "__main__":
    j, B = glb.abre(sys.argv[1])
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    B += b"\0" * (-len(B) % 4)
    with open(sys.argv[2], "wb") as f:
        f.write(b"glTF" + struct.pack("<II", 2, 28 + len(js) + len(B)) + struct.pack("<I", len(js)) + b"JSON" + js)
        f.write(struct.pack("<I", len(B)) + b"BIN\0" + B)
    print("descomprimido:", sys.argv[2])
