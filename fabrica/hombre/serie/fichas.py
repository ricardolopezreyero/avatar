# RLR · Las fichas de la serie de hombres (H2 a H100): quién es cada uno, su peinado, sus ojos y su barba — Ricardo López Reyero
"""python3 fichas.py CARPETA            lee CARPETA/buenas.txt (los retratos que sí, en orden) y fichas0.json; escribe CARPETA/f/H2.json … H100.json
H1 a H50 son para escoger; de H51 a H100 trabajan en la isla. El sorteo es fijo. Todos inventados: ninguno es retrato de nadie, y todos son adultos."""
import json, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'unreal', 'nueva'))
from cien import PELO, IRIS
_RLR = "Ricardo López Reyero"
LISO, RIZO = 'Messy SweptUp Casual Clean SideSweptFringe SlickBack BrushCut', 'CurlyFade Coil AfroFade'
FAM = dict(latina=(LISO + ' CurlyFade', 'azabache cafe chocolate castano'), mestiza=(LISO, 'negro azabache cafe'), mediterranea=(LISO + ' CurlyFade', 'cafe chocolate castano avellana'), europea=(LISO, 'castano avellana chocolate miel'), nordica=(LISO, 'rubio miel avellana'),
           oriental=(LISO, 'negro azabache'), hindu=(LISO + ' CurlyFade', 'negro azabache'), africana=(RIZO, 'negro'), caribena=(RIZO, 'negro azabache cafe'), arabe=(LISO + ' CurlyFade', 'negro azabache cafe'))
OJO = {'dark brown': 'oscuro', 'black-brown': 'oscuro', 'brown': 'cafe', 'light brown': 'miel', 'honey brown': 'miel', 'hazel': 'avellana', 'hazel green': 'verde', 'green': 'verde', 'blue': 'azul', 'blue-grey': 'azul', 'grey': 'gris'}


def ficha(D, n, x, antes):
    a = random.Random(f'RLR-H{n}'); cortes, colores = FAM[x['familia']]; cortes = cortes.split(); c = min(cortes, key=lambda q: (antes.count(q) - (q in antes[-3:]) * -9, a.random())); antes.append(c)      # el corte menos usado, y nunca el de los tres de antes
    q = a.choice(colores.split()); _, _, raiz, punta, vari = PELO[q]; f = a.uniform(.85, 1.15); g = .25 if q in ('rubio', 'miel') else 0; gris = lambda v: [x * (1 - g) + g * sum(v) / 3 for x in v]; raiz, punta = gris(raiz), gris(punta); *_, c0, c1 = IRIS[OJO[x['ojo']]]; barba = 0 if x['familia'] == 'oriental' else a.choice((0, 0, .35, .6, .85, 1))
    return dict(autor='RLR · Ricardo López Reyero', version=f'H{n}', nombre=f'H{n}', molde='H1', rol='huesped' if n <= 50 else 'equipo', familia=x['familia'], edad=x['edad'], retrato=f"{x['k']:03d}", barba=barba, cara=f'{D}/w/H{n}',
                peinado=dict(corte=c, color=q, espejo=a.random() < .5, malla=f'{D}/pelo/ok/{c}.glb', foto=f'{D}/pelo/{c}.Hair_S_{c}_CardsAtlas_Attribute.png'),
                web=dict(iris=list(c0), iris_centro=list(c1), ojo=dict(tinte=[.82, .8, .76]), pelo=dict(raiz=[round(v * f, 4) for v in raiz], punta=[round(v * f, 4) for v in punta], vari=vari)))


if __name__ == '__main__':
    D = os.path.abspath(sys.argv[1]); T = {f"{x['k']:03d}": x for x in json.load(open(D + '/fichas0.json'))}; os.makedirs(D + '/f', exist_ok=True); antes = ['Messy']
    for n, k in enumerate(open(D + '/buenas.txt').read().split()[:99], 2): json.dump(ficha(D, n, T[k], antes), open(f'{D}/f/H{n}.json', 'w'), ensure_ascii=False)
    print({c: antes.count(c) for c in sorted(set(antes))})
