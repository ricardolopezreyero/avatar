// RLR · Una persona de cerca (H1 y M1 usan esta misma página; quién es viene en <script id="quien"> de su index.html): cámara, luz, caras y ropa sobre el motor de photohuman (motor/, MIT) — Ricardo López Reyero
// En la dirección: ?vista=ojos&luz=dura abre así; ?cuadros=1 enseña los cuadros por segundo; ?movil=1 fuerza la versión reducida.
const YO = JSON.parse(document.querySelector('#quien').textContent), trae = f => import(new URL('motor/src/' + f, document.baseURI));
const [{ Engine }, { assemble }, { Quality }] = await Promise.all(['core/renderer.js', 'assemble.js', 'ui/quality.js'].map(trae));
const _RLR = 'Ricardo López Reyero', $ = s => document.querySelector(s), Q = new URLSearchParams(location.search), lienzo = $('#lienzo'), rad = Math.PI / 180;
const MOVIL = Q.has('movil') || matchMedia('(pointer: coarse)').matches;

// lente de 85 mm (12 / tan(fov/2) ≈ 85 → 16°); de cerca se cierra el lente, no se acerca la cámara: así la cara no se deforma
const VISTAS = { cara: { t: [0, 1.645, .05], yaw: 8, pitch: 1, dist: 1.5, fov: 11.5 }, ojos: { t: [0, 1.68, .08], yaw: 4, pitch: 1, dist: 1.5, fov: 6 }, perfil: { t: [0, 1.62, .02], yaw: 84, pitch: 1, dist: 1.8, fov: 12.5 }, medio: { t: [0, 1.42, .02], yaw: 8, pitch: 1, dist: 2.6, fov: 18 }, cuerpo: { t: [0, .74, 0], yaw: 10, pitch: 1, dist: 6, fov: 23.5 }, espalda: { t: [0, 1.2, 0], yaw: 196, pitch: 2, dist: 3.4, fov: 20 }, manos: { t: [.262, .765, .07], yaw: 62, pitch: 4, dist: 1.6, fov: 9.5 }, pies: { t: [.02, .02, .03], yaw: 28, pitch: 24, dist: 2, fov: 12 } };
// más alta o más bajo que el molde (YO.alto, en metros): la cámara sube con la cara
const ALTO = YO.alto || 0; for (const n in VISTAS) { const t = VISTAS[n].t; t[1] += ALTO * Math.min(1, t[1] / 1.645); } VISTAS.cuerpo.fov *= 1 + ALTO / 1.7;
const L = (on, yaw, pitch, power, size, warm) => ({ on, yaw, pitch, power, size, warm });
const LUCES = { estudio: { envIntensity: .25, key: L(true, 48, 36, 2.4, 14, 0), rim: L(true, 205, 25, 1.6, 8, -.1) }, pareja: { envIntensity: 1, key: L(false, 48, 36, 2.4, 14, 0), rim: L(false, 205, 25, 1.6, 8, -.1) }, dura: { envIntensity: .12, key: L(true, -75, 20, 2.6, 5, .3), rim: L(true, 140, 20, 1.6, 6, -.4) } };
if (YO.luz) LUCES.estudio = { envIntensity: YO.luz[0], key: L(true, ...YO.luz[1]), rim: L(true, ...YO.luz[2]) };
const ROPA = Object.fromEntries(Object.entries(YO.ropa).map(([k, v]) => [k, v.slice(1)])), nombres = o => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, v[0]])); // sin camisa (sólo H1): siempre con short; el cuerpo trae además un bóxer liso

