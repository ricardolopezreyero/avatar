# RLR · Avatar — Ricardo López Reyero
"""Auditoría anatómica: el avatar se revisa de adentro hacia afuera, empezando por los huesos.

Mide el esqueleto ya construido y responde tres preguntas:
  1. PROPORCIONES · ¿cada hueso mide lo que mide en una persona real? (largo de segmentos y altura de cada articulación,
     como fracción de la estatura, contra la tabla de abajo)
  2. SIMETRÍA     · ¿el lado izquierdo y el derecho miden lo mismo?
  3. ENCAJE       · ¿cada articulación queda dentro de la piel, rodeada de carne por todos lados?

La llama `construye.py` en cada construcción y deja el resultado en `<nombre>_medidas.json` → "anatomia" y dentro del GLB.
Para leer una auditoría ya hecha (no necesita Blender):

  python anatomia.py <nombre>_medidas.json

REFERENCIA. Fracciones de la estatura de Drillis y Contini (1966), como las reproduce D. A. Winter, «Biomechanics and
Motor Control of Human Movement» (4.ª ed., 2009), fig. 4.1. Son promedios de adultos, hombres y mujeres juntos, y las
alturas son de puntos que se palpan por fuera. OJO: las cifras se transcribieron de memoria y no se pudieron cotejar
contra el libro desde aquí; antes de tomarlas como ley, cotejarlas. Por eso la tolerancia es amplia.
"""
import json
import sys

_RLR = "Ricardo López Reyero"

# clave: (nombre, fracción de la estatura, se juzga)
# Alturas: de pie, descalza, con los brazos caídos y rectos.
ALTURAS = {
    "ojos": ("Ojos", 0.936, True),
    "menton": ("Mentón", 0.870, True),
    "hombro": ("Hombro (centro de la articulación; la referencia es el acromion, ~4 cm más arriba)", 0.818, False),
    "codo": ("Codo", 0.630, True),
    "cadera": ("Cadera (cabeza del fémur)", 0.530, True),
    "muneca": ("Muñeca", 0.485, True),
    "punta_dedos": ("Punta del dedo medio", 0.377, True),
    "rodilla": ("Rodilla", 0.285, True),
    "tobillo": ("Tobillo", 0.039, True),
}
SEGMENTOS = {
    "brazo": ("Brazo (húmero; la referencia sale del acromion)", 0.186, False),
    "antebrazo": ("Antebrazo (radio y cúbito)", 0.146, True),
    "mano": ("Mano", 0.108, True),
    "muslo": ("Muslo (fémur)", 0.245, True),
    "pierna": ("Pierna (tibia)", 0.246, True),
}
TOL_ALTURA = 0.012       # ± fracción de la estatura (2 cm en 1.73 m)
TOL_SEGMENTO = 0.06      # ± 6 % del largo de referencia
TOL_ENVERGADURA = 0.03   # ± 3 % de la estatura
TOL_SIMETRIA_MM = 2.0
# articulación o medio hueso: (hueso que da el eje, dónde sobre el hueso [0 = cabeza, 0.5 = mitad], huesos cuya piel la rodea)
ENCAJE = {
    "codo": ("lowerarm", 0.0, ("upperarm", "lowerarm")),
    "muneca": ("lowerarm", 1.0, ("lowerarm", "hand")),
    "rodilla": ("calf", 0.0, ("thigh", "calf")),
    "tobillo": ("calf", 1.0, ("calf", "foot")),
    "medio_brazo": ("upperarm", 0.5, ("upperarm",)),
    "medio_antebrazo": ("lowerarm", 0.5, ("lowerarm",)),
    "medio_muslo": ("thigh", 0.5, ("thigh",)),
    "media_pierna": ("calf", 0.5, ("calf",)),
}


def _juntas(rig):
    """Posición de cada articulación en reposo, en metros."""
    import numpy as np
    M = rig.matrix_world
    cab = {b.name: np.array((M @ b.head_local)[:]) for b in rig.data.bones}
    col = {b.name: np.array((M @ b.tail_local)[:]) for b in rig.data.bones}
    return cab, col


