# RLR · Avatar versión B: una mujer original a partir de piezas MetaHuman — Ricardo López Reyero
"""Toma las piezas ya reunidas (cabeza, camisa, pantalón y manos de Ada; pelo, tenis y piel clara de Taro; piernas de la
versión A) y arma una persona nueva: piel clara, melena rubia, atlética, en camisa blanca y shorts. No es nadie real.

Los modelos MetaHuman son contenido de Epic Games: este guion sí vive en el repositorio, lo que produce NO.
Uso: python funde.py <docs/characters de metahuman-to-glb> <carpeta de trabajo de junta.py> <salida characters/ella>"""
import bpy, bmesh, json, os, shutil, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from PIL import Image

_RLR = "Ricardo López Reyero"
D, TRAB, SAL = sys.argv[-3:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from receta_ella import R

bpy.ops.wm.open_mainfile(filepath=os.path.join(TRAB, "piezas.blend"))
REF = json.load(open(os.path.join(TRAB, "ref.json")))


def suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def busca(txt, pieza):
    return next(o for o in bpy.data.objects if o.get("pieza") == pieza and txt in o.name.lower())


def lee(o, bloque=None):
    d = (bloque or o.data.vertices)
    c = np.empty(len(o.data.vertices) * 3, np.float32)
    (bloque.data if bloque else o.data.vertices).foreach_get("co", c)
    w = np.array(o.matrix_world)
    return (c.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]).astype(np.float64)


def suelta(o):
    """Deja la pieza en coordenadas del mundo, sin esqueleto, y devuelve todas sus formas {nombre: coordenadas}."""
    if o.data.shape_keys:
        f = {k.name: lee(o, k) for k in o.data.shape_keys.key_blocks}
    else:
        f = {"Basis": lee(o)}
    for m in list(o.modifiers):
        o.modifiers.remove(m)
    o.parent = None
    o.matrix_world.identity()
    return f


def guarda(o, formas):
    if o.data.shape_keys:
        for k in o.data.shape_keys.key_blocks:
            k.data.foreach_set("co", formas[k.name].astype(np.float32).ravel())
            k.value = 0.0
    o.data.vertices.foreach_set("co", formas["Basis"].astype(np.float32).ravel())
    o.data.update()


def pesos(o, nombres):
    """Suma de pesos por vértice de un conjunto de huesos."""
    idx = {g.index for g in o.vertex_groups if g.name in nombres}
    p = np.zeros(len(o.data.vertices))
    for v in o.data.vertices:
        p[v.index] = sum(g.weight for g in v.groups if g.group in idx)
    return np.clip(p, 0, 1)


def cadena(o, raiz):
    """Un hueso y todos los que cuelgan de él."""
    arm = o.find_armature()
    b = arm.data.bones[raiz]
    return {b.name} | {h.name for h in b.children_recursive}


def rota(eje, grados):
    a = np.radians(grados); c, s = np.cos(a), np.sin(a)
    return {"x": np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), "y": np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]),
            "z": np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[eje]


def uv_vert(o, mat=None):
    """Un UV por vértice (el de su primera esquina). Con `mat`, sólo los vértices de ese material (los demás, nan)."""
    me = o.data
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li)
    sale = np.full((len(me.vertices), 2), np.nan)
    if mat is not None:
        ok = np.zeros(len(me.loops), bool)
        for p in me.polygons:
            if p.material_index == mat:
                ok[list(p.loop_indices)] = True
        uv, li = uv[ok], li[ok]
    sale[li[::-1]] = uv[::-1]
    return sale


# ───────────────────────────── piezas ─────────────────────────────
cara, cejas = busca("facemesh", "ada"), busca("eyebrows", "ada")
camisa, pantalon, manos = busca("shirt", "ada"), busca("slacks", "ada"), busca("body", "ada")
pelo, tenis, cara_t = busca("hair_m", "taro"), busca("runningshoes", "taro"), busca("facemesh", "taro")
piernas = busca("cuerpo", "ella")
w_brazo = {}
for o in (camisa, manos):
    for l in "lr":
        w_brazo[o.name, l] = (pesos(o, cadena(o, "upperarm_" + l)), pesos(o, cadena(o, "lowerarm_" + l)))
