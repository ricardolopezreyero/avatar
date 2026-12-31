// RLR · El motor de movimiento, por capas: base, brazos, manos, cara, mirada y vida — Ricardo López Reyero
import * as THREE from 'three';
const _RLR = 'Ricardo López Reyero', V = THREE.Vector3, K = THREE.Quaternion, G = Math.PI / 180;
export const suave = t => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };
const mezcla = (a, b, t) => a + (b - a) * t, azar = (a, b) => a + Math.random() * (b - a);
const q1 = new K(), q2 = new K(), q3 = new K(), v1 = new V(), v2 = new V(), v3 = new V(), v4 = new V(), v5 = new V(), m1 = new THREE.Matrix4();

/** Un movimiento capturado: giros de 25 huesos por cuadro. */
export class Biblioteca {
  constructor(h, P) { this.d = P.d; this.clips = h.clips; this.H = h.huesos; this.ancho = h.huesos.length * 3 + 3; }
  /** Escribe en Q (giros locales) y C (cadera) la postura del clip en el segundo t. */
  lee(n, t, Q, C) {
    const c = this.clips[n], u = Math.min(1, Math.max(0, t / c.dura)) * (c.cuadros - 1), a = Math.min(Math.floor(u), c.cuadros - 2), f = u - a, A = c.en + a * this.ancho, B = A + this.ancho, d = this.d, e = 1 / 32767;
    for (let i = 0; i < this.H.length; i++) {
      const k = i * 3, x = d[A + k] * e, y = d[A + k + 1] * e, z = d[A + k + 2] * e, w = Math.sqrt(Math.max(0, 1 - x * x - y * y - z * z)); let X = d[B + k] * e, Y = d[B + k + 1] * e, Z = d[B + k + 2] * e, W = Math.sqrt(Math.max(0, 1 - X * X - Y * Y - Z * Z)); if (x * X + y * Y + z * Z + w * W < 0) { X = -X; Y = -Y; Z = -Z; W = -W; }
      Q[i].set(mezcla(x, X, f), mezcla(y, Y, f), mezcla(z, Z, f), mezcla(w, W, f)).normalize();
    }
    const k = this.H.length * 3; C.set(mezcla(d[A + k], d[B + k], f) * 8 * e, mezcla(d[A + k + 1], d[B + k + 1], f) * 8 * e, mezcla(d[A + k + 2], d[B + k + 2], f) * 8 * e);
  }
}

/** Una pista: el clip que está sonando, con su avance por el piso. */
class Pista {
  constructor(m, n, o = {}) { this.m = m; this.n = n; this.c = m.bib.clips[n]; this.t = o.desde || 0; this.v = o.v ?? 1; this.Q = m.bib.H.map(() => new K()); this.C = new V(); this.w = 0; this.o = o; this.fin = false; }
  avanza(dt) {
    this.t += dt * this.v; const m = this.m, D = this.c.dura;
    if (this.c.bucle) while (this.t >= D) { this.t -= D; v1.set(this.c.paso[0], 0, this.c.paso[2]).applyAxisAngle(Y, this.rumbo); this.lugar.add(v1); }
    else if (this.t >= D) { this.t = D; this.fin = true; }
    m.bib.lee(this.n, this.t, this.Q, this.C); this.C.multiplyScalar(m.cuerpo.paso); this.mundo = v1.set(this.C.x, 0, this.C.z).applyAxisAngle(Y, this.rumbo).add(this.lugar).clone(); this.mundo.y = this.C.y;
  }
}
const Y = new V(0, 1, 0);

/** Topes de cada articulación, en grados, a partir de esqueleto.json. */
const CADENA = l => ['clavicle_' + l, 'upperarm_' + l, 'lowerarm_' + l, 'hand_' + l];

