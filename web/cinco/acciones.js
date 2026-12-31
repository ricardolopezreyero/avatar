// RLR · Actúa recetas: base, brazos que van a un punto, manos que agarran, cara, mirada y objetos — Ricardo López Reyero
import * as THREE from 'three';
import { base3, suave } from './mueve.js';
import { articula } from './articula.js';
import { objeto, ambiente } from './objetos.js';
const _RLR = 'Ricardo López Reyero', V = THREE.Vector3, K = THREE.Quaternion, G = Math.PI / 180, Y = new V(0, 1, 0), M4 = new THREE.Matrix4();
/** Lugares del cuerpo: hueso y punto con la persona de pie (metros). */
const CUERPO = { boca: ['head', 0, 1.573, .112], labio_popote: ['head', 0, 1.573, .118], nariz: ['head', 0, 1.606, .125], frente: ['head', 0, 1.68, .102], ojos: ['head', 0, 1.643, .10], mejilla_l: ['head', .048, 1.585, .084], mejilla_r: ['head', -.048, 1.585, .084], oreja_l: ['head', .088, 1.62, -.006], oreja_r: ['head', -.088, 1.62, -.006], coronilla: ['head', 0, 1.765, -.01], pelo_l: ['head', .098, 1.69, .02], pelo_r: ['head', -.098, 1.69, .02], pelo_l2: ['head', .115, 1.52, .0], pelo_r2: ['head', -.115, 1.52, .0], nuca: ['neck_02', 0, 1.53, -.075], pecho: ['spine_05', 0, 1.36, .105], hombro_l: ['clavicle_l', .15, 1.445, -.02], hombro_r: ['clavicle_r', -.15, 1.445, -.02], espalda: ['spine_04', 0, 1.27, -.085], espalda_l: ['spine_04', .07, 1.28, -.09], espalda_r: ['spine_04', -.07, 1.28, -.09], espalda_baja: ['spine_02', 0, 1.09, -.06], panza: ['spine_02', 0, 1.10, .118], cadera_l: ['pelvis', .155, 1.03, .02], cadera_r: ['pelvis', -.155, 1.03, .02], muslo_l: ['thigh_l', .10, .72, .095], muslo_r: ['thigh_r', -.10, .72, .095], rodilla_l: ['calf_l', .115, .50, .065], rodilla_r: ['calf_r', -.115, .50, .065], empeine_l: ['foot_l', .145, .075, .065], empeine_r: ['foot_r', -.145, .075, .065], brazo_l: ['upperarm_l', .235, 1.30, .01], brazo_r: ['upperarm_r', -.235, 1.30, .01], antebrazo_l: ['lowerarm_l', .375, 1.11, .07], mano_l: ['hand_l', .455, 1.0, .15], mano_r: ['hand_r', -.455, 1.0, .15] };
const CORTO = { pelo_r2: ['head', -.045, 1.79, -.155] };          // el pelo corto termina arriba de la nuca
export const lugares = Object.keys(CUERPO);

const parte = (T, t) => { let i = 0; while (i < T.length - 1 && T[i + 1].t <= t) i++; const a = T[i], b = T[i + 1]; return b && t > a.t ? [a, b, suave((t - a.t) / (b.t - a.t))] : [a, a, 0]; };