uv_a, uv_t = uv_vert(cara, 0), uv_vert(cara_t, 0)
F = {o.name: suelta(o) for o in (cara, cejas, camisa, pantalon, manos, pelo, tenis, cara_t, piernas)}
base = F[cara.name]["Basis"]

# ───────────────────────────── cara ─────────────────────────────
ok = np.nonzero(np.isfinite(uv_a[:, 0]))[0]


def punto(u, v):
    """Punto de la cara que cae en (u, v) del mapa, con v contada desde arriba."""
    i = ok[np.argmin(((uv_a[ok] - (u, 1 - v)) ** 2).sum(1))]
    return base[i].copy()


P = dict(nariz=punto(.5, .455), aleta=punto(.425, .495), puente=punto(.5, .37), boca=punto(.5, .585), menton=punto(.5, .70),
         ojo=punto(.372, .385), pomulo=punto(.30, .47), comisura=punto(.415, .585))
ojos_v = {l: base[[i for p in cara.data.polygons if p.material_index == m for i in p.vertices]].mean(0) for l, m in (("l", 3), ("r", 4))}
print("REFERENCIAS", {k: v.round(4).tolist() for k, v in P.items()}, {k: v.round(4).tolist() for k, v in ojos_v.items()})


def campana(c, p, r):
    return np.exp(-((c - p) ** 2 / (2 * np.asarray(r) ** 2)).sum(1))


def esculpe(c):
    """Rasgos nuevos: el mismo campo suave se aplica a piel, ojos, dientes, pestañas y cejas, así todo sigue embonando."""
    c = c.copy(); f = R["cara"]
    w = campana(c, P["nariz"] * (0, 1, 1) + (0, .006, -.002), (.036, .020, .011))
    c[:, 0] *= 1 - f["nariz_angosta"] * w
    w = campana(c, P["puente"] * (0, 1, 1), (.007, .02, .016))
    c[:, 1] -= f["puente_mm"] / 1000 * w
    w = campana(c, P["nariz"] * (0, 1, 1), (.008, .012, .008))
    c[:, 2] += f["punta_arriba_mm"] / 1000 * w
    w = campana(c, P["boca"] * (0, 1, 1), (.030, .03, .013))
    c[:, 2] = P["boca"][2] + (c[:, 2] - P["boca"][2]) * (1 - f["labios_finos"] * w)
    c[:, 0] *= 1 + f["boca_ancha"] * w
    for l, s in (("l", 1), ("r", -1)):
        o = ojos_v[l]
        w = np.minimum(1, 1.4 * campana(c, o, (.017, .03, .014)))
        c[:, 0] = o[0] + (c[:, 0] - o[0]) * (1 + f["ojos"] * w); c[:, 2] = o[2] + (c[:, 2] - o[2]) * (1 + f["ojos"] * w)
        c[:, 1] = o[1] + (c[:, 1] - o[1]) * (1 + f["ojos"] * w)
        ext = o + (s * .016, 0, 0)
        c[:, 2] += f["rasgado_mm"] / 1000 * campana(c, ext, (.010, .03, .012))
    # mandíbula: se afina de la boca hacia abajo, sin tocar el cuello
    z0, z1 = P["boca"][2] + .025, P["menton"][2]
    w = suave(z0, z1 + .005, c[:, 2]) * suave(z1 - .045, z1 - .012, c[:, 2]) * suave(.045, -.01, c[:, 1])
    c[:, 0] *= 1 - f["mandibula"] * w
    w = sum(campana(c, P["pomulo"] * (s, 1, 1), (.018, .022, .014)) for s in (1, -1))
    c[:, 0] *= 1 + f["pomulos"] * w
    w = campana(c, P["menton"] * (0, 1, 1) + (0, .01, -.004), (.040, .05, .016))
    c[:, 0] *= 1 - f["barbilla"] * w
    # cuello un poco más fino
    zc = REF["ada"]["neck_02"][2]
    c[:, 0] *= 1 - f["cuello"] * np.exp(-((c[:, 2] - zc + .01) / .035) ** 2)
    return c


