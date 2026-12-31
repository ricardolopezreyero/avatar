// RLR · Visor de la V5 — Ricardo López Reyero
import * as THREE from 'three';
import { monta } from './escena.js';
import { persona, CONJUNTOS, PERSONAS } from './persona.js';
import { abre } from './cuerpo.js';
import { Biblioteca, Motor } from './mueve.js';
import { Obra } from './acciones.js';
import { Vive } from './vive.js';
const _RLR = 'Ricardo López Reyero', Q = new URLSearchParams(location.search), $ = i => document.getElementById(i), aqui = new URL('.', import.meta.url).href, base = Q.get('base') || aqui + 'datos/', mov = aqui + '../movimientos/';
const { R, E, cam, ctl, sigue, principal, piso } = monta($('lienzo'), Q.has('foto')); let hechos = 0; const avance = () => { const b = $('barra'); if (b) b.style.width = Math.min(100, ++hechos / 21 * 100) + '%'; };
const json = async n => (await fetch(mov + n)).json();

let elegida = Q.get('ropa') || 'diario', puesta = elegida, P, datos, obra = null, otra = null, acciones = [];
const quien = PERSONAS.find(p => p.id === Q.get('quien')) || PERSONAS.find(p => p.inicio), amiga = PERSONAS[(PERSONAS.indexOf(quien) + 1) % PERSONAS.length];
const nueva = async (ropa, q = quien) => { const p = await persona(base, R, avance, q); await p.viste(ropa); p.m = new Motor(p.C, new Biblioteca(...datos.clips), datos.manos, datos.caras, datos.esq); return p; };

/** Actúa una acción de la lista. Si hace falta otra persona, la carga la primera vez. */
async function actua(id, o = {}) {
  let r = typeof id === 'object' ? id : acciones.find(a => a.id === +id || a.nombre === id); if (!r) throw new Error('No conozco la acción ' + id);
  if (P.C.hombre && r.el) r = { ...r, ...r.el };      // lo que cambia por ser él: su espalda es más ancha
  if (r.otra && !otra) { otra = await nueva(r.otra.ropa || 'gym', amiga); otra.m.base('quieta_b'); } if (obra) { obra.acaba(); obra = null; }
  const pone = r.ropa || elegida; if (puesta !== pone) { await P.viste(pone); puesta = pone; } if (r.otra) { await otra.viste(r.otra.ropa || 'gym'); E.add(otra.C.grupo); otra.pelo.calma(); } else if (otra) E.remove(otra.C.grupo);
  if (o.suave) { const c = P.C.huesos[1].position, p = P.m.pistas.at(-1); obra = new Obra(r, { E, cam, piso, P, otra, corte: false, nivel: o.nivel || 2, lugar: new THREE.Vector3(c.x, 0, c.z), rumbo: P.m.rumboDe(p) }); return obra; }
  P.C.huesos[1].position.set(0, 1, 0); antesC = null; obra = new Obra(r, { E, cam, piso, P, otra, corte: true, nivel: o.nivel || 2 }); P.pelo.calma(); P.pelo.planos = [[0, 1, 0, r.ambiente ? -9 : .01], ...(r.planos || [])]; encuadra(r); return obra;
}
function encuadra(r) { const c = r.camara || {}, [x, y, z] = c.foco || [0, .9, 0], g = (c.giro ?? 25) * Math.PI / 180, d = (c.dist ?? 4.4) * Math.max(1, .62 / cam.aspect); ctl.target.set(x, y, z); cam.position.set(x + Math.sin(g) * d, y + (c.alto ?? .35), z + Math.cos(g) * d); ctl.update(); }
function termina() { if (!obra) return; const h = obra.r.habito, e = obra.corte; obra.acaba(); obra = null; P.pelo.planos = [[0, 1, 0, .01]]; if (otra) E.remove(otra.C.grupo); if (!h) P.m.base('quieta', { funde: e ? .01 : .45, lugar: e ? new THREE.Vector3() : undefined, rumbo: e ? 0 : undefined }); if (e) { P.pelo.calma(); antesC = null; } alAcabar?.(h); }
let alAcabar = null, vive = null, suelta = false;
let sigueA = true;
function cuadro(dt) {
  if (obra) { obra.avanza(dt); if (!obra.r.bucle && obra.t >= obra.r.dura && !obra.quieta) { if (globalThis.RLR?.cierra && obra.corte) { obra.quieta = true; globalThis.RLR.cierra(); } else termina(); } }
  if (vive) { vive.paso(dt, suelta && !obra); const p = P.m.pistas.at(-1); if (!obra && p.fin && !p.c.bucle) { P.m.base('quieta', { funde: .5 }); alAcabar?.(false); } }
  const L = obra?.actores.length > 1 ? [otra, P] : [P]; if (obra?.r.manda) L.reverse(); for (const p of L) { p.m.paso(dt); p.luzBoca(); } if (L.length > 1) for (const a of obra.actores) { a.m.enBrazos(0); a.m.cuerpo.ajusta(); a.m.cuerpo.grupo.updateMatrixWorld(true); a.despues(0); }
  if (obra) obra.cierra(dt); for (const p of L) p.pelo.mueve(dt); const c = P.C.huesos[1].position; if (obra?.r.camara?.sigue || !obra) { if (sigueA && antesC) { const d = c.clone().sub(antesC).setY(0); if (d.length() < .5) { ctl.target.add(d); cam.position.add(d); } } } if (obra?.r.camara?.sube) { const y0 = obra.altura ??= c.y, y = y0 + (c.y - y0) * (1 - Math.exp(-3.2 * dt)); if (sigueA) { ctl.target.y += y - y0; cam.position.y += y - y0; } obra.altura = y; } antesC = c.clone(); if (piso.visible) piso.position.set(Math.round(c.x), piso.position.y, Math.round(c.z)); sigue(c); ctl.update(); R.render(E, cam);
}
let antesC = null;