export class Motor {
  constructor(cuerpo, bib, manos, caras, topes) {
    Object.assign(this, { cuerpo, bib, manos, caras, topes }); const I = cuerpo.I; this.idx = bib.H.map(h => I[h]); this.pistas = []; this.B = cuerpo.huesos; this.I = I; this.R = cuerpo.reposo;
    this.reloj = 0; this.capa = {}; this.amplio = 1; this.prisa = 1;
    this.brazo = { l: this.nuevoBrazo('l'), r: this.nuevoBrazo('r') }; this.mano = { l: { de: 'suelta', a: 'suelta', w: 1, dt: .3 }, r: { de: 'suelta', a: 'suelta', w: 1, dt: .3 } };
    this.dedos = {}; for (const l of ['l', 'r']) this.dedos[l] = this.ejesMano(l);
    this.cara = new Float32Array(52); this.caraMeta = new Float32Array(52); this.caraRapida = .18; this.manual = {};
    this.vida = { respira: 0, ritmo: 14, hondo: 1, parpadea: azar(1, 4), pp: 9, dobles: 0, mirar: new V(0, 1.6, 3), ojo: [0, 0], ojoMeta: [0, 0], salto: 0, peso: 0, pesoMeta: 0, pesoT: 8, dedo: 0, sem: Array.from({ length: 12 }, () => Math.random() * 100), prendida: true }; this.giroCabeza = [0, 0]; this.torso = [0, 0, 0]; this.torsoMeta = [0, 0, 0]; this.fuerzaMirada = 1;
    this.quieta = { lugar: new V(), rumbo: 0 };
  }

  // ---------- base ----------
  /** Cambia de movimiento con una mezcla; sigue desde donde está parada. */
  base(n, o = {}) {
    if (!this.bib.clips[n]) throw new Error('No existe el movimiento ' + n); const p = new Pista(this, n, o), a = this.pistas.at(-1); p.funde = o.funde ?? .35; p.rumbo = o.rumbo ?? (a ? this.rumboDe(a) : 0); p.lugar = new V();
    this.bib.lee(n, p.t, p.Q, p.C); p.C.multiplyScalar(this.cuerpo.paso); const c = v2.set(p.C.x, 0, p.C.z).applyAxisAngle(Y, p.rumbo); if (o.lugar) p.lugar.copy(o.lugar); else if (a) p.lugar.set(a.mundo.x, 0, a.mundo.z).sub(c); p.mundo = new V(); p.w = a ? 0 : 1; this.pistas.push(p); return p;
  }
  rumboDe(p) { const q = p.Q[0]; v3.set(0, 0, 1).applyQuaternion(q); const y = Math.abs(v3.y) > .75 ? 0 : Math.atan2(v3.x, v3.z); return p.rumbo + y; }

  /** Sin capturas ni vida: el cuerpo de pie, para revisar articulaciones. */
  reposo(giros = {}) { for (const b of this.B) b.quaternion.identity(); this.B[1].position.copy(this.R[1]); this.cuerpo.pesos.fill(0); for (const [h, q] of Object.entries(giros)) this.B[this.I[h]].quaternion.copy(q); this.cuerpo.ajusta(); this.cuerpo.formas(); this.cuerpo.grupo.updateMatrixWorld(true); }

  paso(dt) {
    for (const l of ['l', 'r']) if (this.brazo[l].usa) this.brazo[l].usa--;
    this.reloj += dt; const P = this.pistas; for (const p of P) p.avanza(dt); for (let i = 1; i < P.length; i++) P[i].w = P[i].funde ? Math.min(1, P[i].w + dt / P[i].funde) : 1; while (P.length > 1 && P[1].w >= 1) P.shift();
    const B = this.B, a = P[0]; for (let i = 0; i < this.idx.length; i++) B[this.idx[i]].quaternion.copy(a.Q[i]); q1.setFromAxisAngle(Y, a.rumbo); B[1].quaternion.premultiply(q1); B[1].position.copy(a.mundo);
    for (let k = 1; k < P.length; k++) { const p = P[k], w = suave(p.w); for (let i = 1; i < this.idx.length; i++) B[this.idx[i]].quaternion.slerp(p.Q[i], w); q1.setFromAxisAngle(Y, p.rumbo).multiply(p.Q[0]); B[1].quaternion.slerp(q1, w); B[1].position.lerp(p.mundo, w); }
    if (this.antes) this.antes(dt);
    this.capas(dt); this.vive(dt); this.enBrazos ? this.enBrazos(dt) : this.brazos(dt); this.dedea(dt); this.gestos(dt); this.topa();
    if (this.fija) for (const [h, q] of Object.entries(this.fija)) if (this.I[h] !== undefined) this.B[this.I[h]].quaternion.copy(q);
    this.cuerpo.ajusta(); this.cuerpo.formas(); this.cuerpo.grupo.updateMatrixWorld(true); if (this.despues) this.despues(dt);
  }

