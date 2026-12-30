# RLR · Avatar — Ricardo López Reyero
"""Cabello hecho con código: mechones que nacen del cuero cabelludo y caen por su peso.

En vez de una cáscara con una foto pegada (el «casco» de la base), aquí cada mechón:
  1. nace en un punto del cuero cabelludo (dentro de la línea de nacimiento, ver `peso_cuero`),
  2. se peina hacia su lado de la raya,
  3. cae por gravedad, resbalando sobre la cabeza, el cuello y los hombros sin atravesarlos,
  4. se vuelve una tira fina con hebras dibujadas (ver `textura`), y
  5. se cuelga del esqueleto (cabeza arriba, cuello y espalda abajo).

Lo usa `construye.py` cuando la receta dice `pelo=dict(tipo="hebras", ...)`:
  largo_m      hasta dónde llega, medido hacia abajo desde los ojos (0.30 = a los hombros)
  raya         corrimiento de la raya en metros (0 = al centro; + = del lado izquierdo de ella)
  mechones     cuántas tiras (más = más tupido y más pesado el archivo)
  onda         0 = lacio, 1 = ondulado
  tono         nombre de `texturas.PELO`
"""
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageFilter

import texturas as T

_RLR = "Ricardo López Reyero"

SEG = 18                 # tramos por mechón
T_HEBRA = np.linspace(0, 1, SEG + 1) ** 1.35            # más tramos cerca de la raíz, que es donde el pelo da la vuelta


def _curva(p, veces=2):
    """Redondea una línea quebrada (corte de esquinas de Chaikin): el pelo no tiene codos."""
    for _ in range(veces):
        a, b = p[:-1], p[1:]
        m = np.empty((2 * len(a), 3), p.dtype)
        m[0::2], m[1::2] = 0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b
        p = np.vstack([p[:1], m, p[-1:]])
    return p
COLUMNAS, FILAS = 4, 2   # mosaico de la textura: 4 densidades × (afuera, adentro)
# Línea de nacimiento vista desde el centro del cráneo: ángulo alrededor (0° = frente, 180° = nuca) → elevación mínima.
# El primer valor se cambia por la elevación real del triquion de cada cara.
# Medido en la cabeza de la base: la oreja queda a 85–100° y de −5° a −28°; la cola de la ceja a 42°.
NACIMIENTO = [(0, None), (30, -2), (42, -8), (50, 2), (56, -8), (64, -26), (76, -28), (82, -8), (88, -3), (100, -4), (112, -14),
              (125, -28), (150, -34), (180, -36)]


def _centro(h):
    """Centro aproximado del cráneo, a partir de los ojos."""
    o = (np.asarray(h["ojo_i"], np.float64) + np.asarray(h["ojo_d"], np.float64)) / 2
    return np.array([0.0, o[1] + 0.088, o[2] + 0.022])


def peso_cuero(p, h):
    """Qué tanto cuero cabelludo es cada punto (0 = piel, 1 = cuero). La orilla es suave: así nace el pelo de verdad."""
    C = _centro(h)
    v = np.asarray(p, np.float64) - C
    r = np.linalg.norm(v, axis=1) + 1e-9
    acim = np.degrees(np.arctan2(np.abs(v[:, 0]), -v[:, 1]))
    elev = np.degrees(np.arcsin(np.clip(v[:, 2] / r, -1, 1)))
    t = np.asarray(h["triquion"], np.float64) - C
    e0 = float(np.degrees(np.arcsin(t[2] / np.linalg.norm(t))))
    xs = [a for a, _ in NACIMIENTO]
    ys = [e0 if e is None else (e0 + e if a < 45 else e) for a, e in NACIMIENTO]      # hasta la sien va atado al triquion
    lim = np.interp(acim, xs, ys)
    # ninguna línea de nacimiento es recta: ondula un poco y baja en pico al centro de la frente
    lim += 1.8 * np.sin(np.radians(acim * 7.0)) + 1.1 * np.sin(np.radians(acim * 17.0) + 1.0) - 2.5 * np.exp(-(acim / 9.0) ** 2)
    return T._suave(lim - 6.0, lim + 3.0, elev).astype(np.float32)