def gesto(formas, mezcla):
    """Suma un gesto leve a la forma base (y a todas las demás): cara relajada en vez de mirada fija."""
    d = sum(v * (formas[k] - formas["Basis"]) for k, v in mezcla.items() if k in formas)
    return {k: v + d for k, v in formas.items()} if not np.isscalar(d) else formas


antes_cara = base.copy()
for o in (cara, cejas):
    F[o.name] = {k: esculpe(v) for k, v in gesto(F[o.name], R["gesto"]).items()}

# ───────────────────────────── pelo ─────────────────────────────
# se lleva de la cabeza de Taro a la de Ada con la transformación que mejor empata sus dos cráneos (mismo mapa UV)
ct = F[cara_t.name]["Basis"]; okt = np.nonzero(np.isfinite(uv_t[:, 0]))[0]
kd = KDTree(len(okt))
for n, i in enumerate(okt):
    kd.insert((uv_t[i, 0], uv_t[i, 1], 0), n)
kd.balance()
zoj = ojos_v["l"][2]
craneo = [i for i in ok if antes_cara[i, 2] > zoj + .01]
par = [(i, okt[kd.find((uv_a[i, 0], uv_a[i, 1], 0))[1]]) for i in craneo[::3]]
a = antes_cara[[p[0] for p in par]]; t = ct[[p[1] for p in par]]
M, *_ = np.linalg.lstsq(np.c_[t, np.ones(len(t))], a, rcond=None)
print("empate de cráneos, error medio mm", round(float(np.abs(np.c_[t, np.ones(len(t))] @ M - a).mean() * 1000), 2))
h = np.c_[F[pelo.name]["Basis"], np.ones(len(pelo.data.vertices))] @ M
q = R["pelo"]
centro = antes_cara[craneo].mean(0)
h = centro + (h - centro) * (q["volumen"], q["volumen"], 1.0) + (0, 0, q["sube_mm"] / 1000)
z0 = zoj + q["desde"]                                       # de aquí para abajo la melena se alarga (también las capas cortas)
abajo = np.maximum(z0 - h[:, 2], 0)
zmin = h[:, 2].min(); k = (z0 - (REF["ada"]["upperarm_l"][2] - q["bajo_hombro"])) / (z0 - zmin)
t = suave(0, .12, abajo)
h[:, 2] -= abajo * (k - 1) * suave(0, .06, abajo)
frente = suave(-.02, -.07, h[:, 1])                         # mechones de adelante: se abren como cortina y dejan libre la cara
signo = np.where(h[:, 0] >= centro[0] + q["raya"], 1.0, -1.0)
claro = q["abre"] * suave(zoj + .055, zoj - .005, h[:, 2]) * frente
h[:, 0] = signo * np.sqrt(h[:, 0] ** 2 + claro ** 2)
h[:, 1] += q["atras"] * t + .035 * frente * suave(zoj + .02, zoj - .05, h[:, 2])
lej = np.abs(h[:, 0]); tope = q["ancho"]                    # las capas que se disparaban hacia afuera se recogen
h[:, 0] = np.where((lej > tope) & (h[:, 2] < zoj + .02), np.sign(h[:, 0]) * (tope + (lej - tope) * .25), h[:, 0])
F[pelo.name] = {"Basis": h}