  /** Capa de otro movimiento sólo en ciertos huesos: beber mientras camina, saludar mientras espera. */
  encima(n, huesos, o = {}) { const p = new Pista(this, n, o); p.rumbo = 0; p.lugar = new V(); p.mundo = new V(); p.sube = o.sube ?? .35; p.baja = o.baja ?? .4; p.hs = huesos; p.k = o.fuerza ?? 1; this.capa[o.id || 'a'] = p; return p; }
  capas(dt) {
    for (const [id, p] of Object.entries(this.capa)) { p.avanza(dt); const D = p.c.dura, e = p.c.bucle ? (p.sale ? 0 : 1) : p.t > D - p.baja || p.sale ? 0 : 1; p.w += Math.sign(e - p.w) * Math.min(Math.abs(e - p.w), dt / (e ? p.sube : p.baja)); const w = suave(p.w) * p.k; for (let i = 0; i < this.idx.length; i++) if (p.hs.has(this.bib.H[i])) this.B[this.idx[i]].quaternion.slerp(p.Q[i], w); if (!e && p.w <= 0) delete this.capa[id]; }
  }

  // ---------- vida ----------
  ruido(i, v) { const t = this.reloj * v + this.vida.sem[i]; return (Math.sin(t) + Math.sin(t * 2.31 + 1.7) * .5 + Math.sin(t * .43 + .6) * .8) / 2.3; }
  gira(h, x, y = 0, z = 0) { q3.set(Math.sin(x * G / 2), Math.sin(y * G / 2), Math.sin(z * G / 2), 1).normalize(); this.B[this.I[h]].quaternion.multiply(q3); }

  vive(dt) {
    const L = this.vida, W = this.cuerpo.pesos; for (let i = 0; i < 3; i++) this.torso[i] += (this.torsoMeta[i] - this.torso[i]) * (1 - Math.exp(-dt * 6));
    for (let k = 1; k < 6; k++) this.gira('spine_0' + k, this.torso[0] * [.195, .285, .285, .117, .117][k - 1], this.torso[1] * [.07, .1, .17, .33, .33][k - 1], this.torso[2] * [.17, .3, .3, .13, .1][k - 1]);
    if (!L.prendida) return;
    // respiración: entra más rápido de lo que sale, con una pausa corta
    L.respira = (L.respira + dt * L.ritmo / 60) % 1; const f = L.respira, r = (f < .38 ? suave(f / .38) : f < .9 ? 1 - suave((f - .38) / .52) : 0) * L.hondo; this.aire = r;
    this.gira('spine_03', -1.0 * r); this.gira('spine_04', -1.3 * r); this.gira('spine_05', -.9 * r); this.gira('neck_01', 1.8 * r); this.gira('head', 1.1 * r); this.gira('clavicle_l', 0, 0, 1.7 * r); this.gira('clavicle_r', 0, 0, -1.7 * r); this.gira('upperarm_l', 0, 0, -1.2 * r); this.gira('upperarm_r', 0, 0, 1.2 * r);
    // nada está quieto del todo
    const q = L.inquieta ?? 1; this.gira('spine_02', .5 * q * this.ruido(0, .5), .6 * q * this.ruido(1, .37), .5 * q * this.ruido(2, .41)); this.gira('head', .9 * q * this.ruido(3, .6), 1.3 * q * this.ruido(4, .45), .8 * q * this.ruido(5, .5)); this.gira('upperarm_l', .6 * q * this.ruido(6, .5), 0, .5 * q * this.ruido(7, .43)); this.gira('upperarm_r', .6 * q * this.ruido(8, .47), 0, .5 * q * this.ruido(9, .52));
    this.mira(dt);
    // parpadeo: pausas sorteadas alrededor de su promedio; a veces doble
    L.parpadea -= dt; if (L.parpadea < 0) { L.pp = 0; L.parpadea = Math.random() < .12 ? .28 : -Math.log(1 - Math.random() * .97) * (L.cada ?? 3.5) * .8 + (L.cada ?? 3.5) * .2; }
    L.pp += dt; const p = L.pp, ab = p < .075 ? suave(p / .075) : p < .115 ? 1 : p < .29 ? 1 - suave((p - .115) / .175) : 0; this.parpado = ab;
  }