/** Una persona dentro de una acción. */
class Actor {
  constructor(obra, m, r, sitio) { Object.assign(this, { obra, m, r, sitio }); this.hechos = {}; this.w = { l: 0, r: 0 }; this.ef = { l: {}, r: {} }; this.previo = { l: null, r: null };
    m.antes = dt => this.antes(dt); m.enBrazos = dt => this.brazos(dt); m.despues = dt => this.despues(dt); }
  get t() { return this.obra.t; }
  /** Convierte un nombre o unas coordenadas en un punto del mundo. */
  punto(a, o = new V()) {
    if (Array.isArray(a)) return o.set(...a).applyMatrix4(this.sitio.matrixWorld); let m = this.m, q = a;
    if (a.startsWith('otra.')) { m = this.obra.actores.find(x => x !== this).m; q = a.slice(5); } if (a === 'camara') return o.copy(this.obra.cam.position);
    if (a === 'frente_lejos') return o.set(0, 1.5, 6).applyMatrix4(this.sitio.matrixWorld);
    if (q.includes(':')) { const [n, p] = q.split(':'), ob = this.obra.cosas[n]; ob.g.updateWorldMatrix(true, false); return o.copy(ob.puntos[p] || o.set(0, 0, 0)).applyMatrix4(ob.g.matrixWorld); }
    if (this.obra.cosas[q]) return o.setFromMatrixPosition(this.obra.cosas[q].g.matrixWorld); if (!CUERPO[q]) throw new Error('No conozco el punto ' + q);
    const [h, x, y, z] = m.cuerpo.hombre && CORTO[q] || CUERPO[q], i = m.I[h], k = m.cuerpo.hombre ? 1.07 : 1; return o.set(x * k, m.cuerpo.alto(y), z * k).sub(m.R[i]).applyMatrix4(m.B[i].matrixWorld);
  }
  /** Giro del marco: el del lugar, o el del cuerpo (sólo hacia dónde mira). */
  marco(n) { if (n === 'cabeza') return new K().setFromRotationMatrix(M4.extractRotation(this.m.B[this.m.I.head].matrixWorld)); if (n === 'tronco') return new K().setFromRotationMatrix(M4.extractRotation(this.m.B[this.m.I.spine_05].matrixWorld)); if (n === 'cuerpo') { const z = new V(0, 0, 1).applyMatrix4(M4.extractRotation(this.m.B[this.m.I.spine_05].matrixWorld)); return new K().setFromAxisAngle(Y, Math.atan2(z.x, z.z)); } return this.sitio.getWorldQuaternion(new K()); }