# ───────────────────────────── brazos abajo ─────────────────────────────
for o in (camisa, manos):
    c = F[o.name]["Basis"]
    for l, s in (("l", 1), ("r", -1)):
        wb, wa = w_brazo[o.name, l]
        hombro, codo = (np.array(REF["ada"][b + l]) for b in ("upperarm_", "lowerarm_"))
        G = rota("x", R["postura"]["antebrazo"])
        c = c + wa[:, None] * ((c - codo) @ G.T + codo - c)
        G = rota("y", s * R["postura"]["brazo"])
        c = c + wb[:, None] * ((c - hombro) @ G.T + hombro - c)
    F[o.name]["Basis"] = c

# ───────────────────────────── piernas ─────────────────────────────
c = F[piernas.name]["Basis"]; nueva = c.copy()
for l, s in (("l", 1), ("r", -1)):
    de = [np.array(REF["ella"][b + l]) for b in ("thigh_", "calf_", "foot_")]
    a_ = [np.array(REF["ada"][b + l]) for b in ("thigh_", "calf_", "foot_")]
    lado = (c[:, 0] * s) >= 0
    def tramo(p, i, r):
        def marco(A, B):
            z = (B - A) / np.linalg.norm(B - A); y = np.array([0, -1., 0]); y -= z * (y @ z); y /= np.linalg.norm(y)
            return np.stack([np.cross(y, z), y, z])
        E0, E1 = marco(de[i], de[i + 1]), marco(a_[i], a_[i + 1])
        esc = np.linalg.norm(a_[i + 1] - a_[i]) / np.linalg.norm(de[i + 1] - de[i])
        return a_[i] + ((p - de[i]) @ E0.T * (r, r, esc)) @ E1
    w = suave(de[1][2] + .07, de[1][2] - .07, c[:, 2])[:, None]
    r = R["piernas"]
    n_ = (1 - w) * tramo(c, 0, r["muslo"]) + w * tramo(c, 1, r["pantorrilla"])
    e_ = (1 - r["tobillo"] * suave(.112, .072, c[:, 2]))[:, None]        # el tobillo se afina para entrar en el tenis
    n_[:, :2] = a_[2][:2] + (n_[:, :2] - a_[2][:2]) * e_
    nueva[lado] = n_[lado]
F[piernas.name] = {k: nueva.copy() for k in F[piernas.name]}
alto_pierna = c[:, 2]

# ───────────────────────────── tenis ─────────────────────────────
c = F[tenis.name]["Basis"]; e = R["tenis"]["escala"]
for l, s in (("l", 1), ("r", -1)):
    m = c[:, 0] * s > 0
    pt, pa = np.array(REF["taro"]["foot_" + l]), np.array(REF["ada"]["foot_" + l])
    c[m] = (c[m] - pt * (1, 1, 0)) * e + pa * (1, 1, 0)
F[tenis.name]["Basis"] = c


# ───────────────────────────── recortes ─────────────────────────────
def borra(o, quita, formas):
    """Quita los vértices marcados y devuelve las formas ya sin ellos."""
    if o.data.shape_keys:
        o.shape_key_clear()
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(quita)[0]], context="VERTS")
    bm.to_mesh(o.data); bm.free()
    return {"Basis": formas["Basis"][~quita]}


F[manos.name] = borra(manos, F[manos.name]["Basis"][:, 2] < .45, F[manos.name])
q = np.array([p for p in F[piernas.name]["Basis"]])
F[piernas.name] = borra(piernas, (alto_pierna > .87) | (alto_pierna < .050) | (np.abs(lee(piernas)[:, 0]) > .30), F[piernas.name])

for o in (cara, cejas, camisa, pantalon, manos, pelo, tenis, piernas):
    guarda(o, F[o.name])

