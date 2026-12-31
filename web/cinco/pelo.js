// RLR · Pelo que se mueve: 110 hebras guía con peso y choque; las tarjetas las copian en la tarjeta de video — Ricardo López Reyero
import * as THREE from 'three';
const _RLR = 'Ricardo López Reyero', V = THREE.Vector3;

export class Pelo {
  /** cuerpo: para colgarse de la cabeza y no atravesar cuello, hombros ni espalda. */
  constructor(meta, P, cuerpo, materiales) {
    const g = new THREE.BufferGeometry(), nf = new Float32Array(P.n.length); P.n.forEach((v, i) => nf[i] = v / 32767);
    g.setAttribute('position', new THREE.BufferAttribute(P.p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nf, 3)); g.setAttribute('uv', new THREE.BufferAttribute(P.uv, 2)); g.setAttribute('tangent', new THREE.BufferAttribute(P.t, 4, true)); g.setAttribute('guia', new THREE.BufferAttribute(P.g, 4)); g.setIndex(new THREE.BufferAttribute(P.i, 1));
    this.G = meta.guias; this.N = meta.puntos; const n = this.G * this.N; this.cuerpo = cuerpo; this.cabeza = cuerpo.huesos[cuerpo.I.head]; this.r = cuerpo.reposo[cuerpo.I.head];
    this.base = new Float32Array(n * 3); for (let i = 0; i < n; i++) { this.base[i * 3] = P.guia[i * 3] - this.r.x; this.base[i * 3 + 1] = P.guia[i * 3 + 1] - this.r.y; this.base[i * 3 + 2] = P.guia[i * 3 + 2] - this.r.z; }
    this.p = new Float32Array(n * 3); this.v = new Float32Array(n * 3); this.meta = new Float32Array(n * 3); this.dato = new Float32Array(n * 4); this.largo = new Float32Array(n);
    for (let k = 0; k < this.G; k++) for (let j = 1; j < this.N; j++) { const i = (k * this.N + j) * 3; this.largo[k * this.N + j] = Math.hypot(this.base[i] - this.base[i - 3], this.base[i + 1] - this.base[i - 2], this.base[i + 2] - this.base[i - 1]); }
    this.tex = new THREE.DataTexture(this.dato, this.N, this.G, THREE.RGBAFormat, THREE.FloatType); this.tex.needsUpdate = true; const U = { tG: { value: this.tex } };
    this.mallas = materiales.map(({ m, orden, sombra }) => { liga(m, U, this.N); const o = new THREE.Mesh(g, m); o.position.copy(this.r).negate(); o.frustumCulled = false; o.receiveShadow = true; o.renderOrder = orden || 0; if (sombra) { liga(sombra, U, this.N); o.customDepthMaterial = sombra; o.castShadow = true; } this.cabeza.add(o); return o; });
    // cápsulas del cuerpo: [hueso a, punto a, hueso b, punto b, radio]; puntos en el cuerpo de pie
    const c = (a, b, r, da = [0, 0, 0], db = da) => { const A = cuerpo.I[a], B = cuerpo.I[b]; return { A, B, a: new V(...da), b: new V(...db), r, pa: new V(), pb: new V() }; };
    this.cap = [c('neck_01', 'head', .058), c('clavicle_l', 'upperarm_l', .060, [.02, 0, 0], [0, 0, 0]), c('clavicle_r', 'upperarm_r', .060, [-.02, 0, 0], [0, 0, 0]), c('upperarm_l', 'lowerarm_l', .050), c('upperarm_r', 'lowerarm_r', .050), c('spine_04', 'spine_05', .108, [.065, -.02, .012], [.06, -.02, .0]), c('spine_04', 'spine_05', .108, [-.065, -.02, .012], [-.06, -.02, 0]), c('head', 'head', .088, [0, .085, .012], [0, .075, .012])];
    const R = cuerpo.reposo, q = new V(), ab = new V(); this.tope = this.cap.map(k => { const A = R[k.A].clone().add(k.a), B = R[k.B].clone().add(k.b), o = new Float32Array(n); for (let i = 0; i < n; i++) { q.set(P.guia[i * 3], P.guia[i * 3 + 1], P.guia[i * 3 + 2]); ab.copy(B).sub(A); const t = Math.min(1, Math.max(0, q.clone().sub(A).dot(ab) / (ab.lengthSq() || 1))); o[i] = Math.min(k.r, q.distanceTo(A.addScaledVector(ab, t)) - .001); A.addScaledVector(ab, -t); } return o; });
    this.rigidez = Array.from({ length: this.N }, (_, j) => j === 0 ? 1 : .30 * (1 - j / (this.N - 1)) ** 1.6 + .012);
    this.listo = false; this.sobra = 0; this.viento = new V(); this.planos = [[0, 1, 0, .01]];
  }

  calma() { this.listo = false; }

