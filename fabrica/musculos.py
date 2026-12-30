# RLR · Avatar — Ricardo López Reyero
"""Definición muscular: lo que separa un cuerpo delgado de uno atlético.

Los controles de la base (músculo, grasa) dan el volumen, pero dejan la piel lisa. Aquí se hace lo que falta:

  1. RELIEVE  · se mide en la propia malla qué sobresale y qué queda hundido a la escala de un músculo (se compara la
                malla con una copia alisada) y esa diferencia se acentúa: los vientres musculares salen un poco más y
                los surcos entre ellos entran un poco más. No se inventa nada: se subraya lo que el cuerpo ya trae.
  2. ABDOMEN  · el recto abdominal sí se dibuja, porque la base trae el vientre plano: línea alba (al centro), líneas
                semilunares (a los lados) y las tres intersecciones tendinosas que forman «el cuadro». La malla recibe
                los surcos anchos; el dibujo fino se pinta punto por punto en la piel (ver `construye.textura_piel`).

Anatomía de referencia: recto abdominal, de la sínfisis del pubis al apéndice xifoides y cartílagos costales 5.º a 7.º,
con tres intersecciones tendinosas (a la altura del ombligo, del xifoides y a medio camino); línea alba en la línea
media; línea semilunar en el borde lateral del recto. Las medidas están en metros para una estatura de 1.73 m y se
escalan con el largo del tronco.

No usa `bpy`: recibe arreglos de numpy, así que se puede probar sola.
"""
import numpy as np

_RLR = "Ricardo López Reyero"

SURCO_MM = 2.2           # cuánto entra la malla en un surco del abdomen
VIENTRE_MM = 1.0         # cuánto sale cada paquete
RELIEVE_MAX_MM = 2.5     # tope de lo que se acentúa el relieve general


def _suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def abdomen(x, z, z_ombligo, k=1.0, fino=True):
    """Dibujo del recto abdominal visto de frente. x = lateral, z = altura (m); k = escala del tronco.

    Devuelve (surco, vientre), ambos de 0 a 1: dónde va un surco y dónde el vientre de un paquete muscular.
    Con `fino=False` sólo los surcos largos y anchos, que son los que la malla alcanza a representar.
    """
    ax = np.abs(x) / k
    t = (z - z_ombligo) / k
    # borde lateral del recto: se abre un poco hacia las costillas y converge hacia el pubis
    xs = np.maximum(np.where(t >= 0, 0.056 + 0.06 * t, 0.056 + 0.30 * t), 0.012)
    alto = _suave(-0.11, -0.05, t) * (1 - _suave(0.135, 0.165, t))
    dentro = 1 - _suave(xs - 0.010, xs + 0.002, ax)
    alba = np.exp(-(ax / (0.0085 if fino else 0.011)) ** 2) * (0.55 + 0.45 * _suave(-0.01, 0.02, t)) * alto
    semi = np.exp(-((ax - xs) / (0.012 if fino else 0.014)) ** 2) * alto * 0.7
    trans = np.zeros_like(ax)
    if fino:
        for ti, f in ((0.004, 0.70), (0.055, 1.00), (0.105, 0.85)):
            zi = ti + 0.005 * (ax / 0.056) ** 2                    # cada intersección hace un arco leve
            trans = trans + f * np.exp(-((t - zi) / 0.0080) ** 2)
        trans = trans * dentro * (1 - np.exp(-(ax / 0.010) ** 2))
    surco = np.clip(alba + semi + 0.7 * trans, 0, 1)
    vientre = alto * dentro * (1 - surco) * np.exp(-((ax - 0.028) / 0.024) ** 2)
    return surco.astype(np.float32), vientre.astype(np.float32)


def _alisa(v, aristas, grado, piel, veces):
    v = v.copy()
    a, b = aristas[:, 0], aristas[:, 1]
    for _ in range(veces):
        acc = np.zeros_like(v)
        np.add.at(acc, a, v[b])
        np.add.at(acc, b, v[a])
        v[piel] = 0.5 * v[piel] + 0.5 * acc[piel] / grado[piel, None]
    return v


