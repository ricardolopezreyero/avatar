# RLR · Las fichas de la versión 7: 300 mujeres (7.2 a 7.301) y 300 hombres (H401 a H700) — Ricardo López Reyero
"""PELOS=CARPETA_DE_PEINADOS python3 fichas.py m CARPETA FICHAS_5      ·      PELOS=LOS_DE_HOMBRE python3 fichas.py h CARPETA
Lee CARPETA/buenas.txt (los retratos que sí) y r/NNNN.json; escribe CARPETA/f/7.2.json … o f/H401.json …
Son las mismas fichas de los lotes de 300 con lo aprendido en la 7.1: maquillaje más ligero, pelo oscuro con puntas aclaradas y la ceja que ya viene a su color. El sorteo es fijo; todos inventados y adultos."""
import glob, json, os, random, sys
AQ = os.path.dirname(os.path.abspath(__file__)); SEXO = sys.argv[1]; D = os.path.abspath(sys.argv[2]); H = os.environ.get('PELOS', D); _RLR = "Ricardo López Reyero"; PRIMERO = 2 if SEXO == 'm' else 401
if SEXO == 'h': os.environ['HOMBRE'] = '1'; sys.path.insert(0, AQ + '/../../hombre/serie'); import fichas300 as de
else: sys.path.insert(0, AQ + '/../../mujer/serie'); import fichas as de
uso, antes, K = [0] * 100, [], open(D + '/buenas.txt').read().split()[:300]; os.makedirs(D + '/f', exist_ok=True)
if SEXO == 'm':
    fam = {}
    for f in glob.glob(sys.argv[3] + '/5.*.json'): j = json.load(open(f)); fam.setdefault(j.get('familia', 'latina'), []).append(int(j['version'][2:]))
    bases = {f: sorted(sum((fam.get(b, []) for b in de.BASE.get(f, f).split()), [])) for f in de.COLOR}
for n, k in enumerate(K, PRIMERO):
    x = json.load(open(f'{D}/r/{k}.json')); a = random.Random(f'RLR-7-{SEXO}-{n}'); u = lambda p, q: round(a.uniform(p, q), 3)
    if SEXO == 'm':
        F = de.ficha(H, 1000 + n, x, uso, antes, bases); F.update(version=f'7.{n}', nombre=f'7.{n}', ceja=.35, figura=['', 'b', 'c', 'd', 'b'][n % 5]); F['maquillaje'].update(fuerza=u(.2, .46), hondo=u(.94, 1.04), sombra=u(.04, .26)); F['rasgos'].update(eyeSize=u(.3, .7), jawWidth=u(-.65, -.08), noseWidth=u(-.35, .1) if x['familia'] in de.AFRO else u(-.6, -.12))
    else: F = de.ficha(D, H, n, x, uso, antes); F.update(nombre=f'7.{n - 400}')
    if 'ohawk' in F['receta']['de']: q = a.choice(['SideSweptFringe', 'SweptUp', 'SlickBack', 'Clean', 'Casual', 'Messy', 'BrushCut']); F['receta'] = dict(de=q, lado=1, largo=1., cuerpo=0., onda=0., paso=.06, corto=.85, lados=1., copete=0.)      # el mohicano se ve postizo sobre la cabeza rapada
    p = F['web']['pelo']
    if sum(p['raiz']) < .03: t = u(1.25, 2.3); p['punta'] = [round(v * t, 4) for v in p['punta']]      # el pelo oscuro, con las puntas un poco aclaradas: se le ve la forma
    json.dump(F, open(f"{D}/f/{F['version']}.json", 'w'), ensure_ascii=False)
print(len(K), 'fichas; veces que se usa cada peinado: de', min(uso), 'a', max(uso))