# shorts: el pantalón cortado con un plano por pierna (dobladillo limpio), con vuelo y grosor
s_ = R["shorts"]
bm = bmesh.new(); bm.from_mesh(pantalon.data)
geom = lambda: bm.verts[:] + bm.edges[:] + bm.faces[:]
bmesh.ops.bisect_plane(bm, geom=geom(), plane_co=(0, 0, s_["z"]), plane_no=(0, 0, 1), clear_inner=True)
ent = REF["ada"]["thigh_l"][2]
for v in bm.verts:
    t = float(suave(ent - .03, s_["z"], np.array(v.co.z)))
    sg = 1 if v.co.x > 0 else -1
    eje = Vector((sg * .100, REF["ada"]["thigh_l"][1], v.co.z))
    v.co = eje + (v.co - eje) * (1 + s_["vuelo"] * t)
    if t > .5 and v.co.x * sg < .003: v.co.x = sg * .003
borde = [e_ for e_ in bm.edges if e_.is_boundary and all(abs(v.co.z - s_["z"]) < 1e-3 for v in e_.verts)]
r = bmesh.ops.extrude_edge_only(bm, edges=borde)
for v in [g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)]:      # vuelta del dobladillo hacia adentro
    sg = 1 if v.co.x > 0 else -1
    eje = Vector((sg * .100, REF["ada"]["thigh_l"][1], v.co.z)); v.co = eje + (v.co - eje) * .95; v.co.z += .012
bm.to_mesh(pantalon.data); bm.free()

# proporción: piernas y torso más largos (todo lo de arriba sube parejo)
piezas = (cara, cejas, camisa, pantalon, manos, pelo, tenis, piernas)
for o in piezas:
    fs = {k.name: k.data for k in o.data.shape_keys.key_blocks} if o.data.shape_keys else {}
    for d in [o.data.vertices] + list(fs.values()):
        c = np.empty(len(o.data.vertices) * 3, np.float32); d.foreach_get("co", c); c = c.reshape(-1, 3)
        if o is camisa:                                       # cintura más marcada
            w = np.exp(-((c[:, 2] - 1.02) / .07) ** 2) * suave(.24, .17, np.abs(c[:, 0]))
            c[:, 0] *= 1 - R["proporcion"]["cintura"] * w
        if o is manos:                                        # las manos no se estiran: suben lo mismo que la muñeca
            c[:, 2] += R["proporcion"]["alarga"] * .92
        else:
            c[:, 2] += R["proporcion"]["alarga"] * np.clip((c[:, 2] - .10) / .75, 0, 1)
        d.foreach_set("co", c.ravel())
    o.data.update()


# el pelo no atraviesa la cara ni la camisa
def arbol(o):
    return BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])


arboles = [(arbol(camisa), .008), (arbol(cara), .003)]
ar_ = np.empty(len(pelo.data.edges) * 2, np.int32); pelo.data.edges.foreach_get("vertices", ar_); ar_ = ar_.reshape(-1, 2)
hp = np.empty(len(pelo.data.vertices) * 3, np.float32); pelo.data.vertices.foreach_get("co", hp); hp = hp.reshape(-1, 3).astype(np.float64)
grado = np.maximum(np.bincount(ar_.ravel(), minlength=len(hp)), 1)[:, None]
hp0 = hp.copy()
for vuelta in range(5):                                     # se aparta y se reparte el empujón por el mechón, para que no se quiebre
    d_ = np.zeros_like(hp)
    for i_, v in enumerate(hp):
        for ar, hol in arboles:
            p, nrm, _, dist = ar.find_nearest(v + d_[i_], .05)
            if p is not None:
                f_ = (Vector(v + d_[i_]) - p).dot(nrm)
                if f_ < hol: d_[i_] += np.array(nrm) * (hol - f_)
    if vuelta < 4:
        for _ in range(12):
            m_ = np.zeros_like(d_); np.add.at(m_, ar_[:, 0], d_[ar_[:, 1]]); np.add.at(m_, ar_[:, 1], d_[ar_[:, 0]])
            d_ = np.where(np.abs(d_).sum(1, keepdims=True) > 1e-6, .5 * d_ + .5 * m_ / grado, m_ / grado)
    hp += d_