  antes(dt) {
    const { m, r, t } = this, B = m.B, I = m.I;
    for (const c of r.base || []) if (t >= c.t && !this.hechos['b' + c.t]) { this.hechos['b' + c.t] = 1; const p = m.base(c.clip, { desde: c.desde, v: (c.v ?? 1) * this.obra.prisa, funde: c.t === 0 && this.obra.t < .05 ? (this.obra.corte ? 0 : .4) : c.funde ?? .35, rumbo: this.obra.yaw(this) + (c.rumbo || 0) * G, lugar: c.lugar ? new V(c.lugar[0], 0, c.lugar[1]).applyMatrix4(this.sitio.matrixWorld) : c.sigue ? undefined : new V().setFromMatrixPosition(this.sitio.matrixWorld) }); if (c.t === 0 && this.obra.corte) { m.pistas.splice(0, m.pistas.length - 1); p.w = 1; m.bib.lee(c.clip, p.t, p.Q, p.C); p.avanza(0); const a = p; for (let i = 0; i < m.idx.length; i++) B[m.idx[i]].quaternion.copy(a.Q[i]); B[1].quaternion.premultiply(new K().setFromAxisAngle(Y, a.rumbo)); B[1].position.copy(a.mundo); } }
    if (r.cadera) { const [a, b, s] = parte(r.cadera, t), f = k => { const w = k?.w ?? (k ? 1 : 0); return w; }, wa = f(a), wb = f(b), w = wa + (wb - wa) * s; if (w > 0) { const x = a && a.w !== 0 ? a : b, y = b && b.w !== 0 ? b : a, P = new V(...x.p).lerp(new V(...y.p), s).applyMatrix4(this.sitio.matrixWorld), g = k => k.r ? k.r.reduce((q, [e, a]) => q.multiply(new K().setFromAxisAngle(new V(+(e === 'x'), +(e === 'y'), +(e === 'z')), a * G)), new K()) : new K().setFromEuler(new THREE.Euler(...(k.g || [0, 0, 0]).map(q => q * G), 'YXZ')), Q = g(x).slerp(g(y), s).premultiply(this.marco()); B[1].position.lerp(P, w); B[1].quaternion.slerp(Q, w); } }
    for (const [h, T] of Object.entries(r.huesos || {})) for (const H of h.endsWith('_') ? [h + 'l', h + 'r'] : [h]) { const [a, b, s] = parte(T, t), v = k => k ? k.w ?? 1 : 0, w = v(a) + (v(b) - v(a)) * s; if (w <= 0) continue; const x = a && v(a) ? a : b, y = b && v(b) ? b : a, q = k => articula(m, H, { doblar: k.d || 0, lado: k.l || 0, giro: k.g || 0 }), Q = q(x).slerp(q(y), s); if (T[0].suma) { B[I[H]].quaternion.multiply(new K().slerp(Q, w)); } else B[I[H]].quaternion.slerp(Q, w); }
    if (r.mueve) for (const h of r.mueve) { const e = Math.sin((t - (h.de || 0)) * Math.PI * 2 * h.hz + (h.fase || 0)) * suave((t - (h.de || 0)) / .3) * (1 - suave((t - (h.a || 1e9) + .3) / .3)); if (e) for (const H of [h.h]) B[I[H]].quaternion.multiply(articula(m, H, { doblar: (h.d || 0) * e, lado: (h.l || 0) * e, giro: (h.g || 0) * e })); }
    if (r.pies) { this.m.cuerpo.grupo.updateMatrixWorld(true); for (const l of ['l', 'r']) { const T = r.pies[l]; if (!T) continue; const [a, b, s] = parte(T, t), v = k => k ? k.w ?? 1 : 0, w = v(a) + (v(b) - v(a)) * s; if (w <= 0) continue; const x = a && v(a) ? a : b, y = b && v(b) ? b : a, P = this.punto(x.p).lerp(this.punto(y.p, new V()), s); P.y += (Math.max(x.arco || 0, 0)) * Math.sin(Math.PI * s); const q = k => new K().setFromEuler(new THREE.Euler((k.g?.[0] || 0) * G, (k.g?.[1] || 0) * G, (k.g?.[2] || 0) * G, 'YXZ')).premultiply(this.marco()); const rd = x.rodilla || y.rodilla; m.pisa(l, P, q(x).slerp(q(y), s), w, rd ? new V(...rd).applyQuaternion(this.marco()) : null); } }
    for (const c of r.cara || []) if (t >= c.t && !this.hechos['c' + c.t]) { this.hechos['c' + c.t] = 1; m.ponCara(c.cara, Math.max(1, Math.min(3, (c.nivel || 2) + this.obra.sube)), c.dt ?? .28); }
    for (const c of r.dice || []) if (t >= c.t && !this.hechos['d' + c.t]) { this.hechos['d' + c.t] = 1; m.di(c.texto); }
    const mi = r.mirada && parte(r.mirada, t); if (mi) { const [a, b, s] = mi, k = s > .02 ? b : a || b; if (k.a) m.vida.mirar.copy(this.punto(k.a)); const fa = (a || b).f ?? 1, fb = b.f ?? 1; m.fuerzaMirada = fa + (fb - fa) * s; m.vida.fija = !!k.fija; } else { m.vida.mirar.copy(this.punto('frente_lejos')); m.fuerzaMirada = r.sinMirada ? 0 : 1; }
    const tr = r.torso && parte(r.torso, t); if (tr) { const [a, b, s] = tr, z = [0, 0, 0], A = a?.g || z, C = b.g || z; m.torsoMeta = A.map((q, i) => q + (C[i] - q) * s); } else m.torsoMeta = [0, 0, 0];
  }

