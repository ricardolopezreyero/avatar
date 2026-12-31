// RLR · Quiénes son: cada persona trae su cara, su piel, sus ojos y su pelo; el cuerpo y la ropa son de su molde (mujer u hombre) y los movimientos de todos — Ricardo López Reyero
import * as THREE from 'three';
import * as M from './materiales.js';
import { abre, Cuerpo } from './cuerpo.js';
import { Pelo } from './pelo.js';
const _RLR = 'Ricardo López Reyero', TL = new THREE.TextureLoader(), guardado = {};
const NEGRO = '#17181b', PELO = { raiz: [.0055, .0030, .0020], punta: [.066, .034, .018], vari: .8 };
/** Las mujeres que hay. La primera es el molde; las demás sólo guardan lo que es suyo en su carpeta (la hace fabrica/web/clona.py). El molde de hombre vive en `hombre/` (fabrica/web/arma_hombre.py). */
export const PERSONAS = [{ id: '5.1', nombre: 'V5.1' }, { id: '5.2', nombre: 'V5.2', carpeta: 'v52/', inicio: true }, { id: '5.3', nombre: 'V5.3', carpeta: 'v53/' },
  { id: '5.4', nombre: 'V5.4', carpeta: 'v54/' }, { id: '5.5', nombre: 'V5.5', carpeta: 'v55/' }, { id: '5.6', nombre: 'V5.6', carpeta: 'v56/' }, { id: 'M1', nombre: 'M1', carpeta: 'm1/', cerca: '/mujer/' }, { id: '7.1', nombre: 'V7.1', carpeta: 'v7/', cerca: '/siete/', suyo: ['pelo'] }, { id: 'H1', nombre: 'H1', molde: 'hombre/', cerca: '/hombre/' }];
/** Lo que él trae puesto de color; ellas van de negro. */
const TELAS = { playera: '#d9d6cf', pantalon: '#2a3446', gym_camiseta: '#3a4149', gym_short: '#1d2026', tenis: '#e4e1da', tenis_suela: '#f2f0ea' };
const CUERO = [.125, .082, .060], IRIS = [1.38, .82, .56];
export const CONJUNTOS = [
  { id: 'diario', nombre: 'Diario', escote: [1.335, 1.36] }, { id: 'gym', nombre: 'Gimnasio' }, { id: 'vestido', nombre: 'Vestido', escote: [1.335, 1.36] }, { id: 'noche', nombre: 'Noche', escote: [1.265, 1.20] }, { id: 'alberca', nombre: 'Alberca', escote: [1.275, 1.20] }, { id: 'deportivo', nombre: 'Deportivo' }, { id: 'sol', nombre: 'Sin camisa', hombre: true }];

const comparte = {}, SUYAS = ['cara_u', 'iris'];
/** Baja a una mujer: lo suyo de su carpeta y lo de todas una sola vez. */
async function baja(raiz, quien, R, avance) {
  const base = raiz + (quien.molde || ''), suya = base + (quien.carpeta || ''), T = (n, color) => { const d = SUYAS.includes(n) || quien.suyo?.includes(n) ? suya : base; return comparte[d + n] ||= textura(d, n, color); }, textura = async (d, n, color) => { const t = await TL.loadAsync(d + 't/' + n + '.webp'); t.flipY = false; t.colorSpace = color ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = Math.min(8, R.capabilities.getMaxAnisotropy()); t.wrapS = t.wrapT = THREE.RepeatWrapping; avance(); return t; };
  const n = [['cara_c', 1], ['cara_n'], ['cara_r'], ['cara_u'], ['cuerpo_c', 1], ['cuerpo_n'], ['cuerpo_r'], ['iris', 1], ['esclera', 1], ['dientes_c', 1], ['dientes_n'], ['pelo'], ['pestanas'], ['micro_n', 0, 1], ['tela_n', 0, 1]], t = await Promise.all(n.map(q => T(...q)));
  const [cuerpo, pelo] = await Promise.all(['ella.bin', 'pelo.bin'].map(async f => { const r = await abre(suya + f); avance(); return r; })), ella = quien.carpeta || quien.molde ? await (await fetch(suya + 'ella.json')).json() : {}; return { ella, t: Object.fromEntries(n.map((q, i) => [q[0], t[i]])), cuerpo, pelo };
}