  /** Mira un punto: primero los ojos (de un salto), luego la cabeza y al final algo de pecho. */
  mira(dt) {
    const L = this.vida, I = this.I, B = this.B, f = this.fuerzaMirada; this.cuerpo.grupo.updateMatrixWorld(true); const cab = B[I.head], pe = B[I.spine_05];
    v1.copy(L.mirar); if (!L.fija) { L.salto -= dt; if (L.salto < 0) { L.salto = azar(.35, 1.9); L.micro = [azar(-1, 1), azar(-1, 1)]; } }
    // hacia dónde queda el punto visto desde el pecho
    v2.setFromMatrixPosition(cab.matrixWorld); v3.copy(v1).sub(v2); q1.setFromRotationMatrix(m1.extractRotation(cab.matrixWorld)); v3.applyQuaternion(q2.copy(q1).invert()); let y = Math.atan2(v3.x, v3.z) / G, x = -Math.atan2(v3.y, Math.hypot(v3.x, v3.z)) / G; if (Math.abs(y) > 135) y = 0, x = 0;
    const hy = Math.max(-62, Math.min(62, y)) * .72 * f, hx = Math.max(-32, Math.min(38, x)) * .6 * f, k = 1 - Math.exp(-dt * (L.vCabeza ?? 5.5)); this.giroCabeza[0] += (hy - this.giroCabeza[0]) * k; this.giroCabeza[1] += (hx - this.giroCabeza[1]) * k; const [gy, gx] = this.giroCabeza;
    this.gira('spine_05', 0, gy * .10); this.gira('neck_01', gx * .22, gy * .2); this.gira('neck_02', gx * .22, gy * .22); this.gira('head', gx * .56, gy * .48, -gy * .06);
    // lo que falta lo ponen los ojos
    const m = L.micro || [0, 0]; const my = Math.max(-38, Math.min(38, y - gy + m[0] * 1.4 * (L.fija ? .3 : 1))) * f, mx = Math.max(-24, Math.min(30, x - gx + m[1] * .9 * (L.fija ? .3 : 1))) * f, s = 1 - Math.exp(-dt * 45); L.ojo[0] += (my - L.ojo[0]) * s; L.ojo[1] += (mx - L.ojo[1]) * s;
    const [oy, ox] = L.ojo; for (const l of ['l', 'r']) B[I['eye_' + l]].quaternion.setFromEuler(new THREE.Euler(ox * G, oy * G, 0, 'YXZ'));
  }

  // ---------- brazos ----------
  nuevoBrazo(l) { const R = this.R, I = this.I, a = R[I['upperarm_' + l]], b = R[I['lowerarm_' + l]], c = R[I['hand_' + l]]; return { l, s: l === 'l' ? 1 : -1, w: 0, meta: 0, sube: 3, p: new V(), q: new K(), L1: a.distanceTo(b), L2: b.distanceTo(c), d1: b.clone().sub(a).normalize(), d2: c.clone().sub(b).normalize(), codo: 0, giraMano: 1 }; }