  /** Punto de la mano (en sus ejes) que tiene que llegar. */
  efector(l, k) {
    const m = this.m, h = m.B[m.I['hand_' + l]], T = m['largo_' + l], p = m['palma_' + l], n = k.e || 'palma', tiene = Object.values(this.obra.cosas).find(o => o.enMano === l && o.dueno === this);
    if (tiene && n.includes(':')) { const q = tiene.puntos[n.split(':')[1]] || new V(); if (!tiene.qMano) { const { q: a, e } = this.agarre(tiene, l); tiene.qMano = a; tiene.pMano = e; } return q.clone().applyQuaternion(tiene.qMano).add(tiene.pMano); }
    const tip = (d, x) => { const b = m.B[m.I[`${d}_03_${l}`]], e = m.dedos[l][d].e; b.updateWorldMatrix(true, false); h.updateWorldMatrix(true, false); return e.clone().multiplyScalar(x).applyMatrix4(b.matrixWorld).applyMatrix4(new THREE.Matrix4().copy(h.matrixWorld).invert()); };
    if (n === 'punta') return tip('index', .022); if (n === 'pinza') return tip('index', .019).add(tip('thumb', .024)).multiplyScalar(.5); if (n === 'yemas') return tip('middle', .021); if (n === 'muneca') return new V(); const r = k.r ?? 0; return T.clone().multiplyScalar(k.lejos ?? .082).addScaledVector(p, .021 + r);
  }
  /** Cómo queda un objeto en la mano (giro y lugar en ejes de la mano). */
  agarre(ob, l) { const m = this.m, s = l === 'l' ? -1 : 1, f = ob.f.clone(), p = ob.p.clone(); f.x *= s === 1 ? 1 : -1; p.x *= s === 1 ? 1 : -1; const q = base3(f, p, m['largo_' + l], m['palma_' + l]); const e = this.efector(l, { e: ob.en === 'palma' ? 'palma' : ob.en, r: ob.radio, lejos: ob.bajo ? .082 : undefined }); return { q, e }; }
  giroMano(l, k) {
    const m = this.m, F = this.marco(k.marco || this.r.marco || 'cuerpo'); if (k.toma) { const ob = this.obra.cosas[k.toma], { q } = this.agarre(ob, l); return ob.g.getWorldQuaternion(new K()).multiply(q.invert()); }
    if (k.go) { const ob = Object.values(this.obra.cosas).find(o => o.enMano === l && o.dueno === this) || this.obra.cosas[k.de]; const { q } = this.agarre(ob, l); return F.multiply(new K().setFromEuler(new THREE.Euler(...k.go.map(x => x * G), 'YXZ'))).multiply(q.invert()); }
    if (k.g) { const f = new V(k.g[0], k.g[1], k.g[2]).normalize(), p = new V(k.g[3], k.g[4], k.g[5]); p.addScaledVector(f, -p.dot(f)).normalize(); return F.multiply(base3(m['largo_' + l], m['palma_' + l], f, p)); } return null;
  }
  /** Dónde va la muñeca para esta clave. */
  meta(l, k) { const q = this.giroMano(l, k); if (k.toma) { const ob = this.obra.cosas[k.toma], { q: qo, e } = this.agarre(ob, l), c = new V().applyMatrix4(ob.g.matrixWorld); return { q, p: c, e }; } const p = this.punto(k.a, new V()); if (k.mas) p.add(new V(...k.mas).applyQuaternion(this.marco(k.marco || this.r.marco || 'cuerpo'))); if (k.vaiven) { const [x, y, z, hz] = k.vaiven; p.add(new V(x, y, z).multiplyScalar(Math.sin(this.t * hz * Math.PI * 2)).applyQuaternion(this.marco(k.marco || 'cuerpo'))); } if (k.circulo) { const [rx, ry, hz] = k.circulo, a = this.t * hz * Math.PI * 2; p.add(new V(rx * Math.cos(a), ry * Math.sin(a), 0).applyQuaternion(this.marco(k.marco || 'cuerpo'))); } const e = this.efector(l, k); return { q, p, e }; }
  brazos(dt) {
    const m = this.m, r = this.r, t = this.t; m.cuerpo.grupo.updateMatrixWorld(true);
    for (const l of (r.orden || ['r', 'l'])) {
      const T = r.brazo?.[l]; if (!T && r.apoya) this.apoya(l, r.apoya); if (!T) { const F = r.mano?.[l]; if (F) for (const c of F) if (t >= c.t && !this.hechos['m' + l + c.t]) { this.hechos['m' + l + c.t] = 1; m.ponMano(l, c.mano, c.dt ?? .3); } continue; }
      for (const c of T) if (c.mano && t >= c.t - (c.antes ?? .25) && !this.hechos['m' + l + c.t]) { this.hechos['m' + l + c.t] = 1; m.ponMano(l, c.mano, c.dt ?? .32); }
      const [a, b, s] = parte(T, t), va = k => k && (k.a || k.toma) ? k.w ?? 1 : 0, w0 = va(a), w1 = va(b), w = (w0 + (w1 - w0) * s) * this.obra.w; if (w <= .001) continue;
      const x = w0 ? a : b, y = w1 ? b : a, A = this.meta(l, x), C = y === x ? A : this.meta(l, y);
      const p = A.p.clone().lerp(C.p, s); p.y += (y.arco ?? 0) * Math.sin(Math.PI * s); if (y.saca) p.addScaledVector(new V(...y.saca).applyQuaternion(this.marco('cuerpo')), Math.sin(Math.PI * s));
      m.toca(l, p, A.e.clone().lerp(C.e, s), A.q && C.q ? A.q.clone().slerp(C.q, s) : A.q || C.q, w, (x.codo || 0) + ((y.codo || 0) - (x.codo || 0)) * s);
    }
  }
  /** La palma se queda quieta en el piso mientras la captura la trae abajo. */
  apoya(l, [de, a]) {
    const m = this.m, h = m.B[m.I['hand_' + l]], e = this.efector(l, {}), P = e.clone().applyMatrix4(h.matrixWorld), S = (this.piso ||= {})[l] ||= { w: 0, p: null }, w = 1 - suave((P.y - de) / (a - de)); if (w > .5 && !S.p) S.p = P.clone().setY(.004); if (w < .2 || (S.p && Math.hypot(S.p.x - P.x, S.p.z - P.z) > .16)) S.p = null; S.w += ((S.p ? 1 : 0) - S.w) * .3; if (S.p) S.u = S.p.clone(); if (S.w < .02 || !S.u) return;
    const f = m['largo_' + l].clone().applyMatrix4(M4.extractRotation(h.matrixWorld)).setY(0); const ad = new V(0, 0, 1).applyMatrix4(M4.extractRotation(m.B[m.I.spine_05].matrixWorld)), arr = new V(0, 1, 0).applyMatrix4(M4.extractRotation(m.B[m.I.spine_05].matrixWorld)).setY(0); if (arr.lengthSq() > .1) f.copy(arr); f.normalize(); m.toca(l, S.u, e, base3(m['largo_' + l], m['palma_' + l], f, new V(0, -1, 0)), suave(S.w), 10);
  }
  despues() { const m = this.m; for (const ob of Object.values(this.obra.cosas)) if (ob.dueno === this && ob.enMano) { const h = m.B[m.I['hand_' + ob.enMano]], { q, e } = this.agarre(ob, ob.enMano); ob.qMano = q; ob.pMano = e; const Q = new K().setFromRotationMatrix(M4.extractRotation(h.matrixWorld)); ob.g.position.copy(e).applyMatrix4(h.matrixWorld); ob.g.quaternion.copy(Q).multiply(q); ob.g.updateMatrixWorld(true); } }
}