  mueve(dt) {
    if (this.cuerpo.hombre) return;  // corto y peinado: va firme con la cabeza
    const M = this.cabeza.matrixWorld.elements, { base, p, v, meta, dato, G, N, largo, cap, tope } = this, n = G * N, esc = this.cuerpo.grupo.scale.x;
    for (let i = 0; i < n; i++) { const a = i * 3, x = base[a], y = base[a + 1], z = base[a + 2]; meta[a] = M[0] * x + M[4] * y + M[8] * z + M[12]; meta[a + 1] = M[1] * x + M[5] * y + M[9] * z + M[13]; meta[a + 2] = M[2] * x + M[6] * y + M[10] * z + M[14]; }
    if (!this.listo) { p.set(meta); v.fill(0); this.listo = true; }
    for (const c of cap) { c.pa.copy(c.a).applyMatrix4(this.cuerpo.huesos[c.A].matrixWorld); c.pb.copy(c.b).applyMatrix4(this.cuerpo.huesos[c.B].matrixWorld); }
    // la gravedad ya está en el peinado de pie: sólo cuenta lo que cambia al inclinar la cabeza
    const gx = -(-9.8 * M[4] / esc) + this.viento.x, gy = -9.8 + 9.8 * M[5] / esc + this.viento.y, gz = 9.8 * M[6] / esc + this.viento.z, h = 1 / 90; this.sobra = Math.min(this.sobra + dt, .05); let pasos = 0;
    while (this.sobra >= h && pasos++ < 5) {
      this.sobra -= h; const roza = Math.exp(-4.2 * h);
      for (let k = 0; k < G; k++) {
        const o = k * N * 3; p[o] = meta[o]; p[o + 1] = meta[o + 1]; p[o + 2] = meta[o + 2];
        for (let j = 1; j < N; j++) {
          const i = o + j * 3, q = k * N + j, f = this.rigidez[j], ox = p[i], oy = p[i + 1], oz = p[i + 2];
          let x = ox + (v[i] * roza + gx * h) * h, y = oy + (v[i + 1] * roza + gy * h) * h, z = oz + (v[i + 2] * roza + gz * h) * h;
          x += (meta[i] - x) * f; y += (meta[i + 1] - y) * f; z += (meta[i + 2] - z) * f;
          for (let c = 0; c < cap.length; c++) { const C = cap[c], r = tope[c][q] * esc; if (r <= 0) continue; const A = C.pa, B = C.pb, bx = B.x - A.x, by = B.y - A.y, bz = B.z - A.z, L = bx * bx + by * by + bz * bz; let t = L ? ((x - A.x) * bx + (y - A.y) * by + (z - A.z) * bz) / L : 0; t = t < 0 ? 0 : t > 1 ? 1 : t; const dx = x - A.x - bx * t, dy = y - A.y - by * t, dz = z - A.z - bz * t, d = dx * dx + dy * dy + dz * dz; if (d < r * r && d > 1e-9) { const s = r / Math.sqrt(d) - 1; x += dx * s; y += dy * s; z += dz * s; } }
          for (const W of this.planos) { const d = x * W[0] + y * W[1] + z * W[2] - W[3]; if (d < .006) { x += W[0] * (.006 - d); y += W[1] * (.006 - d); z += W[2] * (.006 - d); } }
          // cada tramo conserva su largo
          const px = p[i - 3], py = p[i - 2], pz = p[i - 1], dx = x - px, dy = y - py, dz = z - pz, s = largo[q] * esc / (Math.sqrt(dx * dx + dy * dy + dz * dz) || 1); x = px + dx * s; y = py + dy * s; z = pz + dz * s;
          v[i] = (x - ox) / h; v[i + 1] = (y - oy) / h; v[i + 2] = (z - oz) / h; p[i] = x; p[i + 1] = y; p[i + 2] = z;
        }
      }
    }
    // cuánto se separó cada punto de su lugar, en ejes de la cabeza
    const e2 = 1 / (esc * esc); for (let i = 0; i < n; i++) { const a = i * 3, x = p[a] - meta[a], y = p[a + 1] - meta[a + 1], z = p[a + 2] - meta[a + 2]; dato[i * 4] = (M[0] * x + M[1] * y + M[2] * z) * e2; dato[i * 4 + 1] = (M[4] * x + M[5] * y + M[6] * z) * e2; dato[i * 4 + 2] = (M[8] * x + M[9] * y + M[10] * z) * e2; }
    this.tex.needsUpdate = true;
  }
}

/** Mete el movimiento de las guías en el sombreador de un material. */
function liga(m, U, N) {
  const antes = m.onBeforeCompile, clave = m.customProgramCacheKey(); m.customProgramCacheKey = () => clave + 'guia';
  m.onBeforeCompile = (s, r) => { antes?.call(m, s, r); Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nuniform sampler2D tG; attribute vec4 guia;
    vec3 trozo( float g, float t ){ float q = t * ${(N - 1).toFixed(1)}; int i = int( min( floor( q ), ${(N - 2).toFixed(1)} ) ); float f = q - float( i ); int k = int( g + .5 ); return mix( texelFetch( tG, ivec2( i, k ), 0 ).xyz, texelFetch( tG, ivec2( i + 1, k ), 0 ).xyz, f ); }`).replace('#include <begin_vertex>', '#include <begin_vertex>\n transformed += mix( trozo( guia.x, guia.w ), trozo( guia.y, guia.w ), guia.z );'); };
}
