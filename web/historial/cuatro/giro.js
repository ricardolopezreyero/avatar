// RLR · Giro de fotos de la V4 (72 tomas de Unreal) y paso al 3D cuando se pide — Ricardo López Reyero
const N = 72, caja = document.getElementById('fotos'), lz = caja.querySelector('canvas'), cx = lz.getContext('2d'), F = [], base = new URL('giro/', import.meta.url).href;
const Q = new URLSearchParams(location.search); let pos = +(Q.get('g') || 4) / 5, vel = 0, asido = null, visto = -1, tresD = null, mueve = !Q.has('foto') && !matchMedia('(prefers-reduced-motion: reduce)').matches ? 1 : 0;
const mod = i => ((i % N) + N) % N, lista = i => F[i]?.complete && F[i].naturalWidth;
const pide = i => new Promise(r => { if (F[i]) return r(); const im = F[i] = new Image(); im.onload = () => { visto = -1; r(); }; im.onerror = r; im.src = base + String(i).padStart(2, '0') + '.webp'; });
/** Primero la de frente, luego vueltas cada vez más finas, así se puede girar desde el principio. */
(async () => { await pide(mod(Math.round(pos))); globalThis.LISTO = 3; for (const p of [8, 4, 2, 1]) await Promise.all([...Array(N / p).keys()].map(k => pide(k * p))); globalThis.GIRO = [...F.keys()].filter(lista).length; })();
const pinta = () => {
  const d = Math.min(devicePixelRatio, 2), w = caja.clientWidth * d, h = caja.clientHeight * d; if (!w) return; if (lz.width !== w || lz.height !== h) { lz.width = w; lz.height = h; visto = -1; }
  let q = mod(Math.round(pos)); for (let k = 0; k < N / 2 && !lista(q); k++) q = lista(mod(Math.round(pos) + k)) ? mod(Math.round(pos) + k) : mod(Math.round(pos) - k);
  if (q === visto || !lista(q)) return; visto = q; const im = F[q], a = im.naturalWidth, b = im.naturalHeight, e = Math.max(h / b, Math.min(w / a, h / b * 1.25)), A = a * e, B = b * e, x = (w - A) / 2, y = h - B; cx.imageSmoothingQuality = 'high';
  // pantallas muy anchas: el fondo de la propia foto se alarga a los lados
  if (x > 0) { cx.drawImage(im, 0, 0, 2, b, 0, y, x + 1, B); cx.drawImage(im, a - 2, 0, 2, b, x + A - 1, y, x + 2, B); } cx.drawImage(im, x, y, A, B);
};
let t0 = performance.now(); const ciclo = t => { const dt = Math.min(t - t0, 50) / 1000; t0 = t; if (document.body.dataset.modo === 'foto') { if (!asido) { pos += vel * dt; vel *= Math.exp(-dt * 3.2); if (mueve) pos = 4 + 7 * Math.sin((t - mueve) / 2600) * Math.min(1, (t - mueve) / 1500); } pinta(); } requestAnimationFrame(ciclo); };
if (mueve) mueve = t0; requestAnimationFrame(ciclo);
const quieto = () => { mueve = 0; caja.querySelector('small').style.opacity = 0; };
lz.onpointerdown = e => { quieto(); asido = [e.clientX, pos, e.clientX, performance.now()]; vel = 0; lz.setPointerCapture(e.pointerId); };
lz.onpointermove = e => { if (!asido) return; const k = 30 / Math.max(360, Math.min(innerWidth, 900)); pos = asido[1] + (e.clientX - asido[0]) * k; const n = performance.now(); vel = (e.clientX - asido[2]) * k / Math.max(.008, (n - asido[3]) / 1000); asido[2] = e.clientX; asido[3] = n; };
lz.onpointerup = lz.onpointercancel = () => { asido = null; vel = Math.max(-25, Math.min(25, vel)); };
lz.onkeydown = e => { const p = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (p) { quieto(); pos += p; } };
const modo = m => { document.body.dataset.modo = m; for (const b of document.querySelectorAll('#modo button')) b.setAttribute('aria-pressed', b.dataset.m === m); if (m === '3d') tresD ??= import('../una/visor.js'); visto = -1; };
for (const b of document.querySelectorAll('#modo button')) b.onclick = () => modo(b.dataset.m); if (Q.get('modo') === '3d') modo('3d');