def textura(ruta, tono, semilla=11, tam=1024):
    """Mosaico de hebras: 4 columnas de más tupida a más rala; la fila de abajo es la misma pero en sombra (capas de adentro)."""
    rng = np.random.default_rng(semilla)
    osc, med, luz = (np.asarray(c, np.float32) for c in T.PELO[tono])
    ancho, alto = tam // COLUMNAS, tam // FILAS
    rgb = np.zeros((tam, tam, 3), np.float32)
    alfa = np.zeros((tam, tam), np.float32)
    v = np.linspace(0, 1, alto, dtype=np.float32)
    for col, (n, grosor, corto) in enumerate([(150, 1.25, 0.10), (95, 1.10, 0.30), (48, 0.95, 0.85), (16, 0.85, 0.95)]):
        suma_a = np.zeros((alto, ancho), np.float32)
        suma_c = np.zeros((alto, ancho, 3), np.float32)
        for _ in range(n):
            x0 = rng.uniform(0.04, 0.96) * ancho
            x = (x0 + rng.normal(0, 3.0 + 3.0 * col) * np.sin(v * rng.uniform(1.5, 5.0 + 2 * col) + rng.uniform(0, 6.3))
                 + (rng.uniform(-1, 1) * 10.0) * v ** 2)                                  # se abre hacia la punta
            fin = 1.0 if rng.random() > corto else rng.uniform(0.35, 0.92)                # no todas las hebras llegan a la punta
            a = rng.uniform(0.55, 1.0) * T._suave(0.0, 0.03, v) * (1 - T._suave(fin - 0.10, fin, v)) * (1 - 0.45 * v ** 3)
            t = rng.random()
            t = 0.35 + 0.65 * t
            c = (osc * (1 - t) + med * t) * rng.uniform(0.85, 1.35) + luz * (0.22 * rng.random() ** 3)
            g = grosor * rng.uniform(0.7, 1.4)
            for dx in (-2, -1, 0, 1, 2):
                xi = np.floor(x).astype(int) + dx
                w = np.exp(-((xi + 0.5 - x) / g) ** 2) * a
                ok = (xi >= 0) & (xi < ancho)
                np.add.at(suma_a, (np.arange(alto)[ok], xi[ok]), w[ok])
                np.add.at(suma_c, (np.arange(alto)[ok], xi[ok]), w[ok, None] * c[None, :])
        color = suma_c / np.maximum(suma_a, 1e-4)[..., None]
        color[suma_a < 1e-3] = med * 0.8                                                    # sin orillas negras al filtrar
        color *= (0.80 + 0.30 * v)[:, None, None]                                           # raíz más oscura, puntas más claras
        cob = 1 - np.exp(-1.6 * suma_a)
        for fila in range(FILAS):
            ys, xs = slice(fila * alto, (fila + 1) * alto), slice(col * ancho, (col + 1) * ancho)
            rgb[ys, xs] = color * (1.0 if fila == 0 else 0.68)
            alfa[ys, xs] = cob
    im = np.dstack([np.clip(rgb, 0, 1), np.clip(alfa, 0, 1)])
    Image.fromarray((im * 255).astype(np.uint8), "RGBA").save(ruta)
    return ruta


def pinta_cuero(ruta_piel, mascara, tono, ruta_orm=None, semilla=5):
    """Tiñe el cuero cabelludo en la textura de la piel: entre mechón y mechón se ve pelo, no piel, y la orilla nace difusa."""
    osc, med, _ = (np.asarray(c, np.float32) for c in T.PELO[tono])
    piel = np.asarray(Image.open(ruta_piel).convert("RGB"), np.float32) / 255.0
    m = Image.fromarray((np.clip(mascara, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    m = np.asarray(m.resize(piel.shape[1::-1], Image.BILINEAR), np.float32) / 255.0
    rng = np.random.default_rng(semilla)
    grano = rng.random(piel.shape[:2]).astype(np.float32)
    # la orilla nace difusa: el pelo de la frente y las sienes es ralo y deja ver la piel (a puntitos parecía rapado)
    k = piel.shape[0] / 2048.0
    ms = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9 * k)), np.float32) / 255.0
    gs = np.asarray(Image.fromarray((grano * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2 * k)), np.float32) / 255.0
    a = np.clip(T._suave(0.18, 0.92, ms) ** 1.25 * (0.84 + 0.32 * (gs - 0.5) * 4 * (ms < 0.9)), 0, 1)[..., None]
    raiz = (osc * 0.6 + med * 0.4) * (0.85 + 0.3 * grano[..., None])
    Image.fromarray((np.clip(piel * (1 - a * 0.94) + raiz * a * 0.94, 0, 1) * 255).astype(np.uint8), "RGB").save(ruta_piel)
    if ruta_orm and os.path.exists(ruta_orm):                 # el cuero no brilla como la piel de la frente
        orm = np.asarray(Image.open(ruta_orm).convert("RGB"), np.float32) / 255.0
        mo = np.asarray(Image.fromarray((a[..., 0] * 255).astype(np.uint8)).resize(orm.shape[1::-1], Image.BILINEAR), np.float32) / 255.0
        orm[..., 1] = orm[..., 1] * (1 - mo) + 0.92 * mo
        Image.fromarray((np.clip(orm, 0, 1) * 255).astype(np.uint8), "RGB").save(ruta_orm)


