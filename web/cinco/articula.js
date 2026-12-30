// RLR · Mueve cada articulación con palabras de anatomía: doblar, lado, giro (en grados) — Ricardo López Reyero
import * as THREE from 'three';
const _RLR = 'Ricardo López Reyero', V = THREE.Vector3, K = THREE.Quaternion, G = Math.PI / 180, X = new V(1, 0, 0), Y = new V(0, 1, 0), Z = new V(0, 0, 1);
const g = (e, a) => new K().setFromAxisAngle(e, a * G), cruz = (a, b) => new V().crossVectors(a, b).normalize();

/** Giro local de un hueso. doblar + = hacia donde dobla; lado + = lado_a de la tabla de topes; giro + = giro_a. */
export function articula(m, h, { doblar = 0, lado = 0, giro = 0 } = {}) {
  const C = m.cuerpo, R = m.R, I = m.I, l = h.at(-1), par = /_[lr]$/.test(h), s = l === 'l' ? 1 : -1, n = par ? h.slice(0, -2) : h, d = (a, b) => R[I[b + '_' + l]].clone().sub(R[I[a + '_' + l]]).normalize();
  if (/^(spine|neck|head|pelvis)/.test(n)) return g(Y, giro).multiply(g(Z, -lado)).multiply(g(X, doblar));
  if (n === 'jaw') return g(X, doblar);
  if (n === 'eye') return g(Y, lado * s).multiply(g(X, doblar));
  if (n === 'clavicle') return g(Z, s * lado).multiply(g(Y, -s * (doblar - giro)));
  if (n === 'upperarm') { const e = d('upperarm', 'lowerarm'); return g(X, -doblar).multiply(g(Z, s * lado)).multiply(new K().setFromUnitVectors(e, Y.clone().negate())).multiply(g(e, -giro * s)); }
  if (n === 'lowerarm') return g(C.eje[h], doblar).multiply(g(d('lowerarm', 'hand'), giro * s));
  if (n === 'hand') { const e = m['largo_' + l], p = m['palma_' + l], u = m.dedos[l].pulgar; return g(cruz(e, p), doblar).multiply(g(cruz(e, u), lado)); }
  if (n === 'thigh') return g(X, -doblar).multiply(g(Z, s * lado)).multiply(g(Y, -giro * s));
  if (n === 'calf') return g(C.eje[h], doblar);
  if (n === 'foot') return g(X, -doblar).multiply(g(Z, -s * lado));
  if (n === 'ball') return g(X, doblar);
  const [dedo, k] = n.split('_'), E = m.dedos[l][dedo];
  if (dedo === 'thumb') return k === '01' ? g(E.junta, lado).multiply(g(E.dobla, doblar)).multiply(g(E.e, giro * s)) : g(E.dobla, doblar);
  if (k === 'metacarpal') return g(E.m, doblar);
  return g(E.abre, (lado) * s * (dedo === 'index' || dedo === 'middle' ? 1 : -1)).multiply(g(E.dobla, doblar));
}

/** Las 65 articulaciones con sus topes: [[hueso, movimiento, grados], …]. En reposo el codo ya va doblado 36 grados; la tabla cuenta desde el brazo recto. */
const YA = { lowerarm: 36 };
export function topes(esq) { const L = []; for (const h of esq.huesos) { const t = h.topes; if (!t) continue; for (const [k, q, s] of [['doblar', 'doblar', 1], ['estirar', 'doblar', -1], ['lado_a', 'lado', 1], ['lado_b', 'lado', -1], ['giro_a', 'giro', 1], ['giro_b', 'giro', -1]]) { const y = q === 'doblar' && YA[h.nombre.slice(0, -2)] || 0; if (t[k] || y) L.push([h.nombre, q, s * t[k] - y, k]); } } return L; }