  /** Lleva la muñeca a un punto del mundo. q = giro de la mano en el mundo (opcional). codo: grados que abre el codo. */
  alcanza(l, p, q, w, codo = 0) {
    const A = this.brazo[l], I = this.I, B = this.B, cl = B[I['clavicle_' + l]], ub = B[I['upperarm_' + l]], fb = B[I['lowerarm_' + l]], hb = B[I['hand_' + l]], esc = this.cuerpo.grupo.scale.x; if (w <= 0) return;
    // el hombro acompaña: un grado de omóplato por cada dos de brazo, después de los primeros 30
    cl.parent.updateWorldMatrix(true, false); cl.updateMatrixWorld(true); v1.setFromMatrixPosition(ub.matrixWorld); v2.copy(p).sub(v1).normalize(); q1.setFromRotationMatrix(m1.extractRotation(cl.parent.matrixWorld)).invert(); v2.applyQuaternion(q1); const alto = Math.max(0, Math.asin(Math.max(-1, Math.min(1, v2.y))) / G + 45) * .22, fr = Math.max(0, v2.z) * 9, dl = p.distanceTo(v1) / ((A.L1 + A.L2) * esc), es = Math.max(0, dl - .9) * 60; q2.setFromEuler(new THREE.Euler(0, -A.s * (fr + es * Math.max(0, v2.z)) * G, A.s * Math.min(30, alto) * G)); cl.quaternion.slerp(q2, w * .85); cl.updateMatrixWorld(true);
    const qp = q1.setFromRotationMatrix(m1.extractRotation(cl.matrixWorld)).clone(), S = v1.setFromMatrixPosition(ub.matrixWorld).clone(), a = A.L1 * esc, b = A.L2 * esc, d = p.clone().sub(S), D = Math.min(d.length(), (a + b) * .9985); d.normalize(); const x = (a * a - b * b + D * D) / (2 * D), h = Math.sqrt(Math.max(0, a * a - x * x));
    // el codo cae hacia abajo, atrás y afuera; 'codo' lo abre
    const qt = q2.setFromRotationMatrix(m1.extractRotation(this.B[this.I.spine_05].matrixWorld)), polo = new V(A.s * (.35 + Math.sin(codo * G) * 1.6), -1 * Math.cos(codo * G), -.45).applyQuaternion(qt); polo.addScaledVector(d, -polo.dot(d)).normalize(); const E = S.clone().addScaledVector(d, x).addScaledVector(polo, h), M = S.clone().addScaledVector(d, D);
    // giros: del rumbo de reposo al nuevo, con el eje del codo bien puesto
    const e0 = this.cuerpo.eje['lowerarm_' + l], u = E.clone().sub(S).normalize(), f = M.clone().sub(E).normalize(), n = new V().crossVectors(u, f); if (n.lengthSq() < 1e-6) n.copy(polo).cross(u).negate(); n.normalize(); const Q1 = base3(A.d1, e0, u, n), Q2 = base3(A.d2, e0, f, n);
    const l1 = qp.clone().invert().multiply(Q1); q3.copy(ub.quaternion); ub.quaternion.slerp(l1, w); const l2 = Q1.clone().invert().multiply(Q2); fb.quaternion.slerp(l2, w); ub.updateMatrixWorld(true); if (q) { q3.setFromRotationMatrix(m1.extractRotation(fb.matrixWorld)); hb.quaternion.slerp(q3.invert().multiply(q), w); } hb.updateMatrixWorld(true);
  }
  /** Cuánto se pasa la muñeca de lo natural (grados) y, si se pide, la regresa a su tope. */
  muneca(l, corrige) {
    const I = this.I, hb = this.B[I['hand_' + l]], e = this.brazo[l].d2, E = this.ejeM ||= {}, k = E[l] ||= { f: new V().crossVectors(this['largo_' + l], this['palma_' + l]).normalize(), s: new V().crossVectors(this['largo_' + l], this.dedos[l].pulgar).normalize() }, q = hb.quaternion, c = q.w < 0 ? -1 : 1, tw = 2 * Math.atan2(c * (q.x * e.x + q.y * e.y + q.z * e.z), c * q.w) / G, T = new K().setFromAxisAngle(e, tw * G), S = q.clone().multiply(T.clone().invert()); if (S.w < 0) S.set(-S.x, -S.y, -S.z, -S.w);
    const n = Math.hypot(S.x, S.y, S.z), a = n < 1e-6 ? 0 : 2 * Math.atan2(n, S.w) / G / n, v = new V(S.x * a, S.y * a, S.z * a), f = v.dot(k.f), sd = v.dot(k.s), lim = (x, m) => Math.max(-m, Math.min(m, x)), f1 = lim(f, 66), s1 = lim(sd, 26), t1 = lim(tw, 84), malo = Math.abs(f - f1) + Math.abs(sd - s1) + Math.abs(tw - t1);
    if (corrige && malo > .5) { const u = k.f.clone().multiplyScalar(f1).addScaledVector(k.s, s1), g = u.length(); hb.quaternion.setFromAxisAngle(g ? u.divideScalar(g) : k.f, g * G).multiply(T.setFromAxisAngle(e, t1 * G)); hb.updateMatrixWorld(true); } return malo;
  }
  /** Lleva un punto e de la mano al punto p. Busca el codo más cómodo y, si la muñeca no da, gira la mano hasta donde da sin soltar el punto. */
  toca(l, p, e, q, w, codo = 0) {
    const I = this.I, H = CADENA(l).map(h => this.B[I[h]]), antes = H.map(b => b.quaternion.clone()), pon = () => H.forEach((b, i) => b.quaternion.copy(antes[i])), esc = this.cuerpo.grupo.scale.x, hb = H[3], A = this.brazo[l], pq = new K();
    const mano = () => pq.setFromRotationMatrix(m1.extractRotation(hb.matrixWorld)).clone(), va = (Q, c, u) => { pon(); this.alcanza(l, e.clone().multiplyScalar(-esc).applyQuaternion(Q).add(p), Q, u, c); };
    if (!q) { let Q = mano(); for (let i = 0; i < 3; i++) { pon(); this.alcanza(l, e.clone().multiplyScalar(-esc).applyQuaternion(Q).add(p), null, w, codo); Q = mano(); if (w < 1) break; } return; }
    const costo = c => { va(q, c, 1); return this.muneca(l) + .10 * Math.abs(c - codo); }; let m = A.abre, b;
    if (m === undefined || !A.usa) { b = 1e9; for (let c = -20; c <= 100; c += 15) { const k = costo(c); if (k < b) { b = k; m = c; } } } else { b = costo(m); for (const d of [-4, 4]) { const c = Math.max(-25, Math.min(105, m + d)), k = costo(c); if (k < b - .02) { b = k; m = c; } } } A.abre = m; A.usa = 2;
    let Q = q; for (let i = 0; i < 4; i++) { va(Q, m, 1); if (this.muneca(l, true) < .5) break; Q = mano(); } va(Q, m, w);
  }
  brazos(dt) { for (const l of ['l', 'r']) { const A = this.brazo[l]; A.w += Math.sign(A.meta - A.w) * Math.min(Math.abs(A.meta - A.w), dt * A.sube); if (A.w > 0) this.alcanza(l, A.p, A.conGiro ? A.q : null, suave(A.w), A.codo); } }

