// RLR · Quién es la V3: colores, telas y ropero — Ricardo López Reyero
const cose = (color, o) => ({ color, ...o });
globalThis.PERSONA = {
  datos: new URL('datos/', document.currentScript.src).href,
  luz: { principal: 1.75, relleno: .9, ambiente: .98 },
  cara: { n: .75, sat: .78, tono: [1.16, 1.15, 1.13] }, cuerpo: { sat: .76, tono: [1.14, 1.13, 1.11] },
  pelo: { raiz: [.010, .0055, .0034], punta: [.072, .038, .020], vari: .8 }, ceja: { raiz: [.030, .018, .011], punta: [.045, .027, .016], corte: .42, br: .1 },
  ojo: { iris: .158, luz: 1.7, tinte: [1.38, .82, .56], blanco: .92 },
  telas: {
    azul_top: cose('#1d2740', { arruga: .3 }), azul_falda: cose('#1d2740', { arruga: .22 }),
    diario_top: cose('#efe6d4', { flores: '#2c3c63', arruga: .4 }), diario_falda: cose('#efe6d4', { flores: '#2c3c63', arruga: .25 }), diario_cinto: cose('#7a4a2a', { trama: .1, arruga: 0, aspero: .5 }),
    gym_top: cose('#2b3b4f', { arruga: .06, aspero: .62, trama: .2 }), gym_malla: cose('#2b3b4f', { arruga: .06, aspero: .62, trama: .2 }),
    noche_top: cose('#5a0f22', { aspero: .55, brillo: .6, arruga: .05, trama: .08, costura: .3 }), noche_falda: cose('#5a0f22', { aspero: .55, brillo: .6, arruga: .05, trama: .08, costura: .3 }),
    alberca_traje: cose('#0f4a4f', { aspero: .68, arruga: 0, trama: .12 }), alberca_pareo: cose('#f2ede2', { flores: '#1c7a80', arruga: .3 }),
    balerina: cose('#b08a68', { aspero: .45, arruga: 0, trama: .05 }), balerina_suela: cose('#4a3526', { arruga: 0, trama: 0, costura: 0 }), tenis: cose('#eceae6', { aspero: .7, arruga: 0, trama: .5 }), tenis_suela: cose('#f7f6f3', { arruga: 0, trama: 0, costura: 0 }),
  },
  prendas: [
    { id: 'azul', nombre: 'Vestido azul', piezas: ['azul_top', 'azul_falda', 'balerina', 'balerina_suela'], escote: [1.335, 1.36] }, { id: 'diario', nombre: 'Diario', piezas: ['diario_top', 'diario_falda', 'diario_cinto', 'balerina', 'balerina_suela'], escote: [1.315, 1.36] },
    { id: 'gym', nombre: 'Gimnasio', piezas: ['gym_top', 'gym_malla', 'tenis', 'tenis_suela'] }, { id: 'noche', nombre: 'Noche', piezas: ['noche_top', 'noche_falda'], escote: [1.265, 1.20] },
    { id: 'alberca', nombre: 'Alberca', piezas: ['alberca_traje', 'alberca_pareo'], escote: [1.275, 1.20] }, { id: 'cuerpo', nombre: 'Deportivo', piezas: [] },
  ],
};