async function arranca() {
  const [clips, manos, caras, esq, acc] = await Promise.all([abre(mov + 'clips.bin'), json('manos.json'), json('caras.json'), json('esqueleto.json'), json('acciones.json')]); datos = { clips, manos, caras, esq }; acciones = acc.acciones; P = await nueva(Q.get('ropa') || 'diario'); avance(); const m = P.m; E.add(P.C.grupo); m.base(Q.get('mov') || 'quieta');
  Object.assign(globalThis, { RLR: { esq, THREE, R, E, cam, ctl, P, m, sigue, principal, V: vista, actua, termina, cuadro, acciones, manos, caras, nombres: Object.keys(m.bib.clips), CONJUNTOS: CONJUNTOS.filter((c, i) => P.C.hombre ? i < 2 || c.hombre : !c.hombre), PERSONAS, quien, get vive() { return vive; }, set suelta(v) { suelta = v; }, get suelta() { return suelta; }, set alAcabar(f) { alAcabar = f; }, async viste(id) { elegida = id; if (!obra?.r.ropa && puesta !== id) { await P.viste(id); puesta = id; } }, get puesta() { return puesta; }, get obra() { return obra; }, get otra() { return otra; } } }); vive = new Vive(m, cam, r => actua(r, { suave: true })); vista(Q.get('v') || 'cuerpo'); mide(); addEventListener('resize', mide); new ResizeObserver(mide).observe(R.domElement.parentElement);
  $('carga').style.opacity = 0; setTimeout(() => $('carga').remove(), 500);
  if (Q.has('foto')) { globalThis.PASO = (dt, n = 1) => { if (globalThis.QUIETA) { P.pelo.mueve(0); R.render(E, cam); return; } for (let i = 0; i < n - 1; i++) { const r = R.render; R.render = () => { }; cuadro(dt); R.render = r; } cuadro(dt); }; PASO(1 / 60, 2); globalThis.LISTO = 1; return; }
  suelta = true; dispatchEvent(new Event('avatar-listo')); let antes = performance.now(); R.setAnimationLoop(t => { const dt = Math.min(.05, (t - antes) / 1000); antes = t; cuadro(Math.max(dt, .001)); globalThis.LISTO = (globalThis.LISTO || 0) + 1; });
}
const VISTAS = { cuerpo: [.88, 2.05, 12], medio: [1.32, .94, 10], rostro: [1.61, .40, 14], espalda: [1.10, 1.30, 192], manos: [0, .36, 20, 'hand_l', .09], pies: [0, .95, 28, 'ball_l', .03] };
function vista(n, g) {
  const [y0, alto, a, hueso, sube = 0] = VISTAS[n], d = Math.max(alto, .9 * alto / cam.aspect * .55) / 2 / Math.tan(cam.fov * Math.PI / 360) * 1.05, k = P.m.pistas.length ? P.m.rumboDe(P.m.pistas.at(-1)) : 0, r = (g ?? (Q.has('g') ? +Q.get('g') : a)) * Math.PI / 180 + k;
  const c = P.C.huesos[P.C.I[hueso || (n === 'cuerpo' || n === 'espalda' ? 'pelvis' : 'head')]].getWorldPosition(new THREE.Vector3()); if (n === 'pies') { P.C.huesos[P.C.I.ball_r].getWorldPosition(cam.position); c.lerp(cam.position, .5); } c.y = hueso ? c.y + (n === 'manos' ? -.05 : sube) : P.C.alto(y0);
  ctl.target.copy(c); cam.position.set(c.x + Math.sin(r) * d, c.y + (n === 'pies' ? .42 * d : .1), c.z + Math.cos(r) * d); antesC = P.C.huesos[1].position.clone(); ctl.update(); }
function mide() { const l = R.domElement.parentElement.getBoundingClientRect(), a = Math.max(1, l.width) || innerWidth, h = Math.max(1, l.height) || innerHeight; R.setSize(a, h, false); cam.aspect = a / h; cam.updateProjectionMatrix(); }
arranca().catch(e => { $('dice').textContent = 'No se pudo cargar: ' + e.message; console.error(e); });
