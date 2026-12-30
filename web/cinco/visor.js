// RLR · Visor de la V5 — Ricardo López Reyero
import * as THREE from 'three';
import { monta } from './escena.js';
import { persona, CONJUNTOS } from './persona.js';
import { abre } from './cuerpo.js';
import { Biblioteca, Motor } from './mueve.js';
const _RLR = 'Ricardo López Reyero', Q = new URLSearchParams(location.search), $ = i => document.getElementById(i), aqui = new URL('.', import.meta.url).href, base = Q.get('base') || aqui + 'datos/', mov = aqui + '../movimientos/';
const { R, E, cam, ctl, sigue, principal } = monta($('lienzo'), Q.has('foto')); let hechos = 0; const avance = () => { $('barra').style.width = Math.min(100, ++hechos / 21 * 100) + '%'; };
const json = async n => (await fetch(mov + n)).json();

async function arranca() {
  const [P, clips, manos, caras, esq] = await Promise.all([persona(base, R, avance), abre(base + 'clips.bin').catch(() => abre(mov + 'clips.bin')), json('manos.json'), json('caras.json'), json('esqueleto.json')]); await P.viste(Q.get('ropa') || 'diario'); avance();
  const m = new Motor(P.C, new Biblioteca(...clips), manos, caras, esq); E.add(P.C.grupo); m.base(Q.get('mov') || 'quieta');
  Object.assign(globalThis, { RLR: { esq, THREE, R, E, cam, ctl, P, m, sigue, principal, V: vista } }); vista(Q.get('v') || 'cuerpo'); mide(); addEventListener('resize', mide);
  $('carga').style.opacity = 0; setTimeout(() => $('carga').remove(), 500);
  if (Q.has('foto')) { globalThis.PASO = (dt, n = 1) => { if (globalThis.QUIETA) { P.pelo.mueve(0); R.render(E, cam); return; } for (let i = 0; i < n; i++) { m.paso(dt); P.luzBoca(); P.pelo.mueve(dt); } sigue(P.C.huesos[1].position); ctl.update(); R.render(E, cam); }; PASO(1 / 60, 2); globalThis.LISTO = 1; return; }
  let antes = performance.now(); R.setAnimationLoop(t => { const dt = Math.min(.05, (t - antes) / 1000); antes = t; if (dt > 0) { m.paso(dt); P.luzBoca(); P.pelo.mueve(dt); } sigue(P.C.huesos[1].position); ctl.update(); R.render(E, cam); globalThis.LISTO = (globalThis.LISTO || 0) + 1; });
}
const VISTAS = { cuerpo: [.88, 2.05, 12], medio: [1.32, .94, 10], rostro: [1.61, .40, 14] };
function vista(n, g) { const [y, alto, a] = VISTAS[n], d = Math.max(alto, .9 * alto / cam.aspect * .55) / 2 / Math.tan(cam.fov * Math.PI / 360) * 1.05, r = (g ?? (Q.has('g') ? +Q.get('g') : a)) * Math.PI / 180; ctl.target.set(0, y, 0); cam.position.set(Math.sin(r) * d, y + .1, Math.cos(r) * d); ctl.update(); }
function mide() { R.setSize(innerWidth, innerHeight, false); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); }
arranca().catch(e => { $('dice').textContent = 'No se pudo cargar: ' + e.message; console.error(e); });
