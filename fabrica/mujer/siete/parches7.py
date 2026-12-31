"""RLR · Lo que la V7 le cambia al motor de cerca, sólo en su copia (web/siete/motor): pelo más fino y con puntas aclaradas, pestañas sueltas — Ricardo López Reyero
Lo usa fabrica/hombre/arma.py cuando elegido.json dice "version": 7."""
import os
_RLR = "Ricardo López Reyero"
CAMBIOS = {
 'src/hair/styles.js': [   # más hebras y más delgadas; menos mechón pegado sobre la frente
  ("frizz: .09, vol: .021, bend: .03, fall: .95, per: 100, K: 32, w: 78", "frizz: .05, vol: .021, bend: .03, fall: 1, per: 128, K: 32, w: 62"),
  ("frizz: .07, vol: .013, bend: .028, fall: 1, per: 105, K: 24, w: 78", "frizz: .07, vol: .013, bend: .028, fall: 1, per: 132, K: 24, w: 62")],
 'src/hair/hair.glsl.js': [("-sun*.55)", "-sun*.95)")],   # el sol aclara las puntas
 'src/clothes.js': [   # telas de verdad: la camiseta de algodón acanalado y los vestidos de crepé mate (salían como plástico)
  ("label: 'Singlet', slots: ['sport']", "label: 'Singlet', slots: ['finerib']"),
  ("satin: { tile: 'jersey', relief: .3, rough: .66, sheen: .08", "satin: { tile: 'jersey', relief: .45, rough: .84, sheen: .14")],
 'src/cloth/cloth.js': [("const FABRIC = { sport:", "const FABRIC = { finerib: [.19, 1.3e-3], sport:")],   # cómo cae el algodón acanalado
}
def parches7(M):
    for f, L in CAMBIOS.items():
        f = os.path.join(M, f); s = open(f, encoding='utf8').read()
        for a, b in L: assert s.count(a) == 1, (f, a[:60], s.count(a)); s = s.replace(a, b)
        open(f, 'w', encoding='utf8').write(s)