export async function persona(base, R, avance = () => { }, quien = PERSONAS[0]) {
  const D = await (guardado[quien.id] ||= baja(base, quien, R, avance)), t = D.t, e = D.ella, tb = e.tono_cuerpo || [1, 1, 1], PE = { ...PELO, ...e.pelo }, cu = e.pelo ? CUERO.map((v, i) => v * .2 + .68 * Math.pow(e.pelo.punta[i] * .55 + e.pelo.raiz[i] * .45, 1 / 2.2)) : CUERO, C = new Cuerpo(...D.cuerpo), escote = new THREE.Vector2(9, 9);
  const cara = M.piel({ c: t.cara_c, n: t.cara_n, r: t.cara_r }, t.micro_n, { k: 'c', rep: 26, micro: .12, n: .75, sat: .78, tono: [1.09, 1.03, .90].map((v, i) => v * tb[i]), escote, raya: C.hombre ? 99 : e.raya || 1, alto: C.alto(1.71) - 1.71, cuero: cu, foto: t.cara_u, fotoTono: [1.13, 1.10, 1.075], mezcla: C.hombre ? [1.585, 1.63, .22, .6] : [1.465, 1.53, .45, .6] }), cuerpo = M.piel({ c: t.cuerpo_c, n: t.cuerpo_n, r: t.cuerpo_r }, t.micro_n, { k: 'b', rep: 70, micro: .06, n: .6, sat: .84, tono: [1.08, 1.02, .90].map((v, i) => v * tb[i]), escote });
  const ojo = M.ojo(t.esclera, t.iris, { iris: .158, luz: 1.7, tinte: IRIS, blanco: .92, ...e.ojo }), mats = { piel_cara: cara, cartilago: cara, piel_cuerpo: cuerpo, ojo_i: ojo, ojo_d: ojo, pestanas: M.pestanas(t.pestanas), sombra_ojo: M.sombraOjo(), dientes: new THREE.MeshPhysicalMaterial({ map: t.dientes_c, normalMap: t.dientes_n, normalScale: new THREE.Vector2(1, -1), roughness: .42, color: '#e6eaf0', specularIntensity: .6 }), lagrimal: new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: .16, roughness: .04, depthWrite: false }) };
  for (const n of 'playera pantalon gym_camiseta gym_short gym_top gym_malla azul_top azul_falda noche_top noche_falda alberca_traje balerina balerina_suela tenis tenis_suela'.split(' ')) mats[n] = M.tejido(t.tela_n, { color: C.hombre && TELAS[n] || NEGRO, arruga: /falda|top|playera|pantalon|camiseta|short/.test(n) ? .3 : .06, aspero: .7, trama: .15, costura: .2, brillo: .08, ...(C.hombre && { aspero: .95, brillo: 0, costura: .5 }) });
  for (const [n, m] of Object.entries(C.mallas)) { m.material = mats[n]; m.castShadow = !/ojo|lagri|pest|dient|cartil/.test(n); m.receiveShadow = !/sombra|lagri/.test(n); if (n === 'pestanas') m.renderOrder = 3; if (n === 'lagrimal' || n === 'sombra_ojo') m.renderOrder = 2; }
  const pelo = new Pelo(...D.pelo, C, [{ m: M.pelo(t.pelo, PE), sombra: M.sombraPelo(t.pelo) }, { m: M.pelo(t.pelo, { ...PE, orilla: true, k: 'o' }), orden: 5 }]);
  const viste = async id => { if (C.hombre) id = id === 'sol' ? id : /gym|alberca|deportivo/.test(id) ? 'gym' : 'diario'; const q = CONJUNTOS.find(c => c.id === id) || CONJUNTOS[0]; await C.viste(`${base}${quien.molde || ''}ropa_${q.id}.bin`, mats); escote.set(...(!C.hombre && q.escote || [9, 9])); return q; };
  const luzBoca = () => { const g = C.gesto, W = C.pesos, a = Math.min(1, W[g.JawOpen] * 1.5 + W[g.MouthUpperUpLeft] * .7 + W[g.MouthSmileLeft] * .5 + W[g.MouthLowerDownLeft] * .4); mats.dientes.color.setRGB(.30 + .56 * a, .30 + .57 * a, .31 + .60 * a); };  // la boca casi cerrada queda a oscuras
  return { C, pelo, mats, viste, luzBoca };
}
