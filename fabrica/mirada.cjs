// RLR · Avatar — Ricardo López Reyero
// ¿Miran siempre a los ojos? Veinte segundos en cada página, sin tocar nada: los ojos no pueden irse a otro lado.
//   node fabrica/mirada.cjs [carpeta de fotos] [https://sitio]          ISLA_GPU=1 con la tarjeta del equipo · NAVEGADOR=<ruta a navegador.cjs de la Isla>
const http = require('http'), fs = require('fs'), path = require('path'), { lanza } = require(process.env.NAVEGADOR || '/tmp/isla-publica/x/herramientas/pruebas/navegador.cjs'), _RLR = 'Ricardo López Reyero';
const W = path.resolve(__dirname, '../web'), T = { html: 'text/html', js: 'text/javascript', json: 'application/json', webp: 'image/webp', svg: 'image/svg+xml', png: 'image/png', jpg: 'image/jpeg', wasm: 'application/wasm' }, [dir = '', sitio] = process.argv.slice(2);
(async () => {
  const s = http.createServer((q, a) => { let f = path.join(W, decodeURIComponent(q.url.split('?')[0])); if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html'); if (!f.startsWith(W) || !fs.existsSync(f)) { a.writeHead(404); return a.end(); } a.writeHead(200, { 'content-type': T[f.split('.').pop()] || 'application/octet-stream' }); a.end(fs.readFileSync(f)); }).listen(0, '127.0.0.1'); await new Promise(r => s.once('listening', r));
  const base = sitio || 'http://127.0.0.1:' + s.address().port, nav = await lanza(); let mal = 0; if (dir) fs.mkdirSync(dir, { recursive: true });
  for (const u of process.env.SOLO?.split(',') || ['/nueve/', '/siete/', '/mujer/', '/hombre/', '/']) {
    const p = await nav.newPage({ viewport: { width: 1100, height: 760 } }), err = [];
    if (!sitio) await p.route(base + '/**', async r => { const q = new URL(r.request().url()).pathname, f = path.join(W, q); if (fs.existsSync(f)) return r.continue(); const x = await r.fetch({ url: 'https://avatar.capitaltorreon.com' + q }).catch(() => null); return x ? r.fulfill({ response: x }) : r.abort(); });
    /* los modelos de la portada no están en el repositorio: se piden al sitio */ p.on('pageerror', e => err.push(String(e).slice(0, 160))); await p.goto(base + u); await p.waitForFunction(u === '/' ? 'globalThis.RLR?.m?.vida' : 'globalThis.LISTO', null, { timeout: 90000 }); await p.waitForTimeout(2500);
    const r = await p.evaluate(async casa => { const G = casa ? null : YO.E.modules.find(m => m.gazer).gazer, V = casa && RLR.m.vida.mirar.constructor; let fuera = 0, peor = 0; for (let i = 0; i < 100; i++) { await new Promise(f => setTimeout(f, 200)); let g; if (G) g = Math.hypot(...G.off) * 57.3; else { const c = RLR.m.B[1].position, a = new V(c.x, 1.65, c.z), x = RLR.m.vida.mirar.clone().sub(a), y = RLR.cam.position.clone().sub(a); g = x.angleTo(y) * 57.3; } if (g > 3.5) fuera++; peor = Math.max(peor, g); } return { fuera, peor: +peor.toFixed(1) }; }, u === '/');
    const ok = !r.fuera && !err.length; if (!ok) mal++; console.log(ok ? '✓' : '✗', u, `ojos fuera ${r.fuera} de 100 veces · lo más que se movieron ${r.peor}°`, err.join(' ')); if (dir) await p.screenshot({ path: `${dir}/ojos${u.replaceAll('/', '_')}.png` }); await p.close();
  }
  await nav.close(); s.close(); process.exit(mal ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(1); });