pelo.data.vertices.foreach_set("co", hp.astype(np.float32).ravel()); pelo.data.update()
# los mechones que hubo que mover demasiado quedaban tirados sobre la camisa: se quitan enteros
grupo = np.arange(len(hp))
while True:
    m_ = np.minimum(grupo[ar_[:, 0]], grupo[ar_[:, 1]]); g_ = grupo.copy()
    np.minimum.at(g_, ar_[:, 0], m_); np.minimum.at(g_, ar_[:, 1], m_)
    if (g_ == grupo).all(): break
    grupo = g_
lejos = np.zeros(len(hp)); np.maximum.at(lejos, grupo, np.linalg.norm(hp - hp0, axis=1))
fuera = lejos[grupo] > R["pelo"]["suelta_mm"] / 1000
print("mechones quitados: vértices", int(fuera.sum()), "de", len(hp))
borra(pelo, fuera, {"Basis": hp})

# ───────────────────────────── piel ─────────────────────────────
TEX = os.path.join(SAL, "textures"); os.makedirs(TEX, exist_ok=True)
for n in ("taro", "ada"):                                   # las de Ada al final: si se llaman igual, mandan ellas
    shutil.copytree(os.path.join(D, n, "textures"), TEX, dirs_exist_ok=True)
lin = lambda s: np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= .0031308, l * 12.92, 1.055 * np.clip(l, 0, None) ** (1 / 2.4) - .055)
OBJ = lin(np.array(R["piel"]["tono"]))


def abre(im):
    n = im.size
    a = np.empty(n[0] * n[1] * 4, np.float32); im.pixels.foreach_get(a)
    a = a.reshape(n[1], n[0], 4)[::-1, :, :3]
    return np.clip(a, 0, 1).astype(np.float64)


def borroso(a, r):
    """Desenfoque gaussiano por canal (con las orillas repetidas), sin perder precisión."""
    m = int(3 * r); k = np.exp(-np.arange(-m, m + 1) ** 2 / (2.0 * r * r)); k /= k.sum()
    for eje in (0, 1):
        n = a.shape[eje]
        b = np.pad(a, [(m, m) if i == eje else (0, 0) for i in range(3)], mode="edge")
        L_ = n + 4 * m
        fr = np.fft.rfft(b, L_, axis=eje) * np.fft.rfft(k, L_).reshape([-1 if i == eje else 1 for i in range(3)])
        a = np.take(np.fft.irfft(fr, L_, axis=eje), np.arange(2 * m, 2 * m + n), axis=eje)
    return a


def color_de(o, mat=0):
    m = o.data.materials[mat]
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    cola = [n.inputs["Base Color"]]
    while cola:
        e_ = cola.pop()
        for l in e_.links:
            if l.from_node.type == "TEX_IMAGE":
                return l.from_node
            cola += [i for i in l.from_node.inputs if i.is_linked]


def pon(nodo, a, nombre):
    ruta = os.path.join(TEX, nombre + ".png")
    Image.fromarray((np.clip(srgb(a), 0, 1) * 255 + .5).astype(np.uint8)).save(ruta)
    im = bpy.data.images.load(ruta); im.name = nombre; nodo.image = im