  /** Lleva la planta del pie a un punto del mundo; q = giro del pie en el mundo. rod: hacia dónde apunta la rodilla. */
  pisa(l, p, q, w, rod) {
    const I = this.I, B = this.B, R = this.R, tb = B[I['thigh_' + l]], cb = B[I['calf_' + l]], fb = B[I['foot_' + l]], esc = this.cuerpo.grupo.scale.x; if (w <= 0) return; tb.parent.updateWorldMatrix(true, false); tb.updateMatrixWorld(true);
    const rt = R[I['thigh_' + l]], rc = R[I['calf_' + l]], rf = R[I['foot_' + l]], a = rt.distanceTo(rc) * esc, b = rc.distanceTo(rf) * esc, S = new V().setFromMatrixPosition(tb.matrixWorld), qp = new K().setFromRotationMatrix(m1.extractRotation(tb.parent.matrixWorld)); const tob = p.clone().add(new V(0, rf.y * esc, 0).applyQuaternion(q || new K())), d = tob.sub(S), D = Math.min(d.length(), (a + b) * .9985); d.normalize(); const x = (a * a - b * b + D * D) / (2 * D), h = Math.sqrt(Math.max(0, a * a - x * x)), po = rod ? rod.clone() : new V(l === 'l' ? .12 : -.12, .15, 1).applyQuaternion(qp); po.addScaledVector(d, -po.dot(d)).normalize();
    const E = S.clone().addScaledVector(d, x).addScaledVector(po, h), M = S.clone().addScaledVector(d, D), e0 = this.cuerpo.eje['calf_' + l], u = E.clone().sub(S).normalize(), f = M.clone().sub(E).normalize(), n = new V().crossVectors(u, f); if (n.lengthSq() < 1e-6) n.crossVectors(po, u); n.normalize(); const Q1 = base3(rc.clone().sub(rt).normalize(), e0, u, n), Q2 = base3(rf.clone().sub(rc).normalize(), e0, f, n);
    tb.quaternion.slerp(qp.invert().multiply(Q1), w); cb.quaternion.slerp(Q1.clone().invert().multiply(Q2), w); tb.updateMatrixWorld(true); if (q) { q3.setFromRotationMatrix(m1.extractRotation(cb.matrixWorld)); fb.quaternion.slerp(q3.invert().multiply(q), w); } fb.updateMatrixWorld(true);
  }