/** Una acción completa: escenario, una o dos personas y su tiempo. */
export class Obra {
  constructor(r, { E, cam, piso, P, otra, corte = false, nivel = 2, lugar = new V(), rumbo = 0 }) {
    Object.assign(this, { r, E, cam, piso, corte, t: 0, w: 1, sube: nivel - 2, prisa: [.8, 1, 1.25][nivel - 1] }); this.g = new THREE.Group(); this.g.position.copy(lugar); this.g.rotation.y = rumbo; E.add(this.g); this.g.updateMatrixWorld(true); this.cosas = {}; this.actores = []; this.err = [];
    if (r.ambiente) this.amb = ambiente(E, piso, r.ambiente.tipo || r.ambiente, r.ambiente);
    for (const o of r.objetos || []) { const ob = objeto(o.tipo, o); ob.g.position.set(...(o.en || [0, 0, 0])); ob.g.rotation.set(...(o.g || [0, 0, 0]).map(x => x * G), 'YXZ'); if (o.esc) ob.g.scale.setScalar(o.esc); this.g.add(ob.g); this.g.updateMatrixWorld(true); E.attach(ob.g); ob.agarra = o.agarra || []; ob.pega = o.pega; this.cosas[o.id || o.tipo] = ob; }
    this.actores.push(new Actor(this, P.m, r, this.g)); P.m.vida.ritmo = r.vida?.ritmo ?? 14; P.m.vida.hondo = (r.vida?.hondo ?? 1) * [.8, 1, 1.4][nivel - 1]; P.m.vida.inquieta = r.vida?.inquieta ?? 1;
    if (r.otra && otra) { const s = new THREE.Group(); s.position.set(r.otra.lugar[0], 0, r.otra.lugar[1]); s.rotation.y = (r.otra.lugar[2] || 0) * G; this.g.add(s); this.g.updateMatrixWorld(true); this.actores.push(new Actor(this, otra.m, r.otra, s)); }
  }
  yaw(a) { const z = new V(0, 0, 1).transformDirection(a.sitio.matrixWorld); return Math.atan2(z.x, z.z); }
  /** Avanza el reloj; los motores se mueven aparte. */
  avanza(dt) {
    this.t += dt * this.prisa; if (this.r.bucle && this.t >= this.r.dura) { this.t -= this.r.dura; for (const a of this.actores) a.hechos = Object.fromEntries(Object.entries(a.hechos).filter(([k]) => k[0] === 'b')); }
    if (this.amb) this.amb.tic(this.t, dt);
    for (const ob of Object.values(this.cosas)) {
      let en = ob.enMano, du = ob.dueno; for (const c of ob.agarra) if (this.t >= c[0]) { en = c[1]; du = this.actores[c[2] || 0]; } if (this.r.bucle && ob.agarra[0] && this.t < ob.agarra[0][0]) { en = null; du = null; }
      if (en !== ob.enMano || du !== ob.dueno) { ob.enMano = en; ob.dueno = du; if (en) ob.casa ||= [ob.g.position.clone(), ob.g.quaternion.clone()]; else if (ob.casa && !ob.o.suelta) { ob.vuelve = 0; ob.de = [ob.g.position.clone(), ob.g.quaternion.clone()]; } }
      if (!ob.enMano && ob.vuelve !== undefined && ob.vuelve < 1) { ob.vuelve = Math.min(1, ob.vuelve + dt / .12); const s = suave(ob.vuelve); ob.g.position.lerpVectors(ob.de[0], ob.casa[0], s); ob.g.quaternion.slerpQuaternions(ob.de[1], ob.casa[1], s); ob.g.updateMatrixWorld(true); }
    }
    this.r.tic?.(this, dt); TIC[this.r.especial]?.(this, dt);
  }
  /** Después de mover a todos: objetos que cuelgan del cuerpo y medida de qué tan cerca quedó la mano. */
  cierra(dt) {
    for (const ob of Object.values(this.cosas)) if (ob.pega) { const [h, p, g] = ob.pega, a = this.actores[ob.o.de || 0], b = a.m.B[a.m.I[h]]; ob.g.position.set(...p).sub(a.m.R[a.m.I[h]]).applyMatrix4(b.matrixWorld); ob.g.quaternion.setFromRotationMatrix(M4.extractRotation(b.matrixWorld)).multiply(new K().setFromEuler(new THREE.Euler(...(g || [0, 0, 0]).map(x => x * G)))); }
    FIN[this.r.especial]?.(this, dt);
  }
  /** Distancia (mm) entre lo que debía tocar y lo que tocó, en este instante. */
  mide() { const o = []; for (const a of this.actores) for (const l of ['l', 'r']) { const T = a.r.brazo?.[l]; if (!T) continue; for (const k of T) if (Math.abs(this.t - k.t) < .02 && (k.a || k.toma) && (k.w ?? 1) === 1) { const h = a.m.B[a.m.I['hand_' + l]], M = a.meta(l, k); const d = M.e.clone().applyMatrix4(h.matrixWorld).distanceTo(M.p); o.push([l, k.t, k.toma || k.a, Math.round(d * 1000)]); } } for (const [t, A, B, x] of this.r.mide || []) if (Math.abs(this.t - t) < .02) { const a = this.actores[0], d = Math.round(a.punto(A, new V()).distanceTo(a.punto(B, new V())) * 1000); o.push(['mide', t, A + '-' + B, d > x ? d : 0, d]); } return o; }
  acaba() { for (const a of this.actores) { a.m.antes = a.m.enBrazos = a.m.despues = null; a.m.torsoMeta = [0, 0, 0]; a.m.fuerzaMirada = 1; a.m.vida.fija = false; a.m.vida.ritmo = 14; a.m.vida.hondo = 1; a.m.vida.inquieta = 1; a.m.ponMano('l', 'suelta'); a.m.ponMano('r', 'suelta'); a.m.ponCara('neutra', 2, .35); } for (const ob of Object.values(this.cosas)) { ob.g.removeFromParent(); ob.g.traverse(o => { o.geometry?.dispose(); }); } this.amb?.quita(); this.E.remove(this.g); }
}

