// RLR · Visor de la V5 — Ricardo López Reyero
import * as THREE from 'three';
import { monta } from './escena.js';
import { persona, CONJUNTOS } from './persona.js';
import { abre } from './cuerpo.js';
import { Biblioteca, Motor } from './mueve.js';
import { Obra } from './acciones.js';
const _RLR = 'Ricardo López Reyero', Q = new URLSearchParams(location.search), $ = i => document.getElementById(i), aqui = new URL('.', import.meta.url).href, base = Q.get('base') || aqui + 'datos/', mov = aqui + '../movimientos/';
const { R, E, cam, ctl, sigue, principal, piso } = monta($('lienzo'), Q.has('foto')); let hechos = 0; const avance = () => { $('barra').style.width = Math.min(100, ++hechos / 21 * 100) + '%'; };
const json = async n => (await fetch(mov + n)).json();

let elegida = Q.get('ropa') || 'diario', puesta = elegida, P, datos, obra = null, otra = null, acciones = [];
const nueva = async ropa => { const p = await persona(base, R, avance); await p.viste(ropa); p.m = new Motor(p.C, new Biblioteca(...datos.clips), datos.manos, datos.caras, datos.esq); return p; };

/** Actúa una acción de la lista. Si hace falta otra persona, la carga la primera vez. */
async function actua(id, o = {}) {
  const r = typeof id === 'object' ? id : acciones.find(a => a.id === +id || a.nombre === id); if (!r) throw new Error('No conozco la acción ' + id);
  if (r.otra && !otra) { otra = await nueva(r.otra.ropa || 'gym'); otra.m.base('quieta_b'); } if (obra) { obra.acaba(); obra = null; }
  const pone = r.ropa || elegida; if (puesta !== pone) { await P.viste(pone); puesta = pone; } if (r.otra) { await otra.viste(r.otra.ropa || 'gym'); E.add(otra.C.grupo); otra.pelo.calma(); } else if (otra) E.remove(otra.C.grupo);
  obra = new Obra(r, { E, cam, piso, P, otra, corte: true, nivel: o.nivel || 2 }); P.pelo.calma(); P.pelo.planos = [[0, 1, 0, r.ambiente ? -9 : .01], ...(r.planos || [])]; encuadra(r); return obra;
}
function encuadra(r) { const c = r.camara || {}, [x, y, z] = c.foco || [0, .9, 0], g = (c.giro ?? 25) * Math.PI / 180, d = (c.dist ?? 4.4) * Math.max(1, .62 / cam.aspect); ctl.target.set(x, y, z); cam.position.set(x + Math.sin(g) * d, y + (c.alto ?? .35), z + Math.cos(g) * d); ctl.update(); }
function termina() { if (!obra) return; const q = P.C.huesos[1].position.clone(); obra.acaba(); obra = null; P.pelo.planos = [[0, 1, 0, .01]]; if (otra) E.remove(otra.C.grupo); P.m.base('quieta', { funde: .45 }); }
let sigueA = true;
function cuadro(dt) {
  if (obra) { obra.avanza(dt); if (!obra.r.bucle && obra.t >= obra.r.dura && !obra.quieta) { termina(); } }
  const L = obra?.actores.length > 1 ? [otra, P] : [P]; if (obra?.r.manda) L.reverse(); for (const p of L) { p.m.paso(dt); p.luzBoca(); } if (L.length > 1) for (const a of obra.actores) { a.m.enBrazos(0); a.m.cuerpo.ajusta(); a.m.cuerpo.grupo.updateMatrixWorld(true); a.despues(0); }
  if (obra) obra.cierra(dt); for (const p of L) p.pelo.mueve(dt); const c = P.C.huesos[1].position; if (obra?.r.camara?.sigue || !obra) { if (sigueA && antesC) { const d = c.clone().sub(antesC).setY(0); if (d.length() < .5) { ctl.target.add(d); cam.position.add(d); } } } antesC = c.clone(); sigue(c); ctl.update(); R.render(E, cam);
}
let antesC = null;

async function arranca() {
  const [clips, manos, caras, esq, acc] = await Promise.all([abre(mov + 'clips.bin'), json('manos.json'), json('caras.json'), json('esqueleto.json'), json('acciones.json')]); datos = { clips, manos, caras, esq }; acciones = acc.acciones; P = await nueva(Q.get('ropa') || 'diario'); avance(); const m = P.m; E.add(P.C.grupo); m.base(Q.get('mov') || 'quieta');
  Object.assign(globalThis, { RLR: { esq, THREE, R, E, cam, ctl, P, m, sigue, principal, V: vista, actua, termina, cuadro, acciones, get obra() { return obra; }, get otra() { return otra; } } }); vista(Q.get('v') || 'cuerpo'); mide(); addEventListener('resize', mide);
  $('carga').style.opacity = 0; setTimeout(() => $('carga').remove(), 500);
  if (Q.has('foto')) { globalThis.PASO = (dt, n = 1) => { if (globalThis.QUIETA) { P.pelo.mueve(0); R.render(E, cam); return; } for (let i = 0; i < n - 1; i++) { const r = R.render; R.render = () => { }; cuadro(dt); R.render = r; } cuadro(dt); }; PASO(1 / 60, 2); globalThis.LISTO = 1; return; }
  let antes = performance.now(); R.setAnimationLoop(t => { const dt = Math.min(.05, (t - antes) / 1000); antes = t; cuadro(Math.max(dt, .001)); globalThis.LISTO = (globalThis.LISTO || 0) + 1; });
}
const VISTAS = { cuerpo: [.88, 2.05, 12], medio: [1.32, .94, 10], rostro: [1.61, .40, 14] };
function vista(n, g) { const [y, alto, a] = VISTAS[n], d = Math.max(alto, .9 * alto / cam.aspect * .55) / 2 / Math.tan(cam.fov * Math.PI / 360) * 1.05, r = (g ?? (Q.has('g') ? +Q.get('g') : a)) * Math.PI / 180; ctl.target.set(0, y, 0); cam.position.set(Math.sin(r) * d, y + .1, Math.cos(r) * d); ctl.update(); }
function mide() { R.setSize(innerWidth, innerHeight, false); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); }
arranca().catch(e => { $('dice').textContent = 'No se pudo cargar: ' + e.message; console.error(e); });