def _segmentos(cab, col, lado):
    import numpy as np
    d = lambda a, b: float(np.linalg.norm(a - b))  # noqa: E731
    return dict(brazo=d(cab["upperarm" + lado], cab["lowerarm" + lado]), antebrazo=d(cab["lowerarm" + lado], cab["hand" + lado]),
                mano=d(cab["hand" + lado], col["middle_03" + lado]), muslo=d(cab["thigh" + lado], cab["calf" + lado]),
                pierna=d(cab["calf" + lado], cab["foot" + lado]))


def _encaje(rig, piel, cab):
    """Cada articulación debe quedar dentro de la piel: en la rebanada que la corta tiene que haber piel en las 8 direcciones."""
    import numpy as np
    me, M = piel.data, np.array(piel.matrix_world)
    c = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", c)
    c = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    idx = {g.index: g.name for g in piel.vertex_groups}
    res = {}
    for clave, (hueso, donde, vecinos) in ENCAJE.items():
        fila = {}
        for lado in ("_l", "_r"):
            a, b = cab[hueso + lado], cab[{"lowerarm": "hand", "calf": "foot", "upperarm": "lowerarm", "thigh": "calf"}[hueso] + lado]
            eje = (b - a) / np.linalg.norm(b - a)
            p = a + (b - a) * donde
            nombres = {v + lado for v in vecinos}
            sel = np.array([v.index for v in me.vertices
                            if sum(g.weight for g in v.groups if idx.get(g.group) in nombres) > 0.5], int)
            if len(sel) < 12:
                fila[lado] = None
                continue
            r = c[sel] - p
            t = r @ eje
            r = r[np.abs(t) < 0.02] - np.outer(t[np.abs(t) < 0.02], eje)
            if len(r) < 8:
                fila[lado] = None
                continue
            u = np.cross(eje, (0.0, 0.0, 1.0) if abs(eje[2]) < 0.9 else (1.0, 0.0, 0.0))
            u /= np.linalg.norm(u)
            w = np.cross(eje, u)
            ang = np.arctan2(r @ w, r @ u)
            rad = np.linalg.norm(r, axis=1)
            sect = np.floor((ang + np.pi) / (2 * np.pi) * 8).astype(int) % 8
            fila[lado] = dict(dentro=bool(len(set(sect.tolist())) == 8), margen_mm=round(float(rad.min()) * 1000, 1),
                              radio_mm=round(float(rad.mean()) * 1000, 1),
                              descentrado=round(float(np.linalg.norm(r.mean(axis=0)) / rad.mean()), 2))
        res[clave] = fila
    return res


