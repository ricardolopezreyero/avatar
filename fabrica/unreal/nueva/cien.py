# RLR · Inventa las fichas de muchas mujeres de una vez, todas distintas entre sí — Ricardo López Reyero
"""python3 cien.py CARPETA_DE_FICHAS SALIDA/ [de] [a]     → 5.7.json … 5.100.json    (de 5.1 a 5.50 huéspedes; de 5.51 a 5.100, equipo)
Cada una sale de una FAMILIA (de qué caras inventadas viene, piel, pelo y ojos que le van) y de cuánto se aplica cada mejora de la 5.2 en su
quijada, nariz, ojos y labios: por eso cambia la forma de la cara y no sólo el color. El sorteo es fijo: la misma versión siempre da la misma mujer.
Personas inventadas; ninguna es retrato de nadie."""
import json, random, sys, os, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mujeres
_RLR = "Ricardo López Reyero"
# pelo: melanina y rojo en Unreal (para cejas y nacimiento) y su color en el navegador, de raíz a punta
PELO = dict(
    negro=(.97, .05, (.003, .003, .0035), (.012, .011, .013), .6), azabache=(.95, .15, (.0035, .0025, .002), (.02, .013, .010), .7), cafe=(.86, .25, (.004, .0025, .002), (.03, .016, .010), .8),
    chocolate=(.80, .34, (.0055, .003, .002), (.066, .034, .018), .8), castano=(.62, .32, (.014, .008, .005), (.115, .062, .032), .9), avellana=(.50, .30, (.028, .017, .010), (.185, .110, .060), .95),
    cobrizo=(.52, .75, (.030, .011, .005), (.235, .085, .030), .9), pelirrojo=(.40, .95, (.060, .018, .007), (.330, .100, .032), .9), caoba=(.72, .70, (.012, .004, .003), (.110, .030, .018), .8),
    miel=(.34, .34, (.065, .038, .020), (.330, .205, .105), 1.), rubio=(.20, .30, (.130, .080, .042), (.460, .320, .180), 1.), platino=(.08, .10, (.230, .180, .125), (.640, .530, .390), .9), mechas=(.62, .30, (.016, .009, .006), (.330, .205, .110), 1.1))
IRIS = dict(cafe=(.30, .62, 1.1, 1.2, (92, 62, 36), (74, 46, 26)), oscuro=(.25, .70, 1., 1., (62, 42, 30), (46, 30, 22)), miel=(.42, .45, 1.2, 1.5, (142, 96, 46), (118, 74, 34)), avellana=(.55, .45, 1.2, 1.5, (120, 104, 62), (112, 76, 38)),
            verde=(.66, .38, 1.3, 1.6, (98, 122, 84), (118, 110, 66)), azul=(.86, .30, 1.4, 1.6, (92, 110, 122), (112, 118, 112)), gris=(.80, .22, 1., 1.6, (112, 120, 124), (124, 122, 112)))
# caras de las que puede venir (y con cuánto peso), tono de piel de claro a oscuro, y pelo y ojos que le van
FAMILIAS = dict(
    latina=(dict(Celeste=1, Lani=.8, Ada=.6, Vivian=.6, Sunita=.4), (.26, .48), 'azabache cafe chocolate castano mechas', 'cafe cafe oscuro miel avellana'),
    mestiza=(dict(Lani=1, Tuya=.5, Celeste=.8, Zuri=.4), (.40, .60), 'negro azabache cafe chocolate', 'oscuro cafe miel'),
    mediterranea=(dict(Vivian=1, Ada=.9, Jelena=.6, Celeste=.5), (.18, .34), 'cafe chocolate castano avellana caoba', 'cafe avellana verde miel'),
    nordica=(dict(Grace=1, Etta=.9, Jelena=.7), (.04, .16), 'rubio platino miel avellana', 'azul gris verde'),
    europea=(dict(Etta=1, Jelena=.8, Vivian=.7, Grace=.6), (.08, .24), 'castano avellana miel chocolate mechas', 'azul verde avellana cafe gris'),
    pelirroja=(dict(Grace=.8, Etta=1, Ada=.5), (.03, .14), 'pelirrojo cobrizo cobrizo', 'verde azul miel'),
    oriental=(dict(Aera=1, Aoi=1, Tuya=.6), (.10, .26), 'negro azabache cafe', 'oscuro cafe'),
    hindu=(dict(Sunita=1, Asha=.5, Vivian=.4), (.42, .62), 'negro azabache cafe', 'oscuro cafe miel'),
    africana=(dict(Zuri=1, Asha=1, Lani=.3), (.62, .86), 'negro azabache cafe', 'oscuro cafe'),
    caribena=(dict(Zuri=.8, Celeste=.8, Asha=.5), (.50, .70), 'negro cafe chocolate mechas', 'cafe miel oscuro'))
