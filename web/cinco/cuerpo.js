// RLR · El cuerpo: 83 huesos, 52 gestos, músculos que se corrigen solos y ropa que dobla con él — Ricardo López Reyero
import * as THREE from 'three';
const _RLR = 'Ricardo López Reyero', TIPO = { f: Float32Array, I: Uint32Array, H: Uint16Array, h: Int16Array, b: Int8Array, B: Uint8Array };

/** Lee un paquete RLR5: encabezado JSON y arreglos binarios. */
export async function abre(url) {
  const r = await fetch(url); if (!r.ok) throw new Error(`${url}: ${r.status}`);
  const b = await r.arrayBuffer(), n = new DataView(b).getUint32(4, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 8, n))), o = {};
  for (const [k, [i, c, t]] of Object.entries(h.partes)) o[k] = new TIPO[t](b, 8 + n + i, c);
  return [h, o];
}

const V = THREE.Vector3, K = THREE.Quaternion, sube = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t; };

export class Cuerpo {
  constructor(meta, partes) {
    Object.assign(this, { meta, grupo: new THREE.Group(), mallas: {}, ropa: {}, I: Object.fromEntries(meta.huesos.map((h, i) => [h, i])) });
    /** Las medidas de recetas y vistas están en el molde de mujer; `alto` las lleva a este cuerpo (el de hombre trae su tabla). */
    const [A, B] = meta.alturas || []; this.hombre = !!A; this.alto = y => { if (!A) return y; let i = 0; while (i < A.length - 2 && A[i + 1] < y) i++; return B[i] + (y - A[i]) / (A[i + 1] - A[i]) * (B[i + 1] - B[i]); }; this.paso = A ? meta.reposo[1][1] / 1.019 : 1;
    this.grupo.name = 'persona'; this.reposo = meta.reposo.map(p => new V(...p));
    this.huesos = meta.huesos.map((n, i) => { const b = new THREE.Bone(); b.name = n; b.position.copy(this.reposo[i]); if (meta.padre[i] >= 0) b.position.sub(this.reposo[meta.padre[i]]); return b; });
    meta.padre.forEach((p, i) => p >= 0 ? this.huesos[p].add(this.huesos[i]) : this.grupo.add(this.huesos[i]));
    this.esqueleto = new THREE.Skeleton(this.huesos, this.reposo.map(p => new THREE.Matrix4().makeTranslation(-p.x, -p.y, -p.z)));
    this.pesos = new Float32Array(52 + meta.musculos.length); this.gesto = Object.fromEntries(meta.gestos.map((g, i) => [g, i]));
    for (const [n, L] of Object.entries(meta.mallas)) this.agrega(n, partes, L);
    this.prepara();
  }