def relieve(c, nor, aristas, piel, fino=6, grueso=45):
    """Cuánto sobresale (+) o se hunde (−) cada vértice a la escala de un músculo, en metros."""
    grado = np.maximum(np.bincount(aristas.ravel(), minlength=len(c)), 1).astype(np.float32)
    s1 = _alisa(c, aristas, grado, piel, fino)
    s2 = _alisa(s1, aristas, grado, piel, grueso - fino)
    d = np.einsum("ij,ij->i", s1 - s2, nor)[:, None]
    d = d - _alisa(d, aristas, grado, piel, grueso)             # se quita la curvatura general del miembro: queda lo local
    d = d[:, 0]
    d[~piel] = 0
    return d.astype(np.float32)


def ombligo(c, nor, piel, z1, z3):
    """Altura del ombligo: el punto más hundido de la línea media del vientre entre dos alturas."""
    m = piel & (np.abs(c[:, 0]) < 0.004) & (nor[:, 1] < -0.3) & (c[:, 2] > z1) & (c[:, 2] < z3)
    if m.sum() < 3:
        return float(z1 + 0.42 * (z3 - z1)), False
    z, y = c[m, 2], c[m, 1]
    o = np.argsort(z)
    z, y = z[o], y[o]
    recta = y[0] + (y[-1] - y[0]) * (z - z[0]) / (z[-1] - z[0] + 1e-9)
    i = int(np.argmax(y - recta))                                # el frente mira a −y: más y = más adentro
    return float(z[i]), True


def define(c, nor, aristas, piel, huesos, fuerza=None):
    """Devuelve (coordenadas nuevas, relieve por vértice, datos del abdomen).

    huesos: posiciones (cabeza del hueso) de spine_01, spine_03, neck_01, hand_l/r, lowerarm_l/r, foot_l, clavicle_l.
    fuerza: dict(relieve=…, abdomen=…) con 1.0 = lo normal y 0 = nada.
    """
    f = dict(relieve=1.0, abdomen=1.0)
    f.update(fuerza or {})
    z = c[:, 2]
    z1, z3 = huesos["spine_01"][2], huesos["spine_03"][2]
    k = (z3 - z1) / 0.149
    zo, hallado = ombligo(c, nor, piel, z1 + 0.02 * k, z3 - 0.02 * k)

    # dónde se aplica: del cuello para abajo, sin manos ni pies; sobre el busto, apenas
    zona = 1 - _suave(huesos["neck_01"][2] - 0.04, huesos["neck_01"][2], z)
    zona *= _suave(huesos["foot_l"][2] + 0.01, huesos["foot_l"][2] + 0.05, z)
    for lado in ("l", "r"):
        mano, codo = np.asarray(huesos["hand_" + lado]), np.asarray(huesos["lowerarm_" + lado])
        eje = (mano - codo) / np.linalg.norm(mano - codo)
        a = (c - mano) @ eje
        zona *= 1 - _suave(-0.03, 0.0, a) * (np.linalg.norm(c - mano, axis=1) < 0.30)
    busto = (nor[:, 1] < 0) * _suave(z3 + 0.04 * k, z3 + 0.07 * k, z) * (1 - _suave(huesos["clavicle_l"][2] - 0.07 * k,
                                                                                    huesos["clavicle_l"][2] - 0.03 * k, z))
    zona *= 1 - 0.8 * busto * (np.abs(c[:, 0]) < 0.14 * k)
    zona = (zona * piel).astype(np.float32)

    d = relieve(c, nor, aristas, piel)
    tope = RELIEVE_MAX_MM / 1000
    mueve = np.clip(d * 0.6 * f["relieve"], -tope, tope) * zona

    frente = (nor[:, 1] < -0.2) & piel
    surco, vientre = abdomen(c[:, 0], z, zo, k, fino=False)
    mueve += (vientre * VIENTRE_MM - surco * SURCO_MM) / 1000 * frente * f["abdomen"]

    nuevo = (c + nor * mueve[:, None]).astype(np.float32)
    datos = dict(z_ombligo=round(zo, 4), ombligo_hallado=bool(hallado), escala_tronco=round(float(k), 3),
                 relieve_medio_mm=round(float(np.abs(d[zona > 0.5]).mean()) * 1000, 2),
                 desplazamiento_max_mm=round(float(np.abs(mueve).max()) * 1000, 2))
    return nuevo, (d * zona).astype(np.float32), datos
