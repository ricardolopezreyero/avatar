# RLR · Avatar versión B: junta las piezas en un .blend de trabajo — Ricardo López Reyero
"""Uso: python junta.py <docs/characters de metahuman-to-glb> <ella_base.glb de la versión A> <carpeta de trabajo>
Deja piezas.blend y ref.json (posición de los huesos), que es lo que usa funde.py."""
import bpy, json, os, sys, numpy as np

_RLR = "Ricardo López Reyero"
D, BASE_A, TRAB = sys.argv[-3:]
bpy.ops.wm.read_factory_settings(use_empty=True)
ref = {}
def trae(ruta, pre, quiero):
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=ruta)
    nuevos = [o for o in bpy.data.objects if o not in antes]
    hs = {}
    for a in nuevos:
        if a.type == "ARMATURE":
            for b in a.data.bones:
                hs.setdefault(b.name, [round(float(v), 4) for v in a.matrix_world @ b.head_local])
    ref[pre] = {k: v for k, v in hs.items() if any(k == t + l for t in ("clavicle", "upperarm", "lowerarm", "hand", "thigh", "calf", "foot", "ball") for l in ("_l", "_r")) or k in ("pelvis", "spine_05", "neck_01", "neck_02", "head")}
    for o in nuevos:
        if o.type != "MESH": continue
        if any(t in o.name.lower() for t in quiero):
            o["pieza"] = pre
            n = len(o.data.vertices); c = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3)
            w = np.array(o.matrix_world); c = c @ w[:3, :3].T + w[:3, 3]
            print("PIEZA", pre, o.name, n, [m.name if m else None for m in o.data.materials], c.min(0).round(3), c.max(0).round(3), "claves", len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0)
        else:
            bpy.data.objects.remove(o)
trae(D + "/ada/ada.glb", "ada", ["slacks", "shirt", "body", "facemesh", "flats", "eyebrows"])
trae(D + "/taro/taro.glb", "taro", ["hair_m", "runningshoes", "facemesh"])
trae(BASE_A, "ella", [""])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(TRAB, "piezas.blend"))
json.dump(ref, open(os.path.join(TRAB, "ref.json"), "w"), indent=0)
for p in ref: print(p, {k: v for k, v in ref[p].items() if k.endswith("_l") or "_" not in k or k[-1].isdigit()})
for i in bpy.data.images: print("IMG", i.name, tuple(i.size))
