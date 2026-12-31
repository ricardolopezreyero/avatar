# RLR · Las fichas de la serie de mujeres (M2 a M301): rasgos, peinado, color, ojos, maquillaje y figura de cada una — Ricardo López Reyero
"""python3 fichas.py CARPETA FICHAS_5            lee CARPETA/buenas.txt (los retratos que sí) y r/NNN.json; escribe CARPETA/f/M2.json …
FICHAS_5: las fichas de las 5.x, para tomar como base una de su misma familia. El sorteo es fijo. Todas inventadas y todas adultas.
Los cien peinados se usan parejo (cada uno a lo más tres o cuatro veces) y nunca dos iguales seguidos; las figuras, los colores de pelo y de ojos también se reparten."""
import json, os, random, sys, glob
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + '/../../unreal/nueva', AQ + '/../../web']
from cien import PELO
from cien_peinados import MUJER
_RLR = "Ricardo López Reyero"
TRENZA = ('S_Cornrows', 'M_TwistedBraids', 'L_AfroCurly'); AFRO = ('africana', 'oeste', 'caribena'); OSC = 'negro azabache cafe chocolate'
COLOR = dict(latina='azabache cafe chocolate castano mechas caoba miel', mestiza='negro azabache cafe chocolate caoba mechas', mediterranea='cafe chocolate castano avellana caoba mechas', europea='castano avellana miel chocolate rubio cobrizo mechas', nordica='rubio platino miel avellana cobrizo', eslava='rubio miel avellana castano platino chocolate', celta='pelirrojo cobrizo caoba pelirrojo miel',
             oriental='negro azabache cafe chocolate caoba', sureste='negro azabache cafe chocolate caoba', hindu='negro azabache cafe chocolate', africana='negro azabache cafe', oeste='negro azabache cafe caoba', caribena='negro azabache cafe chocolate mechas miel', arabe='azabache cafe chocolate castano caoba', persa='negro azabache cafe chocolate', brasilena='cafe chocolate mechas miel castano')
OJO = {'dark brown': 'cafe oscuro', 'black-brown': 'oscuro', 'warm brown': 'cafe', 'brown': 'cafe miel', 'light brown': 'miel ambar', 'honey brown': 'miel ambar', 'amber': 'ambar', 'hazel': 'avellana oliva', 'green': 'verde oliva verde', 'blue': 'azul', 'ice blue': 'hielo', 'pale blue': 'hielo azul', 'blue-green': 'turquesa', 'blue-grey': 'acero azul', 'grey-blue': 'acero', 'grey': 'gris'}
BASE = dict(celta='pelirroja europea', eslava='europea nordica', sureste='oriental mestiza', oeste='africana', arabe='mediterranea latina', persa='mediterranea hindu', brasilena='caribena latina')
LABIO = dict(clara=[(.80, .42, .42), (.72, .28, .30), (.82, .50, .44), (.70, .20, .26), (.78, .38, .46), (.64, .30, .30)], media=[(.70, .34, .30), (.64, .24, .24), (.74, .40, .34), (.60, .18, .22), (.68, .32, .38)], oscura=[(.52, .24, .22), (.46, .16, .20), (.56, .28, .24), (.42, .14, .14), (.54, .22, .30)])
TONO = [(.62, .48, .42), (.55, .45, .50), (.70, .52, .38), (.50, .42, .40), (.66, .50, .52)]; RECOGE = 'S_Updo S_UpdoBraids S_UpdoBuns S_LowPonytail'.split()
NOMBRE = dict(negro='negro', azabache='negro', cafe='castaño', chocolate='castaño', castano='castaño', avellana='castaño', cobrizo='rojo', pelirrojo='rojo', caoba='rojo', miel='rubio', rubio='rubio', platino='rubio', mechas='mechas'); IR = dict(oscuro='café', cafe='café', miel='miel', ambar='miel', avellana='miel', verde='verde', oliva='verde', turquesa='azul', azul='azul', hielo='azul', gris='gris', acero='gris')