ORDEN = ['latina', 'mediterranea', 'europea', 'oriental', 'caribena', 'nordica', 'mestiza', 'hindu', 'latina', 'pelirroja', 'africana', 'mediterranea']
PARTES = dict(quijada=('mandibula', 'angulo', 'angulo_bajo', 'mandibula_frente', 'mejilla_baja'), menton=('menton_lado', 'menton', 'menton_bajo'), nariz=('aleta', 'nariz_lado', 'nariz_punta', 'nariz_base'),
              ojos=('ojo_fuera', 'parpado', 'parpado_fuera', 'parpado_dentro', 'parpado_bajo'), cejas=('ceja_medio', 'ceja_fuera'), labios=('arco', 'labio_sup', 'labio_inf', 'labio_inf_lado'), pomulos=('pomulo', 'pomulo_lado'), sonrisa=('comisura', 'mejilla'))
DOSIS = dict(quijada=(.55, 1.05), menton=(.4, 1.3), nariz=(.5, 1.8), ojos=(.3, 1.4), cejas=(-.5, 1.8), labios=(.1, 1.9), pomulos=(.3, 1.9), sonrisa=(.7, 1.3))


def ficha(madre, k):
    az = random.Random(f'RLR-cien-{k}'); fam = ORDEN[k % len(ORDEN)]; caras, tono, pelos, ojos = FAMILIAS[fam]; u = lambda a, b, n=3: round(az.uniform(a, b), n)
    q = sorted(caras, key=lambda c: az.random() ** (1 / caras[c]), reverse=True)[:az.choice((2, 2, 3))]; w = [az.uniform(.5, 1.) for _ in q]; t = az.uniform(.48, .70); mez = {c: t * x / sum(w) for c, x in zip(q, w)}
    a = az.uniform(.35, .75); mez['molde'] = mez.get('molde', 0) + (1 - t) * a; mez['Jelena'] = mez.get('Jelena', 0) + (1 - t) * (1 - a)
    cara = {}
    for parte, zonas in PARTES.items():
        d = az.uniform(*DOSIS[parte])
        for z in zonas: cara[z] = [round(max(-mujeres.TOPE, min(mujeres.TOPE, d * v)), 4) for v in madre['cara'].get(z, (0, 0, 0))]
    pn = az.choice(pelos.split()); mel, roj, raiz, punta, vari = PELO[pn]; ojo = az.choice(ojos.split()); iu, iv, viv, luz, c0, c1 = IRIS[ojo]; to = u(*tono); f = az.uniform(.85, 1.18); rizada = fam in ('africana', 'caribena')
    labio = az.choice(((.50, .19, .15), (.56, .15, .16), (.46, .14, .12), (.58, .20, .18), (.52, .22, .19), (.44, .10, .10)))
    return dict(autor='RLR · Ricardo López Reyero', version=f'5.{k}', madre='5.2', nombre=f'V5.{k}', familia=fam, rol='huesped' if k <= 50 else 'equipo', mezcla={c: round(v, 3) for c, v in mez.items()}, cara=cara,
                piel=dict(tono=to, matiz=u(.36, .50)), iris=dict(u=iu, v=iv, viveza=viv, luz=[luz] * 3), pelo=dict(oscuro=mel, rojizo=roj, nombre=pn), cejas=dict(oscuro=round(max(.45, min(1., mel + .12)), 2), rojizo=round(roj * .7, 2)), labios=list(labio), pecas=fam == 'pelirroja' or az.random() < .06,
                peinado=dict(espejo=az.random() < .5, onda=u(.9, 1.6, 2) if rizada else az.choice((u(0, .3, 2), u(.4, .9, 2), u(.9, 1.5, 2))), rizo=u(.065, .095) if rizada else u(.095, .15), largo_mas=az.choice((u(-.04, .02), u(.02, .08), u(.08, .15))), volumen=u(1.1, 1.4, 2) if rizada else u(.8, 1.25, 2), semilla=100 + k),
                web=dict(iris=list(c0), iris_centro=list(c1), ojo=dict(tinte=[1, 1, 1]), pelo=dict(raiz=[round(x * f, 4) for x in raiz], punta=[round(x * f, 4) for x in punta], vari=vari)))


if __name__ == '__main__':
    M = json.load(open(sys.argv[1] + '/5.2.json')); S = sys.argv[2]; os.makedirs(S, exist_ok=True); a, b = int((sys.argv[3:4] or [7])[0]), int((sys.argv[4:5] or [100])[0])
    for k in range(a, b + 1): json.dump(ficha(M, k), open(f'{S}/5.{k}.json', 'w'), ensure_ascii=False)
    print('fichas', b - a + 1)
