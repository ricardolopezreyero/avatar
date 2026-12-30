// RLR · Lo que hace cuando nadie le pide nada: cambia el peso, voltea, se acomoda el pelo — Ricardo López Reyero
const _RLR = 'Ricardo López Reyero', azar = (a, b) => a + Math.random() * (b - a), q = (t, o = {}) => ({ t, ...o });
const POSES = [['quieta', 5], ['quieta_b', 5], ['esperar_coqueta', 1.5]], CARAS = [['neutra', 2, 4], ['alegre', 1, 4], ['alegre', 2, 2], ['pensativa', 1, 1.5], ['ternura', 1, 1], ['cansada', 1, .5]];
const B = (dura, brazo, mas = {}) => ({ habito: true, dura, brazo, ...mas }), toca = (a, t0, t1, k) => [q(.05), q(t0, { a, ...k }), q(t1, { a, ...k, mano: undefined }), q(t1 + .9)];
/** Hábitos chicos: duran poco y no la mueven de su lugar. */
export const HABITOS = {
  'Se acomoda el pelo': B(3.6, { r: [q(.05), q(1.0, { a: 'pelo_r', mas: [.05, -.03, .035], e: 'yemas', g: [.35, .85, -.4, .8, -.1, .2], mano: 'relajada', codo: 25 }), q(2.1, { a: 'oreja_r', mas: [.0, -.05, -.03], e: 'yemas', g: [.3, .75, -.6, .8, -.1, .2], codo: 30 }), q(3.2)] }, { torso: [q(0, { g: [0, 0, 0] }), q(1.2, { g: [0, 0, -3] }), q(3, { g: [0, 0, 0] })] }),
  'Mano a la cadera': B(6.5, { l: toca('cadera_l', 1.0, 5.4, { mas: [.02, .03, .03], g: [-.75, -.5, .45, -.8, 0, -.4], mano: 'relajada', codo: 45 }) }),
  'Se toca el cuello': B(4.2, { l: toca('nuca', 1.1, 2.9, { mas: [.035, -.01, .03], e: 'yemas', g: [-.6, .5, -.6, -.7, -.1, .3], mano: 'caricia', codo: 25 }) }, { torso: [q(0, { g: [0, 0, 0] }), q(1.4, { g: [0, 0, 4] }), q(3.6, { g: [0, 0, 0] })] }),
  'Se ve las uñas': B(4.8, { r: toca('pecho', 1.0, 3.6, { mas: [-.10, -.06, .27], g: [.35, .8, .35, .1, -.3, 1], mano: 'relajada', codo: 8 }) }, { mirada: [q(0, { a: 'camara' }), q(.7, { a: 'camara' }), q(.71, { a: 'mano_r' }), q(3.5, { a: 'mano_r' }), q(3.51, { a: 'camara' })] }),
  'Junta las manos': B(7.5, { l: toca('panza', 1.0, 6.3, { mas: [-.015, -.09, .045], g: [-.8, -.5, .2, 0, .3, -1], mano: 'relajada', codo: 8 }), r: toca('panza', 1.15, 6.2, { mas: [.015, -.085, .075], g: [.8, -.5, .2, 0, .3, -1], mano: 'relajada', codo: 8 }) }),
  'Se rasca el brazo': B(3.8, { r: [q(.05), q(1.0, { a: 'brazo_l', mas: [-.02, -.06, .045], e: 'yemas', g: [.9, .1, -.2, .2, 0, -1], mano: 'garra', codo: 10 }), q(2.6, { a: 'brazo_l', mas: [-.02, -.06, .045], e: 'yemas', g: [.9, .1, -.2, .2, 0, -1], vaiven: [0, .014, 0, 3.2], codo: 10 }), q(3.5)] }),
  'Se toca la barbilla': B(5.2, { r: toca('boca', 1.0, 4.0, { mas: [-.012, -.052, .012], e: 'yemas', g: [.45, .85, -.2, .5, .1, -.8], mano: 'relajada', codo: 8 }) }, { cara: [q(.6, { cara: 'pensativa', nivel: 1 }), q(4.2, { cara: 'alegre', nivel: 1 })] }),
};
const saca = (L, no) => { const M = L.filter(x => !no.includes(x[0])), S = M.reduce((s, x) => s + x.at(-1), 0); let r = Math.random() * S; return M.find(x => (r -= x.at(-1)) <= 0) || M[0]; };

export class Vive {
  constructor(m, cam, haz) { Object.assign(this, { m, cam, haz }); this.prendida = true; this.pose = azar(5, 9); this.cara = 3; this.ojos = 0; this.maña = azar(9, 16); this.viejas = ['quieta']; this.gestos = []; this.registro = []; }
  /** libre: nadie le pidió nada. */
  paso(dt, libre) {
    const m = this.m; if (!this.prendida) return; this.ojos -= dt;
    if (libre && this.ojos < 0) { const r = Math.random(); this.ojos = azar(.6, 3) * (r < .62 ? 1.7 : 1); this.a = r < .62 ? null : [azar(-2.2, 2.2), azar(.9, 2.0), 2.6]; } if (libre) { if (!this.a) m.vida.mirar.copy(this.cam.position); else { const c = m.B[1].position, y = this.cam.position, g = Math.atan2(y.x - c.x, y.z - c.z), [x, h, z] = this.a; m.vida.mirar.set(c.x + Math.cos(g) * x + Math.sin(g) * z, h, c.z - Math.sin(g) * x + Math.cos(g) * z); } }
    this.sesgo ||= [0, 0, 0]; this.va ||= [0, 0, 0]; if (!libre) return; for (let i = 0; i < 3; i++) { this.sesgo[i] += (this.va[i] - this.sesgo[i]) * (1 - Math.exp(-dt * .9)); } m.torsoMeta = [...this.sesgo]; this.giro -= dt; if (!(this.giro > 0)) { this.giro = azar(3.5, 9); this.va = [azar(-1.5, 3.5), azar(-7, 7), azar(-3, 3)]; for (const l of ['l', 'r']) if (Math.random() < .4) m.ponMano(l, Math.random() < .5 ? 'suelta' : 'relajada', azar(.6, 1.2)); }
    this.pose -= dt; this.cara -= dt; this.maña -= dt;
    if (this.pose < 0) { const [n] = saca(POSES, this.viejas.slice(-1)), D = m.bib.clips[n].dura; const v = D < 8 ? azar(.13, .2) : azar(.22, .3);  // lento: una persona parada pasa el peso una o dos veces por minuto
      this.pose = Math.min(azar(16, 30), D / v * .95); this.viejas.push(n); m.base(n, { funde: 1.1, desde: azar(0, D * .9), v }); this.registro.push(n); }
    if (this.cara < 0) { this.cara = azar(4, 13); const [n, k] = saca(CARAS, []); m.ponCara(n, k, azar(.5, .9)); }
    if (this.maña < 0) { this.maña = azar(14, 32); const N = Object.keys(HABITOS).filter(n => !this.gestos.slice(-3).includes(n)), n = N[Math.random() * N.length | 0]; this.gestos.push(n); this.registro.push(n); this.haz(HABITOS[n]); }
  }
}