def crea(cuerpo, rig, c, h, rec, caras_cuerpo):
    """Devuelve el objeto `pelo` (malla de tiras con pesos al esqueleto). `c` = coordenadas del cuerpo; `caras_cuerpo` = sus polígonos de piel."""
    P = rec["pelo"]
    rng = np.random.default_rng(P.get("semilla", 7))
    C = _centro(h)
    z_ojos = float((h["ojo_i"][2] + h["ojo_d"][2]) / 2)
    z_menton, z_frente = float(h["menton"][2]), float(h["glabela"][2])
    y_oreja = C[1] - 0.005
    y_sien = float((h["ojo_i"][1] + h["ojo_d"][1]) / 2) + 0.045
    z_corte = z_ojos - P.get("largo_m", 0.34)
    raya, onda = P.get("raya", 0.012), P.get("onda", 0.15)
    # choca con cabeza, cuello y tronco, no con los brazos (en reposo están abiertos y el pelo se iría por encima de ellos)
    gi = {g.index for g in cuerpo.vertex_groups if any(t in g.name for t in ("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky"))}
    es_brazo = np.array([sum(g.weight for g in v.groups if g.group in gi) > 0.75 for v in cuerpo.data.vertices])
    arbol = BVHTree.FromPolygons([Vector(v.tolist()) for v in c], [f for f in caras_cuerpo if not any(es_brazo[i] for i in f)])
    x_hombro = abs(float((rig.matrix_world @ rig.data.bones["upperarm_l"].head_local).x))
    y_tronco = float((rig.matrix_world @ rig.data.bones["spine_03"].head_local).y)

    # ── 1. raíces: puntos al azar sobre los triángulos del cuero, más tupido en la orilla y en la raya ──
    w = peso_cuero(c, h)
    tris = []
    for f in caras_cuerpo:
        if min(w[i] for i in f) > 0.35 and max(c[i][2] for i in f) > z_menton - 0.06:
            tris += [(f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1)]
    tris = np.array(tris, int)
    A, B, D = c[tris[:, 0]], c[tris[:, 1]], c[tris[:, 2]]
    area = np.linalg.norm(np.cross(B - A, D - A), axis=1) / 2
    n = P.get("mechones", 620)
    cual = rng.choice(len(tris), n, p=area / area.sum())
    u, v = rng.random(n), rng.random(n)
    fuera = u + v > 1
    u[fuera], v[fuera] = 1 - u[fuera], 1 - v[fuera]
    raices = A[cual] + (B[cual] - A[cual]) * u[:, None] + (D[cual] - A[cual]) * v[:, None]
    nor = np.cross(B[cual] - A[cual], D[cual] - A[cual])
    nor /= np.linalg.norm(nor, axis=1)[:, None] + 1e-12
    nor[np.einsum("ij,ij->i", nor, raices - C) < 0] *= -1

    orilla = np.array([i for i, t in enumerate(tris) if 0.12 < w[t].mean() < 0.8 and c[t, 1].mean() < C[1] + 0.01 and c[t, 2].mean() > z_ojos], int)
    n_pelusa = P.get("pelusa", 150) if len(orilla) else 0
    if n_pelusa:
        cq = orilla[rng.integers(0, len(orilla), n_pelusa)]
        uq, vq = rng.random(n_pelusa) * 0.5, rng.random(n_pelusa) * 0.5
        raices = np.vstack([raices, A[cq] + (B[cq] - A[cq]) * uq[:, None] + (D[cq] - A[cq]) * vq[:, None]])
        nq = np.cross(B[cq] - A[cq], D[cq] - A[cq])
        nq /= np.linalg.norm(nq, axis=1)[:, None] + 1e-12
        nq[np.einsum("ij,ij->i", nq, raices[n:] - C) < 0] *= -1
        nor = np.vstack([nor, nq])
    es_pelusa = np.arange(n + n_pelusa) >= n
    n += n_pelusa

    # ── 2. cada mechón crece: se peina, cae y resbala sobre el cuerpo ──
    paso = 0.022
    atras_todo = P.get("caida") == "atras"                  # el pelo cae por detrás de los hombros y deja limpio el frente
    capa = rng.random(n)                                    # 0 = pegado al cráneo, 1 = capa de afuera
    capa[es_pelusa] = 0.45
    hebras, radios = [], []
    for k in range(n):
        p, nr = raices[k].astype(np.float64), nor[k].astype(np.float64)
        lado = 1.0 if p[0] >= raya else -1.0
        frente = float(T._suave(C[1] - 0.02, C[1] - 0.09, np.array([p[1]]))[0])          # 1 = sobre la frente
        atras = float(T._suave(C[1] + 0.005, C[1] + 0.06, np.array([p[1]]))[0])          # 1 = nuca: ahí no hay raya, cae derecho
        peinado = np.array([lado * 0.8 * (1 - 0.85 * atras), 0.45 - 0.15 * frente, -0.25 - 0.5 * atras])                    # hacia su lado de la raya y un poco atrás
        d = peinado - nr * (peinado @ nr)
        d = d / (np.linalg.norm(d) + 1e-9) + nr * (0.03 + 0.20 * frente)                 # la raíz se levanta antes de caer: da cuerpo
        d /= np.linalg.norm(d) + 1e-9
        sep = 0.003 + 0.011 * capa[k]
        p = p + nr * sep
        pts, fase, amp = [p.copy()], rng.uniform(0, 6.3), onda * rng.uniform(0.5, 1.2)
        z_fin = z_corte + rng.normal(0, 0.018) + 0.05 * (rng.random() < 0.18)             # capas: unas más cortas
        pasos = int(rng.integers(3, 6)) if es_pelusa[k] else 60
        suelto = rng.uniform(-0.004, 0.012)                                               # cada mechón enmarca la cara a su manera: orilla desflecada
        for i in range(pasos):
            rig_ = 0.24 + 0.12 * min(i / 6, 1)                                            # el pelo cede a su peso
            d = d * (1 - rig_) + np.array([0, 0, -1.0]) * rig_ + rng.normal(0, 0.035, 3)
            if amp:
                d += np.array([np.cos(fase + i * 0.9), np.sin(fase + i * 0.9), 0]) * amp * 0.22
            d /= np.linalg.norm(d)
            q = p + d * paso
            loc, nrm, _, dist = arbol.find_nearest(Vector(q))
            if loc is not None:
                nrm = np.array(nrm)
                dentro = (q - np.array(loc)) @ nrm < 0
                margen = sep + (0.007 if q[2] < z_menton - 0.05 else 0.0)                  # sobre los hombros va la ropa
                if dentro or dist < margen:
                    q = np.array(loc) + nrm * margen
                    if nrm[2] > 0.35 and q[2] < z_menton - 0.03:                           # cayó sobre el hombro: resbala al pecho o a la espalda
                        q[1] += (1.0 if (atras_todo or q[1] >= y_tronco) else -1.0) * (0.016 if atras_todo else 0.012)
                        q[0] -= np.sign(q[0]) * 0.006
            if q[2] < z_menton - 0.06 and abs(q[0]) > x_hombro - 0.015:                    # no se abre más allá de los hombros
                q[0] = np.sign(q[0]) * (x_hombro - 0.015)
            # el pelo enmarca la cara, no la tapa
            if z_menton - 0.03 < q[2] < z_frente + 0.012 and q[1] < y_oreja - 0.01:
                ancho_cara = 0.070 + suelto + 0.006 * capa[k] + 0.03 * float(T._suave(z_menton + 0.02, z_menton - 0.03, np.array([q[2]]))[0])
                if abs(q[0]) < ancho_cara:
                    q[0] = (lado if abs(q[0]) < 0.01 else np.sign(q[0])) * ancho_cara
                q[1] = max(q[1], y_sien)                                                   # y tampoco se viene delante del pómulo
            d = (q - p) / (np.linalg.norm(q - p) + 1e-9)
            p = p + d * paso
            pts.append(p.copy())
            if p[2] < z_fin:
                break
        pts = np.array(pts)
        if len(pts) < 4:
            continue
        pts = _curva(pts)
        largo = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        hebras.append(np.stack([np.interp(T_HEBRA * largo[-1], largo, pts[:, j]) for j in range(3)], 1))   # mismo número de tramos para todos
        radios.append(k)

    # ── 3. cada mechón se vuelve una tira; las normales salen «infladas» para que la luz lo lea como volumen ──
    verts, normales, uvs, caras, z_rel = [], [], [], [], []
    for pts, k in zip(hebras, radios):
        tan = np.gradient(pts, axis=0)
        tan /= np.linalg.norm(tan, axis=1)[:, None] + 1e-9
        afuera = np.empty_like(pts)
        for i, q in enumerate(pts):
            loc, nrm, _, dist = arbol.find_nearest(Vector(q))
            radial = np.array([q[0], q[1] - C[1], 0.0]) if q[2] < z_menton else q - C
            radial /= np.linalg.norm(radial) + 1e-9
            afuera[i] = radial if (loc is None or dist > 0.05) else 0.6 * np.array(nrm) + 0.4 * radial
        afuera /= np.linalg.norm(afuera, axis=1)[:, None] + 1e-9
        lado_v = np.cross(tan, afuera)
        lado_v /= np.linalg.norm(lado_v, axis=1)[:, None] + 1e-9
        giro = rng.normal(0, 0.45)                                                         # no todas las tiras miran igual
        lado_v = lado_v * np.cos(giro) + afuera * np.sin(giro)
        t = T_HEBRA
        w0 = rng.uniform(0.016, 0.030) * (1.0 + 0.3 * capa[k]) * (0.6 if es_pelusa[k] else 1.0)
        ancho = w0 * (0.55 + 0.45 * T._suave(0.0, 0.25, t)) * (1 - 0.2 * t)
        col = int(np.clip(rng.choice([0, 0, 0, 1, 1, 1]) + (1 if capa[k] > 0.85 else 0), 0, COLUMNAS - 1))
        fila = 0 if capa[k] > 0.35 else 1
        if es_pelusa[k]:
            col = int(rng.choice([2, 2, 3]))
        u0, u1 = col / COLUMNAS + 0.004, (col + 1) / COLUMNAS - 0.004
        if rng.random() < 0.5:
            u0, u1 = u1, u0
        base = len(verts)
        for i in range(SEG + 1):
            for sg, uu in ((-0.5, u0), (0.5, u1)):
                verts.append(pts[i] + lado_v[i] * ancho[i] * sg)
                normales.append(afuera[i] * 0.85 + lado_v[i] * sg * 0.5)
                uvs.append((uu, 1 - (fila + 0.004 + 0.992 * t[i]) / FILAS))
                z_rel.append(pts[i][2])
        for i in range(SEG):
            a = base + 2 * i
            caras.append((a, a + 1, a + 3, a + 2))
    verts, normales = np.array(verts, np.float32), np.array(normales, np.float32)
    normales /= np.linalg.norm(normales, axis=1)[:, None] + 1e-9

    me = bpy.data.meshes.new("pelo")
    me.from_pydata(verts.tolist(), [], caras)
    capa_uv = me.uv_layers.new(name="UVMap")
    lu = np.array(uvs, np.float32)[[l.vertex_index for l in me.loops]]
    capa_uv.data.foreach_set("uv", lu.ravel())
    for pol in me.polygons:
        pol.use_smooth = True
    me.normals_split_custom_set_from_vertices(normales.tolist())
    me.update()
    obj = bpy.data.objects.new("pelo", me)
    bpy.context.scene.collection.objects.link(obj)

    # ── 4. pesos: arriba del mentón manda la cabeza; hacia abajo se reparte con el cuello y la espalda alta ──
    z = np.array(z_rel)
    z_hombro = float((rig.matrix_world @ rig.data.bones["upperarm_l"].head_local).z)
    a_cab = T._suave(z_menton - 0.07, z_menton + 0.01, z)
    a_esp = (1 - a_cab) * T._suave(z_hombro + 0.07, z_hombro - 0.03, z)
    pesos = {"head": a_cab, "neck_01": 1 - a_cab - a_esp, "spine_03": a_esp}
    for nombre, arr in pesos.items():
        g = obj.vertex_groups.new(name=nombre)
        for i, val in enumerate(arr):
            if val > 0.004:
                g.add([i], float(val), "REPLACE")
    obj.parent = rig
    mod = obj.modifiers.new("Armature", "ARMATURE")
    mod.object = rig
    return obj, dict(mechones=len(hebras), triangulos=len(caras) * 2)


def ruta_textura(dirtex, nombre):
    return os.path.join(dirtex, nombre + "_pelo.png")