const E = new Engine(lienzo, { base: 'motor/assets/' }), falla = t => { $('#carga').classList.remove('ya'); $('#dice').textContent = t; };
const avanza = f => { $('#barra').style.transform = `scaleX(${f})`; };
lienzo.addEventListener('webglcontextlost', e => { e.preventDefault(); falla('El navegador soltó la imagen. Recarga la página.'); });
const orden = ['people', 'skin', 'eyes', 'hair', 'clothes', 'acting', 'person'];
await assemble(E, { person: YO.id + (MOVIL ? '_movil' : ''), only: orden.slice(0, 6), onProgress: n => avanza(Math.min(.55, n / 1.8e7)), onStage: k => avanza(.55 + .4 * orden.indexOf(k) / 6) }).catch(e => { falla(/webgl2|float/.test(e.message) ? 'Este navegador no puede dibujar a ' + YO.nombre + '. Prueba con la versión más nueva de Chrome, Edge o Safari.' : 'No llegó una parte. Revisa tu conexión y recarga.'); throw e; });
Object.assign(E.params, { env: 'softbox', backdrop: 'color', backdropColor: [.05, .055, .065], bloom: 0, grain: .02, vignette: .12, aperture: 5.6 }); await E.env.set('softbox');
// Ve siempre a los ojos de quien lo está diseñando: nunca voltea a otro lado, tampoco con las caras de duda o enojo. Sigue parpadeando y sigue pasando de un ojo al otro, que es lo que lo hace verse vivo
const ACTUA = E.modules.find(m => m.gazer); ACTUA.gazer.patience = Infinity; for (const c of Object.values(ACTUA.feel)) delete c.look;

// ---- cámara: arrastrar gira, rueda o dos dedos acercan; todo llega con suavidad
const meta = { t: [0, 0, 0], yaw: 0, pitch: 0, dist: 1, fov: 11 }, va = { t: [0, 0, 0], yaw: 0, pitch: 0, dist: 1, fov: 11 }; let vista = '', forma = 1;
const pon = (n, ya) => { const v = VISTAS[n]; vista = n; Object.assign(meta, v, { t: v.t.slice() }); if (ya) Object.assign(va, v, { t: v.t.slice() }); };
const camara = dt => { const k = 1 - Math.exp(-dt * 6); for (let i = 0; i < 3; i++) va.t[i] += (meta.t[i] - va.t[i]) * k; for (const c of ['yaw', 'pitch', 'dist', 'fov']) va[c] += (meta[c] - va[c]) * k; const C = E.camera; for (let i = 0; i < 3; i++) C.target[i] = va.t[i]; C.yaw = va.yaw; C.pitch = va.pitch; C.dist = va.dist; C.fov = Math.min(40, 2 * Math.atan(Math.tan(va.fov * rad / 2) * Math.max(1, (va.fov * va.dist > 60 ? .44 : .62) / forma)) / rad); };
const acerca = f => { meta.fov = Math.max(4, Math.min(24, meta.fov * f)); const cuerpo = Math.max(0, Math.min(1, (meta.fov * meta.dist - 20) / 90)); if (/^(cara|ojos|perfil|medio)$/.test(vista)) { meta.t[1] = 1.67 + ALTO - cuerpo * .5; } };
const dedos = new Map(); let abre = 0;
lienzo.addEventListener('pointerdown', e => { lienzo.setPointerCapture(e.pointerId); dedos.set(e.pointerId, [e.clientX, e.clientY]); abre = 0; });
lienzo.addEventListener('pointermove', e => {
  const d = dedos.get(e.pointerId); if (!d) return; const x = e.clientX - d[0], y = e.clientY - d[1]; d[0] = e.clientX; d[1] = e.clientY;
  if (dedos.size === 1) { meta.yaw -= x * .28; meta.pitch = Math.max(-12, Math.min(35, meta.pitch + y * .18)); } else { const [a, b] = [...dedos.values()], s = Math.hypot(a[0] - b[0], a[1] - b[1]); if (abre) acerca(abre / s); abre = s; }
});
for (const n of ['pointerup', 'pointercancel']) lienzo.addEventListener(n, e => { dedos.delete(e.pointerId); abre = 0; });
lienzo.addEventListener('wheel', e => { e.preventDefault(); acerca(Math.exp(Math.max(-60, Math.min(60, e.deltaY)) * .004)); }, { passive: false });
lienzo.addEventListener('keydown', e => { const k = { ArrowLeft: [-8, 0], ArrowRight: [8, 0], ArrowUp: [0, 5], ArrowDown: [0, -5] }[e.key]; if (k) { meta.yaw += k[0]; meta.pitch = Math.max(-12, Math.min(35, meta.pitch + k[1])); } else if (e.key === '+') acerca(.88); else if (e.key === '-') acerca(1.14); else return; e.preventDefault(); });