  // ---------- manos ----------
  ejesMano(l) {
    const R = this.R, I = this.I, s = l === 'l' ? 1 : -1, o = {}, h = R[I['hand_' + l]], dorso = new V().crossVectors(R[I['middle_01_' + l]].clone().sub(h), R[I['index_01_' + l]].clone().sub(R[I['pinky_01_' + l]])).normalize().multiplyScalar(-s);
    this['palma_' + l] = dorso.clone().negate(); this['largo_' + l] = R[I['middle_01_' + l]].clone().sub(h).normalize();
    for (const d of ['index', 'middle', 'ring', 'pinky']) { const a = R[I[d + '_01_' + l]], b = R[I[d + '_03_' + l]], e = b.clone().sub(a).normalize(); o[d] = { e, dobla: new V().crossVectors(e, dorso).normalize().negate(), abre: dorso.clone(), m: new V().crossVectors(a.clone().sub(R[I[d + '_metacarpal_' + l]]).normalize(), dorso).normalize().negate() }; }
    const em = o.middle.e; for (const d of ['index', 'middle', 'ring', 'pinky']) { const e = o[d].e.clone().addScaledVector(dorso, -o[d].e.dot(dorso)).normalize(), f = em.clone().addScaledVector(dorso, -em.dot(dorso)).normalize(); o[d].junto = Math.atan2(new V().crossVectors(e, f).dot(dorso), e.dot(f)) / G; }
    const a = R[I['thumb_01_' + l]], b = R[I['thumb_03_' + l]], e = b.clone().sub(a).normalize(), dentro = R[I['index_01_' + l]].clone().sub(R[I['pinky_01_' + l]]).normalize(), n = new V().crossVectors(e, dorso).normalize(); o.thumb = { e, dobla: dentro.clone().cross(e).normalize(), junta: n.clone().negate(), s }; o.pulgar = dentro; o.s = s; return o;
  }
  ponMano(l, n, dt = .3) { const m = this.mano[l]; if (m.a === n) return; m.viejo = this.formaActual(l); m.a = n; m.w = 0; m.dt = dt; }
  formaDe(n) { const f = this.manos[n] || this.manos.suelta; return f; }
  formaActual(l) { const m = this.mano[l], b = this.formaDe(m.a), a = m.viejo || b, w = suave(m.w), o = {}; for (const k in b) o[k] = b[k].map((x, i) => mezcla(a[k][i], x, w)); return o; }
  /** Forma de mano: por dedo [nudillo, medio, punta, abrir]; pulgar [cruzar, base, nudillo, punta]; palma [ahuecar]. */
  dedea(dt) {
    for (const l of ['l', 'r']) {
      const m = this.mano[l], E = this.dedos[l], S = E.s; m.w = Math.min(1, m.w + dt / m.dt); const f = this.formaActual(l), I = this.I, B = this.B, vivo = this.vida.prendida && (m.a === 'suelta' || m.a === 'relajada') ? 1 : .15; let i = 0;
      for (const d of ['index', 'middle', 'ring', 'pinky']) { const r = this.ruido(i++, .33) * 3.2 * vivo, [a, b, c, ab] = f[d], e = E[d]; giro(B[I[`${d}_01_${l}`]], e.dobla, a + r, e.abre, e.junto + ab * S * (d === 'index' ? 1 : -1)); giro(B[I[`${d}_02_${l}`]], e.dobla, b + r * .8); giro(B[I[`${d}_03_${l}`]], e.dobla, c + r * .4); giro(B[I[`${d}_metacarpal_${l}`]], e.m, (f.palma[0] || 0) * [.25, .2, .7, 1][i - 1]); }
      const [x, b, c, d] = f.thumb, t = E.thumb; giro(B[I['thumb_01_' + l]], t.dobla, b, t.junta, x); giro(B[I['thumb_02_' + l]], t.dobla, c); giro(B[I['thumb_03_' + l]], t.dobla, d);
    }
  }