# cara: la de Taro, a 2K, con el tono emparejado; se conservan labios, párpados, orejas y poros
a = lin(abre(color_de(cara_t).image))
a = np.stack([np.asarray(Image.fromarray(a[..., i].astype(np.float32)).resize((2048, 2048), Image.LANCZOS)) for i in range(3)], -1).clip(1e-4)
yy, xx = np.mgrid[0:2048, 0:2048] / 2048.0
elipse = lambda cx, cy, rx, ry, d=.35: suave(1 + d, 1 - d, np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))
labios = elipse(.5, .588, .088, .040, .12)
rasgos = np.maximum.reduce([labios, elipse(.458, .507, .020, .016), elipse(.542, .507, .020, .016), elipse(.158, .47, .05, .10), elipse(.842, .47, .05, .10)])[..., None]
ojera = np.maximum(elipse(.375, .385, .075, .035), elipse(.625, .385, .075, .035))[..., None]
fondo = borroso(a, 46); fino = a / fondo
y_f = fino.mean(-1, keepdims=True); fino = y_f + (fino - y_f) * .6
piel = OBJ * fino ** .8 * (fondo / OBJ) ** (.08 + .05 * ojera)
gris = a.mean(-1, keepdims=True) * (a[1100:1300, 700:860].mean((0, 1)) / a[1100:1300, 700:860].mean())
orig = (.35 * a + .65 * gris) * (OBJ / fondo[1100:1300, 700:860].mean((0, 1)))      # sin el verdor de adentro de la nariz
piel = piel * (1 - rasgos) + orig * rasgos
L = R["maquillaje"]
tl = lin(np.array(L["labios"])); lb = (a / a[int(.588 * 2048) - 40:int(.588 * 2048) + 40, 940:1100].mean((0, 1)))
piel = piel * (1 - labios[..., None] * L["labios_fuerza"]) + (tl * lb ** .7) * labios[..., None] * L["labios_fuerza"]
rub = np.maximum(elipse(.31, .50, .085, .055, .9), elipse(.69, .50, .085, .055, .9))[..., None] * L["rubor"]
piel = piel * (1 - rub * (1 - np.array([1.0, .62, .60])))
lin_oj = np.maximum(elipse(.372, .388, .062, .014, .6), elipse(.628, .388, .062, .014, .6))[..., None] * L["parpado"]
piel = piel * (1 - lin_oj * (1 - np.array([.60, .52, .47])))
pon(color_de(cara), piel, "ella_cara")

# manos: la textura de Ada llevada al tono nuevo (mismo detalle, menos contraste)
nodo = color_de(manos); a = lin(abre(nodo.image)).clip(1e-4)
f_ = borroso(a, 30); y = (a / f_).mean(-1, keepdims=True)
pon(nodo, OBJ * y ** .55 * (f_.mean(-1, keepdims=True) / np.median(f_.mean(-1))) ** .15, "ella_manos")

# piernas: su textura llevada al mismo tono
nodo = color_de(piernas); a = lin(abre(nodo.image)).clip(1e-4)
u = uv_vert(piernas); u = u[np.isfinite(u[:, 0])]
px = a[np.clip(((1 - u[:, 1]) * a.shape[0]).astype(int), 0, a.shape[0] - 1), np.clip((u[:, 0] * a.shape[1]).astype(int), 0, a.shape[1] - 1)]
med = np.median(px[px.sum(1) > .3], 0)
f_ = borroso(a, 24)
pon(nodo, OBJ * (a / f_) * (f_ / med) ** .55, "ella_piernas")
piernas.data.materials[0].name = "ella_piernas"

# ───────────────────────────── salida ─────────────────────────────
for o in list(bpy.data.objects):
    if o not in piezas:
        bpy.data.objects.remove(o)
for o in piezas:
    o.vertex_groups.clear()
bpy.ops.export_scene.gltf(filepath=os.path.join(SAL, "ella.glb"), export_format="GLB", export_morph_normal=False, export_animations=False,
                          export_skins=False, export_image_format="AUTO")
mats = [m for n in ("ada", "taro") for m in json.load(open(os.path.join(D, n, "mh_materials.json")))["materials"]]
hay = {m.name for o in piezas for m in o.data.materials if m}
sale = []
for m in mats:
    if m["material_name"] in hay:
        for clave, cambios in R["materiales"].items():
            if clave in m["material_name"]:
                m["params"].update(cambios)
        sale.append(m)
json.dump(dict(character_id="ella", version="1", materials=sale), open(os.path.join(SAL, "mh_materials.json"), "w"))
print("LISTO", round(os.path.getsize(os.path.join(SAL, "ella.glb")) / 1e6, 1), "MB; materiales", len(sale), "sin receta", sorted(hay - {m["material_name"] for m in sale}))