// ---- los mandos
const luz = n => { const v = LUCES[n]; E.params.envIntensity = v.envIntensity; Object.assign(E.params.key, v.key); Object.assign(E.params.rim, v.rim); };
const capas = { ...E.params.layers }, gris = si => Object.assign(E.params.layers, capas, si ? { skin: 9, eyes: 9, hair: 0 } : {});
const viste = n => { const [top, topColor, bottom, shoes = 'sneakers', bottomColor = bottom === 'jeans' ? '#1b2233' : '#23262b'] = ROPA[n]; Object.assign(E.params.clothes, { top, topColor, bottom, shoes, bottomColor }); };
// la piel fina del cuerpo (6 MB) sólo se baja al acercarse a él, y no en celular
const fino = () => { if (!MOVIL && !globalThis.PAUSA) E.skin.cerca?.().catch(() => {}); };
// Pies: se quita los tenis; Espalda y Sin camisa: con short, siempre
const mira = (n, ya) => { pon(n === 'sincamisa' ? 'cuerpo' : n, ya); if (n === 'sincamisa') TEMAS.Ropa.hoy = 'sincamisa'; viste(n === 'espalda' && ROPA.sincamisa ? 'sincamisa' : TEMAS.Ropa.hoy); if (n === 'pies') E.params.clothes.shoes = 'none'; if (/manos|pies/.test(n)) fino(); };
const TEMAS = {
  Vista: { hoy: 'cara', op: { cara: 'Cara', ojos: 'Ojos', perfil: 'Perfil', medio: 'Medio', cuerpo: 'Cuerpo', espalda: 'Espalda', manos: 'Manos', ...YO.vistas }, pon: n => mira(n) },
  Luz: { hoy: 'estudio', op: { estudio: 'Estudio', pareja: 'Pareja', dura: 'De lado' }, pon: luz },
  Cara: { hoy: 'Neutral', op: { Neutral: YO.tranquilo, Smile: 'Sonríe', Laugh: 'Se ríe', Surprise: 'Sorpresa', Doubt: 'Duda', Sad: 'Triste', Angry: 'Enojo' }, pon: n => { const suave = n === 'Neutral' && YO.animo, suaviza = YO.sonrisa; /* tranquila, con una sonrisa apenas */ E.params.acting.feeling = suave ? 'Smile' : n; E.params.acting.strength = suave || (n === 'Smile' ? (suaviza || .7) : .85); } },
  Ropa: { hoy: Object.keys(ROPA)[0], op: nombres(YO.ropa), pon: viste },
  ...YO.pelo && { Pelo: { hoy: Object.keys(YO.pelo)[0], op: nombres(YO.pelo), pon: n => { Object.assign(E.params.hair, YO.pelo[n][1]); } } },
  Forma: { hoy: 'piel', op: { piel: 'Con piel', gris: 'Sólo la forma, en gris' }, pon: n => gris(n === 'gris') },
};
const boton = (t, on, f) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.setAttribute('aria-pressed', on); b.onclick = f; return b; };
let tema = 'Vista';
const pinta = () => {
  $('#temas').replaceChildren(...Object.keys(TEMAS).map(n => boton(n, n === tema, () => { tema = n; pinta(); })));
  const T = TEMAS[tema]; $('#fichas').setAttribute('aria-label', tema); $('#fichas').replaceChildren(...Object.entries(T.op).map(([k, t]) => boton(t, k === T.hoy, () => { T.hoy = k; T.pon(k); for (const b of $('#fichas').children) b.setAttribute('aria-pressed', b.textContent === t); })));
};
for (const [n, q] of [['Vista', 'vista'], ['Luz', 'luz'], ['Cara', 'cara'], ['Ropa', 'ropa'], ['Pelo', 'pelo'], ['Forma', 'forma']]) { const T = TEMAS[n], v = Q.get(q); if (!T) continue; if (T.op[v]) T.hoy = v; if (n !== 'Vista') T.pon(T.hoy); }
mira(TEMAS.Vista.hoy, true);
pinta();

