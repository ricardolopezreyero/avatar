# RLR · Las fichas de la segunda serie de hombres (H101 a H400): peinado, color, ojos, barba y figura de cada uno — Ricardo López Reyero
"""HOMBRE=1 PELOS=CARPETA_DE_PEINADOS python3 fichas300.py CARPETA      lee CARPETA/buenas.txt y r/NNN.json; escribe CARPETA/f/H101.json …
Todos son para escoger, inventados y adultos. Los cien peinados se usan parejo (tres veces cada uno) y nunca dos de la misma base seguidos. El sorteo es fijo."""
import json, os, random, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + '/../../unreal/nueva', AQ + '/../../web']
from cien import PELO, IRIS
from cien_peinados import HOMBRE
_RLR = "Ricardo López Reyero"
RIZO = ('Coil', 'AfroFade', 'L_AfroCurly'); AFRO = ('africana', 'oeste', 'caribena')
COLOR = dict(latina='azabache cafe chocolate castano', mestiza='negro azabache cafe chocolate', mediterranea='cafe chocolate castano avellana', europea='castano avellana chocolate miel rubio', nordica='rubio miel avellana platino', eslava='rubio miel avellana castano chocolate', celta='pelirrojo cobrizo caoba castano', oriental='negro azabache cafe', sureste='negro azabache cafe', hindu='negro azabache cafe', africana='negro azabache', oeste='negro azabache', caribena='negro azabache cafe', arabe='negro azabache cafe chocolate', persa='negro azabache cafe', brasilena='cafe chocolate castano miel')
OJO = {'dark brown': 'cafe oscuro', 'black-brown': 'oscuro', 'warm brown': 'cafe', 'brown': 'cafe miel', 'light brown': 'miel ambar', 'honey brown': 'miel ambar', 'amber': 'ambar', 'hazel': 'avellana oliva', 'green': 'verde oliva verde', 'blue': 'azul', 'ice blue': 'hielo', 'pale blue': 'hielo azul', 'blue-green': 'turquesa', 'blue-grey': 'acero azul', 'grey-blue': 'acero', 'grey': 'gris'}
NOMBRE = dict(negro='negro', azabache='negro', cafe='castaño', chocolate='castaño', castano='castaño', avellana='castaño', cobrizo='rojo', pelirrojo='rojo', caoba='rojo', miel='rubio', rubio='rubio', platino='rubio'); IR = dict(oscuro='café', cafe='café', miel='miel', ambar='miel', avellana='miel', verde='verde', oliva='verde', turquesa='azul', azul='azul', hielo='azul', gris='gris', acero='gris')


def ficha(D, H, n, x, uso, antes):
    a = random.Random(f'RLR-H{n}'); f = x['familia']; af = f in AFRO; peso = lambda k: uso[k] * 10 - (af and HOMBRE[k]['de'] in RIZO) * 12 + 99 * (HOMBRE[k]['de'] in antes[-3:]) + a.random() * 9
    k = min((k for k, r in enumerate(HOMBRE) if af or r['de'] not in RIZO), key=peso); r = HOMBRE[k]; uso[k] += 1; antes.append(r['de']); q = a.choice(COLOR[f].split()); _, _, raiz, punta, vari = PELO[q]; t = a.uniform(.85, 1.15); g = .25 if q in ('rubio', 'miel') else 0; gris = lambda v: [y * (1 - g) + g * sum(v) / 3 for y in v]; ojo = a.choice(OJO[x['ojo']].split())
    largo = 'recogido' if r['de'] in ('S_Updo', 'S_LowPonytail') else 'medio' if '_' in r['de'] and r['de'] != 'S_Pixie' else 'corto'; barba = a.choice((0, 0, 0, .3)) if f in ('oriental', 'sureste') else a.choice((0, 0, .35, .5, .65, .85, 1))
    u = lambda p, q: round(a.uniform(p, q), 3); e = (.35, .30) if af else (0, 0)
    rasgos = dict(eyeSize=u(-.2, .45), eyeTilt=u(-.5, .45), upperLip=u(-.1, .7), lowerLip=u(-.1, .65), mouthWidth=u(-.6, .45), noseWidth=u(-.65 + e[0], .25 + e[1]), noseTip=u(-.75, .2), noseLength=u(-.65, .45), noseTurn=u(-.35, .35), jawWidth=u(-.35, .65), chinWidth=u(-.4, .6), cheekbones=u(0, .65), cheeks=u(-.6, .05), faceWidth=u(-.6, .4), masculine=u(.05, .5), browRidge=u(-.15, .5), earSize=-.25, chinHeight=u(-.35, .4))
    return dict(autor='RLR · Ricardo López Reyero', version=f'H{n}', nombre=f'H{n}', molde='H1', rol='huesped', familia=f, edad=x['edad'], retrato=f"{x['k']:03d}", barba=barba, cara=f'{D}/w/H{n}', figura=['', 'b', 'c', 'd'][n % 4], peinado=dict(espejo=False), rasgos=rasgos, receta=r, numero_peinado=k + 1, peinados=H, senas=dict(cabello=NOMBRE[q], largo=largo, ojos=IR[ojo]),
                web=dict(ojo_dibujo=ojo, ojo=dict(tinte=[1, 1, 1]), pelo=dict(raiz=[round(v * t, 4) for v in gris(raiz)], punta=[round(v * t, 4) for v in gris(punta)], vari=vari)))


if __name__ == '__main__':
    D = os.path.abspath(sys.argv[1]); H = os.environ.get('PELOS', D); os.makedirs(D + '/f', exist_ok=True); uso, antes = [0] * 100, []; K = open(D + '/buenas.txt').read().split()
    for n, k in enumerate(K[:300], 101): json.dump(ficha(D, H, n, json.load(open(f'{D}/r/{k}.json')), uso, antes), open(f'{D}/f/H{n}.json', 'w'), ensure_ascii=False)
    print(len(K), 'fichas; veces que se usa cada peinado: de', min(uso), 'a', max(uso))
