# RLR · Clonar y mejorar: lee la ficha de una mujer y propone hijas con cambios chicos que buscan superarla — Ricardo López Reyero
"""Cada mujer es una ficha en fabrica/personas. Una hija nace con todo lo de su madre y prueba cuatro IDEAS a dosis chica.
De cada tanda siempre se produce la mejor: nota() las ordena, no frena. La última palabra es de quien ve las fotos.
Personas inventadas; ninguna es retrato de nadie."""
import json, copy, random
_RLR = "Ricardo López Reyero"
IDEAS = dict(
    quijada=dict(mandibula=(-.10, 0, .03), angulo=(-.11, 0, .04), angulo_bajo=(-.11, 0, .04), mandibula_frente=(-.09, .01, .02), mejilla_baja=(-.09, 0, 0)),
    menton=dict(menton_lado=(-.05, .02, 0), menton=(0, .04, -.02), menton_bajo=(0, .02, -.02)),
    ojos=dict(ojo_fuera=(.03, 0, .04), parpado=(0, .01, .05), parpado_fuera=(.02, 0, .04), parpado_dentro=(0, 0, .03), parpado_bajo=(0, 0, -.02)),
    nariz=dict(aleta=(-.05, 0, .01), nariz_lado=(-.03, 0, 0), nariz_punta=(0, 0, .04), nariz_base=(0, 0, .02)),
    labios=dict(arco=(.01, .03, .03), labio_sup=(0, .03, .02), labio_inf=(0, .04, -.03), labio_inf_lado=(.02, .03, -.01)),
    pomulos=dict(pomulo=(.03, .06, .06), pomulo_lado=(.02, .01, .04)),
    sonrisa=dict(comisura=(.03, -.01, .05), mejilla=(.01, .02, .02)),
    cejas=dict(ceja_medio=(0, 0, .03), ceja_fuera=(.02, 0, .04)))
CARAS = ('Jelena', 'Celeste', 'Lani', 'Etta', 'Aera', 'Grace', 'Sunita', 'Tuya')   # caras inventadas que trae el programa; dan parentesco distinto
TOPE = 1.4   # cm: lo más que se deja mover una zona contra el molde; más allá la cara deja de parecer natural


def receta(F):
    """De la ficha a lo que pide molde.crea."""
    import recetas; from taller import col
    R = recetas._clona(recetas.CUATRO); R.update(mezcla=F['mezcla'], cara=F['cara'], fuerza=1.)
    if 'piel' not in F: return R
    p, o, h, c = F['piel'], F['iris'], F['pelo'], F['cejas']; R['piel'].update(u=p['tono'], v=p['matiz'])
    R['ojos'] = dict(iris=dict(primary_color_u=o['u'], primary_color_v=o['v'], global_saturation=o['viveza'], global_tint=col(*o['luz'])), pupil=dict(dilation=1.05))
    R['pelo'].update(Melanin=h['oscuro'], Redness=h['rojizo']); R['cejas'].update(Melanin=c['oscuro'], Redness=c['rojizo']); R['maquillaje']['lips'].update(color=col(*F['labios']), opacity=.42)
    if not F.get('pecas'): R['pecas'].update(density=0., strength=0., saturation=0.)
    return R


def suma(cara, idea, dosis):
    T = {z: list(v) for z, v in cara.items()}
    for z, d in IDEAS[idea].items(): T[z] = [round(max(-TOPE, min(TOPE, a + dosis * b)), 4) for a, b in zip(T.get(z, (0, 0, 0)), d)]
    return T


def hijas(madre, version, n=4, semilla=1):
    """n hijas distintas entre sí. Todas traen un poco de otra cara para que no sea la misma mujer, y cuatro ideas. Más de 15 % de otra cara diluye lo que ya se ganó (medido)."""
    az = random.Random(f'{version}-{semilla}'); H = []
    for i in range(n):
        F = copy.deepcopy(madre); F.pop('medidas', None); q = az.sample(sorted(IDEAS), 4); F.update(version=version, madre=madre['version'], nombre='V' + version, prueba={k: round(az.uniform(1.2, 2.4), 2) for k in q})
        for k, d in F['prueba'].items(): F['cara'] = suma(F['cara'], k, d)
        otra = az.choice([x for x in CARAS if x not in madre['mezcla']]); w = round(az.uniform(.06, .14), 2); F['mezcla'] = {**{k: round(v * (1 - w), 3) for k, v in madre['mezcla'].items()}, otra: w}; H.append(F)
    return H


def distinta(madre, version, caras, aire, semilla=1, dosis=1.6):
    """Otra mujer, no una hermana: caras = {otra: peso} entran con peso fuerte y aire trae su piel, ojos, pelo y cejas. Conserva las mejoras y suma ideas para compensar lo que la mezcla diluye."""
    az = random.Random(f'{version}-{semilla}'); F = copy.deepcopy(madre); F.pop('medidas', None); F.pop('nota', None); w = sum(caras.values()); F.update(aire, version=version, madre=madre['version'], nombre='V' + version, prueba={k: round(az.uniform(.6, 1.4) * dosis, 2) for k in az.sample(sorted(IDEAS), 5)})
    for k, d in F['prueba'].items(): F['cara'] = suma(F['cara'], k, d)
    F['mezcla'] = {**{k: round(v * (1 - w), 3) for k, v in madre['mezcla'].items()}, **caras}; return F


def nota(m, madre, abuela):
    """Cuánto supera a su madre: positivo es mejor. La dirección buena no sale de memoria: es la que ya ganó de la abuela a la madre."""
    s = 0
    for k in ('quijada', 'menton', 'nariz', 'ojo_abierto', 'rasgado', 'labios'):
        d = madre[k] - abuela[k]
        if abs(d) > 1e-4: s += max(-1.5, min(1., (m[k] - madre[k]) / d))   # pasarse no suma más
    return round(s / 6 - max(0, m['disparejo_mm'] - madre['disparejo_mm']) / .5, 3)