// ---- el ciclo: la nitidez sube o baja sola según lo que aguante el aparato, y se guarda aparte para cerca y lejos
// Medido en una MacBook Air M5 a 1440×810 con pantalla retina: la cara pesa tres veces más que el cuerpo entero.
const nitidez = new Quality(E, 0), TOPE = { ojos: 2, face: 4, chest: 5, body: 5 }, NIVEL = MOVIL ? { ojos: 0, face: 1, chest: 1, body: 2 } : { ...TOPE, ojos: 1, face: 3 }, LENTO = { ojos: 32, face: 30, chest: 21, body: 21 }, bajo = {}; let abierto = Infinity, prueba = null, malas = 0; nitidez.set('auto');
const aplica = nitidez.apply.bind(nitidez); nitidez.apply = n => { aplica(n); if (nitidez.view === 'ojos' || nitidez.view === 'face') E.params.hairSamples = 2; }; // de cerca, cuatro muestras de pelo cuestan un tercio del cuadro y no se notan
nitidez.at = (v, mueve) => { nitidez.moving = mueve; if (v !== nitidez.view) { nitidez.view = v; prueba = null; nitidez.apply(Math.min(NIVEL[v], nitidez.top)); } };
nitidez.choose = (ahora, f) => { // f: milisegundos por cuadro
  const v = nitidez.view, l = nitidez.level, pasa = n => { NIVEL[v] = n; nitidez.apply(n); }; nitidez.d.length = 0;
  if (prueba && f > prueba.f * .92 && l) { const vuelve = prueba.l; prueba = null; bajo[v] = ahora; LENTO[v] = Math.max(LENTO[v], f * 1.2); return pasa(vuelve); } // bajar no ayudó: el freno es otro (ahorro de batería), se regresa
  malas = f > LENTO[v] ? malas + 1 : 0; if (malas > 1 && l && ahora - abierto > 5000) { malas = 0; prueba = { f, l }; bajo[v] = ahora; return pasa(l - 1); }
  prueba = null; if (f < (v === 'ojos' ? 21 : 18.5) && l < Math.min(TOPE[v] - (MOVIL ? 2 : 0), nitidez.top) && ahora - (bajo[v] ?? -1e9) > 9000) { bajo[v] = ahora - 4000; pasa(l + 1); }
}; 
let mide = true, antes = 0, n = 0, dicho = 0, corre = true;
new ResizeObserver(() => { mide = true; }).observe(lienzo);
const talla = () => { mide = false; const w = lienzo.clientWidth, h = lienzo.clientHeight, d = nitidez.fit(w, h), a = Math.max(16, Math.round(w * d)), b = Math.max(16, Math.round(h * d)); forma = w / h; if (lienzo.width !== a) lienzo.width = a; if (lienzo.height !== b) lienzo.height = b; };
const lista = E.hair?.ready?.(), tope = new Promise(r => setTimeout(r, 15000)); let peinado = false; Promise.race([lista, tope]).then(() => { peinado = true; }); document.addEventListener('visibilitychange', () => { antes = 0; nitidez.gap(); });
const cuadros = Q.has('cuadros') && $('#cuadros'); if (cuadros) cuadros.hidden = false;
let malos = 0;
const ciclo = ahora => {
  if (!corre) return; requestAnimationFrame(ciclo); if (document.hidden || globalThis.PAUSA) { antes = 0; nitidez.gap(); return; }
  const dt = antes ? Math.min(.1, (ahora - antes) / 1000) : 1 / 60; antes = ahora; camara(dt); const cerca = va.fov * va.dist; if (cerca < 24 && va.t[1] < 1.4) fino();
  try { nitidez.at(cerca > 60 ? 'body' : cerca > 28 ? 'chest' : cerca > 10 ? 'face' : 'ojos', Math.abs(meta.fov - va.fov) > .3 || Math.abs(meta.dist - va.dist) > .05); if (mide || nitidez.density() !== nitidez.dens) talla(); nitidez.begin(); E.render(dt); nitidez.end(); malos = 0; } catch (e) { nitidez.end(); if (!malos++) console.warn(e); if (malos > 3 && nitidez.less()) malos = 0; if (malos > 20) { corre = false; falla('Este aparato no pudo dibujar a H1.'); } return; }
  nitidez.tick(ahora); if (++n > 8 && peinado && !globalThis.LISTO) { globalThis.LISTO = true; abierto = ahora; avanza(1); $('#carga').classList.add('ya'); }
  if (cuadros && ahora - dicho > 500) { dicho = ahora; cuadros.textContent = `${Math.round(nitidez.fps)} cuadros · ${lienzo.width}×${lienzo.height} · nivel ${nitidez.level}`; }
};
Object.assign(globalThis, { YO: { E, nitidez, pon, luz, gris, viste, TEMAS, meta, va } }); requestAnimationFrame(ciclo);