  // ---------- cara ----------
  /** Pide una cara: nivel 1 suave, 2 intermedio, 3 agitado. Se mezcla sola y nunca sale idéntica. */
  ponCara(n, nivel = 2, rapida = .25) { this.caraMeta.fill(0); const c = this.caras.caras[n]?.[nivel - 1] || {}, d = azar(.93, 1.05); for (const [g, v] of Object.entries(c)) { const i = this.cuerpo.gesto[g]; if (i !== undefined) this.caraMeta[i] = Math.min(1, v * (v > .95 ? 1 : d)); } this.caraRapida = rapida; this.caraNombre = n; this.caraNivel = nivel; }
  /** Dice una frase: convierte letras del español en formas de boca. */
  di(texto, ritmo = 13) { const L = [], t = texto.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); for (let i = 0; i < t.length; i++) { const c = t[i], d = c + (t[i + 1] || ''); let f = d === 'ch' || d === 'll' ? (i++, 'CH') : d === 'qu' ? (i++, 'KG') : 'pbmv'.includes(c) ? 'PBM' : c === 'f' ? 'FV' : 'td'.includes(c) ? 'TD' : 'szc'.includes(c) ? (c === 'c' && /[aou]/.test(t[i + 1] || '') ? 'KG' : 'SZ') : 'gjkx'.includes(c) ? 'KG' : 'lnr'.includes(c) ? 'LNR' : c === 'y' ? 'I' : 'aeiou'.includes(c) ? c.toUpperCase() : c === 'h' ? null : /[.,;!?]/.test(c) ? 'pausa' : 'silencio'; if (f) L.push([f === 'pausa' ? 'silencio' : f, (f === 'pausa' ? 4 : f === 'silencio' ? .7 : 'AEIOU'.includes(f) ? 1.25 : 1) / ritmo * azar(.9, 1.1)]); } this.frase = L; this.enFrase = 0; this.tFrase = 0; this.bocaAhora ||= new Float32Array(52); this.vida.cada = 2.3; }
  habla(dt, W, g) { if (!this.frase) return; this.tFrase += dt; while (this.frase[this.enFrase] && this.tFrase > this.frase[this.enFrase][1]) { this.tFrase -= this.frase[this.enFrase][1]; this.enFrase++; } const f = this.frase[this.enFrase], B = this.bocaAhora, c = this.caras.boca[f ? f[0] : 'silencio']; const k = 1 - Math.exp(-dt * (f && f[0] === 'PBM' ? 55 : 26)); let s = 0; for (let i = 14; i < 41; i++) { const v = c[this.cuerpo.meta.gestos[i]] || 0; B[i] += (v - B[i]) * k; s += B[i]; } const jaw = g.JawOpen; for (let i = 14; i < 41; i++) W[i] = Math.min(1, W[i] * (f ? .45 : 1) + B[i]); if (f && f[0] === 'PBM') { const j = W[jaw]; W[g.MouthClose] = Math.max(W[g.MouthClose], j); } if (!f && s < .02) { this.frase = null; this.vida.cada = 3.5; } }
  gestos(dt) {
    const W = this.cuerpo.pesos, g = this.cuerpo.gesto, C = this.cara, k = 1 - Math.exp(-dt * 3 / this.caraRapida), k2 = 1 - Math.exp(-dt * 2.4 / this.caraRapida); for (let i = 0; i < 52; i++) C[i] += (this.caraMeta[i] - C[i]) * (i % 2 ? k : k2);  // un lado va un poco antes que el otro
    for (let i = 0; i < 52; i++) W[i] = C[i]; if (this.habla) this.habla(dt, W, g);
    const [oy, ox] = this.vida.ojo, p = (n, v) => { W[g[n]] = Math.min(1, Math.max(0, W[g[n]] + v)); }; if (this.vida.prendida) {
      p('EyeLookDownLeft', ox / 47); p('EyeLookDownRight', ox / 47); p('EyeLookUpLeft', -ox / 30); p('EyeLookUpRight', -ox / 30); p('EyeLookOutLeft', oy / 45); p('EyeLookInRight', oy / 45); p('EyeLookInLeft', -oy / 45); p('EyeLookOutRight', -oy / 45);
      const b = this.parpado || 0; for (const l of ['Left', 'Right']) { const i = g['EyeBlink' + l], dn = W[g['EyeLookDown' + l]]; W[i] = Math.max(W[i], b * (1 - .35 * dn)); W[g['EyeWide' + l]] *= 1 - b; }
      p('BrowInnerUp', .05 * Math.max(0, this.ruido(10, .3))); p('MouthPressLeft', .05 * Math.max(0, this.ruido(11, .21)));
    }
    for (const [n, v] of Object.entries(this.manual)) W[g[n]] = v; W[g.MouthClose] = Math.min(W[g.MouthClose], W[g.JawOpen]);
    q1.setFromAxisAngle(X, W[g.JawOpen] * 24 * G); this.B[this.I.jaw].quaternion.copy(q1);
  }

  // ---------- topes ----------
  topa() { if (this.sinTopes) return; const B = this.B, I = this.I; for (const l of ['l', 'r']) for (const [h, a, z] of [['lowerarm_', -33, 113], ['calf_', -2, 138]]) { const b = B[I[h + l]], e = this.cuerpo.eje[h + l], q = b.quaternion, s = q.w < 0 ? -1 : 1, g = 2 * Math.atan2(s * (q.x * e.x + q.y * e.y + q.z * e.z), s * q.w) / G, r = Math.max(a, Math.min(z, g)); if (r !== g) q.premultiply(q1.setFromAxisAngle(e, (r - g) * G)); } }
}
const X = new V(1, 0, 0);
function giro(b, e, g, e2, g2) { b.quaternion.setFromAxisAngle(e, g * G); if (g2) b.quaternion.premultiply(q1.setFromAxisAngle(e2, g2 * G)); }
/** Giro que lleva la pareja (d0, n0) a (d1, n1). */
export function base3(d0, n0, d1, n1) { const f = (d, n) => { const z = new V().crossVectors(d, n).normalize(), y = new V().crossVectors(z, d).normalize(); return new THREE.Matrix4().makeBasis(d, y, z); }; const A = f(d0, n0), B = f(d1, n1); return new K().setFromRotationMatrix(B.multiply(A.transpose())); }