def ficha(D, n, x, uso, antes, bases):
    a = random.Random(f'RLR-M{n}'); f = x['familia']; u = lambda p, q: round(a.uniform(p, q), 3); af = f in AFRO
    si = [k for k, r in enumerate(MUJER) if (af or r['de'] not in TRENZA)]; peso = lambda k: uso[k] * 10 - (af and (MUJER[k]['de'] in TRENZA)) * 6 + 99 * (MUJER[k]['de'] in antes[-3:]) + a.random() * 9
    k = min(si, key=peso); r = MUJER[k]; uso[k] += 1; antes.append(r['de']); q = a.choice(COLOR[f].split() if r['de'] not in ('L_MessyClumps', 'L_AfroCurly') else OSC.split()); _, _, raiz, punta, vari = PELO[q]; t = a.uniform(.8, 1.2); g = .18 if q in ('rubio', 'miel') else 0; gris = lambda v: [y * (1 - g) + g * sum(v) / 3 for y in v]; ojo = a.choice(OJO[x['ojo']].split())
    piel = 'oscura' if f in ('africana', 'oeste') else 'media' if f in ('hindu', 'caribena', 'mestiza', 'brasilena', 'sureste') else 'clara'; nar = (-.35, .15) if af else (-.65, -.05)
    rasgos = dict(eyeSize=u(.2, .75), eyeTilt=u(-.3, .7), upperLip=u(.1, .65), lowerLip=u(.1, .6), mouthWidth=u(-.3, .35), noseWidth=u(*nar), noseTip=u(-.7, -.1), noseLength=u(-.55, .1), noseTurn=u(-.1, .4), jawWidth=u(-.75, .0), chinWidth=u(-.55, .1), cheekbones=u(0, .55), cheeks=u(-.35, .25), faceWidth=u(-.5, .05), masculine=u(-.45, -.25), browRidge=u(-.4, -.1), earSize=-.3, chinHeight=u(-.3, .2))
    cae = dict(L=.33, M=.17)[r['de'][0]] * r['largo'] if r['de'][0] in 'LM' else .13 * r['largo']; largo = 'recogido' if r['de'] in RECOGE else 'corto' if r['de'] == 'L_AfroCurly' or cae < .155 else 'medio' if cae < .245 else 'largo'
    p = dict(espejo=bool(r['lado']))
    return dict(autor='RLR · Ricardo López Reyero', version=f'M{n}', nombre=f'M{n}', rol='huesped', familia=f, edad=x['edad'], retrato=f"{x['k']:03d}", madre='5.%d' % a.choice(bases[f]), rasgos=rasgos, figura=['', 'b', 'c', 'd', 'b'][n % 5], ceja=0 if q in ('negro', 'azabache') else 1,
                maquillaje=dict(labio=a.choice(LABIO[piel]), fuerza=u(.22, .62), hondo=u(.86, .98), sombra=u(.05, .55), tono=a.choice(TONO)), peinado=p, receta=r, numero_peinado=k + 1, peinados=D, senas=dict(cabello=NOMBRE[q], largo=largo, ojos=IR[ojo]),
                web=dict(ojo_dibujo=ojo, ojo=dict(tinte=[1, 1, 1]), pelo=dict(raiz=[round(v * t, 4) for v in gris(raiz)], punta=[round(v * t, 4) for v in gris(punta)], vari=vari)))


if __name__ == '__main__':
    D = os.path.abspath(sys.argv[1]); H = os.environ.get('PELOS', D); os.makedirs(D + '/f', exist_ok=True); uso, antes = [0] * 100, []; fam = {}
    for f in glob.glob(sys.argv[2] + '/5.*.json'): j = json.load(open(f)); fam.setdefault(j.get('familia', 'latina'), []).append(int(j['version'][2:]))
    bases = {f: sorted(sum((fam.get(b, []) for b in BASE.get(f, f).split()), [])) for f in COLOR}; K = open(D + '/buenas.txt').read().split()
    for n, k in enumerate(K[:300], 2): json.dump(ficha(H, n, json.load(open(f'{D}/r/{k}.json')), uso, antes, bases), open(f'{D}/f/M{n}.json', 'w'), ensure_ascii=False)
    print(len(K), 'fichas; veces que se usa cada peinado: de', min(uso), 'a', max(uso))