  /** Arma una malla con sus amarras y sus formas. */
  agrega(n, P, L, padre = this.mallas) {
    const g = new THREE.BufferGeometry(), p = P[n + '.p'], ni = P[n + '.n'], nf = new Float32Array(ni.length); for (let i = 0; i < ni.length; i++) nf[i] = ni[i] / 32767;
    g.setAttribute('position', new THREE.BufferAttribute(L.length ? p.slice() : p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(L.length ? nf.slice() : nf, 3)); g.setAttribute('uv', new THREE.BufferAttribute(P[n + '.uv'], 2)); g.setIndex(new THREE.BufferAttribute(P[n + '.i'], 1));
    g.setAttribute('skinIndex', new THREE.BufferAttribute(P[n + '.j'], 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(P[n + '.w'], 4, true)); if (P[n + '.cu']) g.setAttribute('cuero', new THREE.BufferAttribute(P[n + '.cu'], 1, true)); if (P[n + '.t']) g.setAttribute('tangent', new THREE.BufferAttribute(P[n + '.t'], 4, true));
    const m = new THREE.SkinnedMesh(g); m.name = n; m.frustumCulled = false; m.bind(this.esqueleto, new THREE.Matrix4()); m.castShadow = m.receiveShadow = true; this.grupo.add(m);
    let o = 0; m.userData = { p, n: nf, F: L.map(([k, c, e]) => { const f = { k, e: e / 32767, i: P[n + '.fi'].subarray(o, o + c), p: P[n + '.fp'].subarray(o * 3, (o + c) * 3), n: P[n + '.fn'].subarray(o * 3, (o + c) * 3) }; o += c; return f; }), w: new Float32Array(L.length), entero: P[n + '.i'] };
    if (L.length) { g.attributes.position.setUsage(THREE.DynamicDrawUsage); g.attributes.normal.setUsage(THREE.DynamicDrawUsage); }
    return padre[n] = m;
  }

  /** Suma las formas prendidas. Sólo toca las mallas donde algo cambió. */
  formas() {
    const W = this.pesos;
    for (const m of [...Object.values(this.mallas), ...Object.values(this.ropa)]) {
      if (!m.visible) continue; const u = m.userData; if (!u.F.length) continue; let cambia = false;
      for (let q = 0; q < u.F.length; q++) { let w = W[u.F[q].k]; if (Math.abs(w) < .004) w = 0; if (Math.abs(w - u.w[q]) > .0025 || (w === 0 && u.w[q] !== 0)) { u.w[q] = w; cambia = true; } }
      if (!cambia) continue; const a = m.geometry.attributes, p = a.position.array, n = a.normal.array; p.set(u.p); n.set(u.n);
      for (let q = 0; q < u.F.length; q++) { const w = u.w[q]; if (!w) continue; const f = u.F[q], e = f.e * w, s = w / 63, I = f.i, P = f.p, N = f.n; for (let i = 0, j = 0; i < I.length; i++, j += 3) { const v = I[i] * 3; p[v] += P[j] * e; p[v + 1] += P[j + 1] * e; p[v + 2] += P[j + 2] * e; n[v] += N[j] * s; n[v + 1] += N[j + 1] * s; n[v + 2] += N[j + 2] * s; } }
      a.position.needsUpdate = a.normal.needsUpdate = true;
    }
  }

  async viste(url, materiales) {
    if (this.puesta === url) return; this.puesta = url; const [h, P] = await abre(url); if (this.puesta !== url) return;  // cambió de idea mientras bajaba
    const vieja = this.ropa; this.ropa = {}; for (const [n, L] of Object.entries(h.mallas)) { const m = this.agrega(n, P, L, this.ropa); m.material = materiales[n]; }
    for (const m of Object.values(vieja)) { this.grupo.remove(m); m.geometry.dispose(); }
    for (const n of ['piel_cuerpo', 'piel_cara']) { const m = this.mallas[n]; m.geometry.setIndex(new THREE.BufferAttribute(P['ver.' + n] || m.userData.entero, 1)); }
  }

  /** Datos fijos de cada articulación: ejes, rumbos y dónde va cada hueso de torsión. */
  prepara() {
    const { I, reposo: R } = this, d = (a, b) => R[I[b]].clone().sub(R[I[a]]), eje = (a, b, c) => d(a, b).cross(d(b, c)).normalize(); this.eje = {}; this.torsion = [];
    for (const l of ['l', 'r']) {
      this.eje['lowerarm_' + l] = eje('upperarm_' + l, 'lowerarm_' + l, 'hand_' + l); this.eje['calf_' + l] = eje('thigh_' + l, 'calf_' + l, 'foot_' + l); this.eje['hand_' + l] = d('pinky_metacarpal_' + l, 'index_metacarpal_' + l).normalize().multiplyScalar(l === 'l' ? 1 : -1); this.eje['foot_' + l] = this.eje['ball_' + l] = new V(1, 0, 0);
      for (const [a, b, modo] of [['upperarm', 'lowerarm', 'raiz'], ['thigh', 'calf', 'raiz'], ['lowerarm', 'hand', 'punta'], ['calf', 'foot', 'punta']]) { const e = d(a + '_' + l, b + '_' + l), L = e.length(); e.normalize(); this.torsion.push({ a: I[a + '_' + l], b: I[b + '_' + l], e, modo, h: ['01', '02'].map(q => I[`${a}_twist_${q}_${l}`]).map(i => [i, Math.min(1, Math.max(0, R[i].clone().sub(R[I[a + '_' + l]]).dot(e) / L))]) }); }
    }
    this.musculos = this.meta.musculos.map((m, i) => ({ ...m, i: 52 + i, h: I[m.hueso] }));
    // rumbos: qué postura se parece más a hacia dónde apunta el brazo o el muslo
    this.rumbos = ['upperarm_l', 'upperarm_r', 'thigh_l', 'thigh_r'].map(h => { const L = this.musculos.filter(m => m.hueso === h), s = h.endsWith('_l') ? 1 : -1, r0 = d(h, h.replace('upperarm', 'lowerarm').replace('thigh', 'calf')).normalize(), D = [r0, ...L.map(m => new V(m.dato[0] * s, m.dato[1], m.dato[2]).normalize())], f = a => Math.exp(-((a / .95) ** 2)), M = D.map(a => D.map(b => f(a.angleTo(b)))); return { h: I[h], r0, D, L, f, inv: inversa(M) }; });
  }

  /** Reparte la torsión y prende los músculos según el ángulo de cada articulación. */
  ajusta() {
    const B = this.huesos, q = new K(), t = new K(), v = new V();
    for (const T of this.torsion) {
      if (T.modo === 'raiz') { giroEn(B[T.a].quaternion, T.e, t); for (const [i, u] of T.h) potencia(t, u - 1, B[i].quaternion); }
      else { giroEn(B[T.a].quaternion, T.e, t); B[T.a].quaternion.multiply(q.copy(t).invert()); B[T.b].quaternion.premultiply(t); giroAntes(B[T.b].quaternion, T.e, t); for (const [i, u] of T.h) potencia(t, u, B[i].quaternion); }
    }
    const W = this.pesos, grados = (b, e) => { const c = b.quaternion, z = c.w < 0 ? -1 : 1; return 2 * Math.atan2(z * (c.x * e.x + c.y * e.y + c.z * e.z), z * c.w) * 180 / Math.PI; };
    for (const m of this.musculos) {
      if (m.tipo === 'angulo') { const g = Math.abs(grados(B[m.h], this.eje[m.hueso])), a = m.dato > 100 ? 75 : 70; W[m.i] = m.dato > 100 ? Math.min(1.08, Math.max(0, (g - a) / (m.dato - a))) : g < m.dato ? g / m.dato : Math.max(0, 1 - (g - m.dato) / 65); }
      else if (m.tipo === 'firma') { const g = grados(B[m.h], this.eje[m.hueso]); W[m.i] = Math.min(1.1, Math.max(0, g / m.dato)); }
      else if (m.tipo === 'espalda') { let g = 0; for (let k = 1; k < 6; k++) { const s = B[this.I['spine_0' + k]].quaternion; g += 2 * (s.x * m.dato[0][0] + s.y * m.dato[0][1] + s.z * m.dato[0][2]) * Math.sign(s.w) * 180 / Math.PI / 5; } W[m.i] = Math.min(1, Math.max(0, g / m.dato[1])); }
    }
    for (const r of this.rumbos) { v.copy(r.r0).applyQuaternion(B[r.h].quaternion); const f = r.D.map(d => r.f(v.angleTo(d))); r.L.forEach((m, i) => { let s = 0; for (let k = 0; k < f.length; k++) s += r.inv[i + 1][k] * f[k]; W[m.i] = Math.min(1.05, Math.max(-.12, s)); }); }
  }
}

/** Parte del giro q alrededor del eje e, cuando el giro va primero (q = resto · giro). */
export function giroEn(q, e, o) { const p = q.x * e.x + q.y * e.y + q.z * e.z; o.set(e.x * p, e.y * p, e.z * p, q.w); const l = o.length(); if (l < 1e-6) return o.identity(); if (o.w < 0) { o.x *= -1; o.y *= -1; o.z *= -1; o.w *= -1; } return o.normalize(); }
/** Lo mismo cuando el giro va al final (q = giro · resto): el eje es el del padre y la parte es la misma. */
export const giroAntes = giroEn;
export function potencia(q, t, o) { const s = Math.sqrt(q.x * q.x + q.y * q.y + q.z * q.z); if (s < 1e-7) return o.identity(); const a = Math.atan2(s, q.w) * t, k = Math.sin(a) / s; return o.set(q.x * k, q.y * k, q.z * k, Math.cos(a)); }
function inversa(M) { const n = M.length, A = M.map((r, i) => [...r, ...r.map((_, j) => +(i === j))]); for (let i = 0; i < n; i++) { let p = i; for (let k = i + 1; k < n; k++) if (Math.abs(A[k][i]) > Math.abs(A[p][i])) p = k; [A[i], A[p]] = [A[p], A[i]]; const d = A[i][i]; for (let j = 0; j < 2 * n; j++) A[i][j] /= d; for (let k = 0; k < n; k++) if (k !== i) { const f = A[k][i]; for (let j = 0; j < 2 * n; j++) A[k][j] -= f * A[i][j]; } } return A.map(r => r.slice(n)); }