def audita(rig, med, piel=None):
    """`med` ya trae estatura, suela e hitos de la cara, a escala final. Devuelve la auditoría (sólo números y textos)."""
    cab, col = _juntas(rig)
    H = med["cuerpo"]["estatura_m"]
    # el piso de los pies descalzos: la coronilla menos la estatura (con zapatos, la suela lo deja un poco arriba de z = 0)
    piso = max((piel.matrix_world @ v.co).z for v in piel.data.vertices) - H if piel is not None else 0.0
    izq, der = _segmentos(cab, col, "_l"), _segmentos(cab, col, "_r")
    seg = {k: (izq[k] + der[k]) / 2 for k in izq}
    z = lambda n: float((cab[n + "_l"][2] + cab[n + "_r"][2]) / 2 - piso)  # noqa: E731
    hombro = z("upperarm")
    alt = dict(ojos=float((med["hitos"]["ojo_i"][2] + med["hitos"]["ojo_d"][2]) / 2 - piso), menton=float(med["hitos"]["menton"][2] - piso),
               hombro=hombro, codo=hombro - seg["brazo"], cadera=z("thigh"), muneca=hombro - seg["brazo"] - seg["antebrazo"],
               punta_dedos=hombro - seg["brazo"] - seg["antebrazo"] - seg["mano"], rodilla=z("calf"), tobillo=z("foot"))
    filas = []
    for k, (nombre, ref, juzga) in ALTURAS.items():
        dif = alt[k] / H - ref
        filas.append(dict(clave=k, tipo="altura", nombre=nombre, medido_m=round(alt[k], 3), fraccion=round(alt[k] / H, 3), referencia=ref,
                          diferencia_cm=round(dif * H * 100, 1), estado=("bien" if abs(dif) <= TOL_ALTURA else "revisar") if juzga else "informativo"))
    for k, (nombre, ref, juzga) in SEGMENTOS.items():
        dif = seg[k] / H - ref
        filas.append(dict(clave=k, tipo="largo", nombre=nombre, medido_m=round(seg[k], 3), fraccion=round(seg[k] / H, 3), referencia=ref,
                          diferencia_cm=round(dif * H * 100, 1), estado=("bien" if abs(dif) <= ref * TOL_SEGMENTO else "revisar") if juzga else "informativo"))
    # comprobación independiente de los brazos: la envergadura (de punta a punta de los dedos) mide casi lo mismo que la estatura
    env = 2 * (seg["brazo"] + seg["antebrazo"] + seg["mano"]) + abs(float(cab["upperarm_l"][0] - cab["upperarm_r"][0]))
    filas.append(dict(clave="envergadura", tipo="largo", nombre="Envergadura (brazos en cruz)", medido_m=round(env, 3), fraccion=round(env / H, 3),
                      referencia=1.0, diferencia_cm=round((env - H) * 100, 1), estado="bien" if abs(env / H - 1.0) <= TOL_ENVERGADURA else "revisar"))
    sim = {k: round(abs(izq[k] - der[k]) * 1000, 2) for k in izq}
    a = dict(estatura_m=H, proporciones=filas, simetria_mm=sim, simetria=("bien" if max(sim.values()) <= TOL_SIMETRIA_MM else "revisar"),
             huesos=len(rig.data.bones))
    if piel is not None:
        a["encaje"] = _encaje(rig, piel, cab)
    juzgadas = [f for f in filas if f["estado"] != "informativo"]
    enc = [v for f in a.get("encaje", {}).values() for v in f.values() if v]
    a["resumen"] = dict(proporciones_bien=sum(f["estado"] == "bien" for f in juzgadas), proporciones_total=len(juzgadas),
                        por_revisar=[f["clave"] for f in juzgadas if f["estado"] == "revisar"],
                        encaje_bien=sum(v["dentro"] for v in enc), encaje_total=len(enc))
    return a


def texto(a):
    """La auditoría como tabla, para la bitácora de construcción."""
    r = a["resumen"]
    lin = ["AUDITORÍA ANATÓMICA · estatura %.2f m · %d huesos" % (a["estatura_m"], a["huesos"]),
           "  %-22s %8s %8s %9s  %s" % ("", "medido", "real", "dif. cm", "")]
    for f in a["proporciones"]:
        lin.append("  %-22s %8.3f %8.3f %+9.1f  %s" % (f["clave"] + (" (largo)" if f["tipo"] == "largo" else ""), f["fraccion"],
                                                       f["referencia"], f["diferencia_cm"], f["estado"]))
    lin.append("  proporciones: %d de %d bien%s" % (r["proporciones_bien"], r["proporciones_total"],
                                                  ("; por revisar: " + ", ".join(r["por_revisar"])) if r["por_revisar"] else ""))
    lin.append("  simetría: %s (mayor diferencia entre lados %.2f mm)" % (a["simetria"], max(a["simetria_mm"].values())))
    if "encaje" in a:
        fuera = [k + lado for k, f in a["encaje"].items() for lado, v in f.items() if v and not v["dentro"]]
        tapadas = [k + lado for k, f in a["encaje"].items() for lado, v in f.items() if v is None]
        lin.append("  encaje: %d de %d articulaciones dentro de la piel%s%s" % (
            r["encaje_bien"], r["encaje_total"], ("; FUERA: " + ", ".join(fuera)) if fuera else "",
            ("; sin piel que medir (la tapa la ropa): " + ", ".join(tapadas)) if tapadas else ""))
    return "\n".join(lin)


if __name__ == "__main__":
    print(texto(json.load(open(sys.argv[1]))["anatomia"]))