/** Cosas que cambian de forma: la puerta que gira, la toalla que cuelga, las agujetas. */
const TIC = {
  remo(o) { const q = o.cosas.remo, a = o.t * Math.PI * 2 * .42, r = Math.sin(a), f = Math.cos(a); q.g.position.set(.05 * f * 0, .50 + .03 * Math.abs(r), .34 + .02 * f); q.g.rotation.set(0, .42 * f * Math.sign(r || 1) * 1, -.42 * r, 'YXZ'); q.g.updateMatrixWorld(true); const A = o.actores[0]; A.r.torso = [{ t: 0, g: [6 + 2 * Math.abs(r), -14 * f * Math.sign(r || 1), 3 * r] }]; },
  paraca(o, dt) { const j = suave((o.t - 1.2) / 1.2) * (1 - suave((o.t - 4.6) / 1.4)); o.giro = (o.giro || 0) + dt * j * -.75; const A = o.actores[0]; A.r.cadera[0].g = [6 + 2 * Math.sin(o.t * 1.3), o.giro / G, -11 * j + 1.5 * Math.sin(o.t)]; const p = o.cosas.paracaidas.g; p.position.set(0, 1.52, -.06); p.rotation.set(.03 * Math.sin(o.t), o.giro, -.26 * j + .02 * Math.sin(o.t), 'YXZ'); p.updateMatrixWorld(true); },
  puerta(o) { const p = o.cosas.puerta, t = o.t, pal = p.g.userData.palanca, h = p.g.userData.hoja, r = o.r.puerta; const e = suave((t - r.baja[0]) / (r.baja[1] - r.baja[0])) * (1 - suave((t - r.sube[0]) / (r.sube[1] - r.sube[0]))); pal.rotation.z = -e * .62; const s = suave((t - r.abre[0]) / (r.abre[1] - r.abre[0])); h.rotation.y = s * (r.grados || 62) * G; p.g.updateMatrixWorld(true); const loc = v => v.applyMatrix4(new THREE.Matrix4().copy(p.g.matrixWorld).invert()); p.puntos.palanca = loc(new V(.075, 0, -.05).applyMatrix4(pal.matrixWorld)); p.puntos.cerradura = loc(new V(-.775, 1.13, -.031).applyMatrix4(h.matrixWorld)); },
  tenedor(o) { const b = o.cosas.tenedor?.g.getObjectByName('bocado'); if (b) b.visible = (o.r.bocado || []).some(([a, z]) => o.t >= a && o.t < z); },
};
const FIN = {
  clavado(o, dt) { if (!o.gotas) { const n = 260, g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); o.gotas = new THREE.Points(g, new THREE.PointsMaterial({ color: '#f4fbff', size: .035, transparent: true, opacity: .9 })); o.gotas.frustumCulled = false; o.gotas.visible = false; o.g.add(o.gotas); o.vel = Array.from({ length: n }, () => { const a = Math.random() * 6.28, r = Math.random(); return new V(Math.cos(a) * r * 1.3, 1.6 + Math.random() * 2.4 * (1.2 - r), Math.sin(a) * r * 1.3 + .5); }); } const c = o.actores[0].punto('coronilla'), P = o.gotas.geometry.attributes.position; if (!o.cae && c.y < -.05) { o.cae = o.t; o.gotas.visible = true; for (let i = 0; i < P.count; i++) P.setXYZ(i, c.x, -.1, c.z); } if (o.cae) { for (let i = 0; i < P.count; i++) { const v = o.vel[i]; v.y -= 9.8 * dt; P.setXYZ(i, P.getX(i) + v.x * dt, P.getY(i) + v.y * dt, P.getZ(i) + v.z * dt); } P.needsUpdate = true; } },
  toalla(o) { const q = o.cosas.toalla, a = o.actores[0], { geo, b } = q.g.userData.tela, P = geo.attributes.position, L = a.punto('mano_l'), R = a.punto('mano_r'), C = a.punto(o.r.toalla || 'espalda'), F = a.marco('tronco'), at = new V(0, 0, -1).applyQuaternion(F); q.g.position.set(0, 0, 0); q.g.quaternion.identity(); const c = new V(), d = new V(); for (let i = 0; i < P.count; i++) { const u = b[i * 3] / .95 + .5, v = b[i * 3 + 1] / .5 + .5; const w = Math.sin(Math.PI * u); c.copy(R).lerp(L, u); d.copy(C).addScaledVector(at, .035); const k = Math.pow(w, .55); c.lerp(d.addScaledVector(L.clone().sub(R).normalize(), (u - .5) * .36), k); c.y += (v - .72) * .34 * (.35 + .65 * w); c.addScaledVector(at, .012 * Math.sin(u * 40 + v * 3) * (1 - v)); P.setXYZ(i, c.x, c.y, c.z); } P.needsUpdate = true; geo.computeVertexNormals(); geo.computeBoundingSphere(); q.g.children[0].frustumCulled = false; },
  agujetas(o) { const q = o.cosas.agujeta, a = o.actores[0], g = q.g; g.position.set(0, 0, 0); g.quaternion.identity(); while (g.children.length) { g.children[0].geometry.dispose(); g.remove(g.children[0]); } const c = a.punto('empeine_' + (o.r.pie || 'r')), t = o.t, pi = l => { const h = a.m.B[a.m.I['hand_' + l]]; return a.efector(l, { e: 'pinza' }).applyMatrix4(h.matrixWorld); }; for (const l of ['l', 'r']) { const s = l === 'l' ? 1 : -1, e = o.r.lazo && t > o.r.lazo ? c.clone().add(new V(s * .05, .012, .01)) : pi(l), m = c.clone().lerp(e, .5); m.y += .012; const cu = new THREE.CatmullRomCurve3([c, m, e, e.clone().add(new V(s * .012, -.03, .01))]); const h = new THREE.Mesh(new THREE.TubeGeometry(cu, 20, .0022, 6), g.userData.mat); h.castShadow = true; g.add(h); } },
};
