// RLR · Quién es la V4: misma mujer y mismo cuerpo de la V3, cara nueva y toda la ropa negra para que no distraiga — Ricardo López Reyero
const cose = (color, o) => ({ color, ...o });
globalThis.PERSONA = {
  datos: new URL('datos/', document.currentScript.src).href,
  luz: { principal: 1.75, relleno: .9, ambiente: .98 },
  cara: { foto: 'cara_u', fotoTono: [1.13, 1.10, 1.075], mezcla: [1.465, 1.53, .22, .6], n: .75, sat: .78, tono: [1.09, 1.03, .90] }, cuerpo: { sat: .84, tono: [1.08, 1.02, .90] },
  pelo: { raiz: [.0055, .0030, .0020], punta: [.050, .026, .014], vari: .8 }, ceja: { raiz: [.030, .018, .011], punta: [.045, .027, .016], corte: .42, br: .1, oculta: true },
  ojo: { iris: .158, luz: 1.7, tinte: [1.38, .82, .56], blanco: .92 },
  telas: Object.fromEntries('azul_top azul_falda diario_top diario_falda diario_cinto gym_top gym_malla noche_top noche_falda alberca_traje alberca_pareo balerina balerina_suela tenis tenis_suela'.split(' ').map(n => [n, cose('#17181b', { arruga: /falda|pareo|top/.test(n) ? .3 : .06, aspero: .7, trama: .15, costura: .2 })])),
  prendas: [
    { id: 'azul', nombre: 'Vestido', piezas: ['azul_top', 'azul_falda', 'balerina', 'balerina_suela'], escote: [1.335, 1.36] }, { id: 'diario', nombre: 'Diario', piezas: ['diario_top', 'diario_falda', 'diario_cinto', 'balerina', 'balerina_suela'], escote: [1.315, 1.36] },
    { id: 'gym', nombre: 'Gimnasio', piezas: ['gym_top', 'gym_malla', 'tenis', 'tenis_suela'] }, { id: 'noche', nombre: 'Noche', piezas: ['noche_top', 'noche_falda'], escote: [1.265, 1.20] },
    { id: 'alberca', nombre: 'Alberca', piezas: ['alberca_traje', 'alberca_pareo'], escote: [1.275, 1.20] }, { id: 'cuerpo', nombre: 'Deportivo', piezas: [] },
  ],
};
