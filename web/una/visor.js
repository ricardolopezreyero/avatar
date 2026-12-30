// RLR · Visor del avatar: gira, acerca y cambia de vista — Ricardo López Reyero
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import * as M from './materiales.js';
const _RLR = 'Ricardo López Reyero', Q = new URLSearchParams(location.search), $ = i => document.getElementById(i), P = globalThis.PERSONA || {}, base = Q.get('base') || P.datos || new URL('datos/', import.meta.url).href;

const R = new THREE.WebGLRenderer({ canvas: $('lienzo'), antialias: true, preserveDrawingBuffer: Q.has('foto') });
R.setPixelRatio(Math.min(devicePixelRatio, 2)); R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = .98; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap;
const E = new THREE.Scene(), cam = new THREE.PerspectiveCamera(24, 1, .05, 40), ctl = new OrbitControls(cam, R.domElement);
Object.assign(ctl, { enableDamping: true, dampingFactor: .07, minDistance: .28, maxDistance: 7, enablePan: true, zoomSpeed: .8, maxPolarAngle: Math.PI * .62, autoRotateSpeed: 1.6 });

/** Estudio de foto: paredes claras y tres paneles de luz; da los reflejos de ojos, piel y pelo. */
function estudio() {
  const s = new THREE.Scene(), caja = (c, i, p, t) => { const m = new THREE.Mesh(new THREE.BoxGeometry(...t), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: THREE.DoubleSide })); m.position.set(...p); m.lookAt(0, 1, 0); s.add(m); };
  s.add(new THREE.Mesh(new THREE.SphereGeometry(10, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: 'varying vec3 p; void main(){ p=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec3 p; void main(){ gl_FragColor=vec4(mix(vec3(.10,.095,.09),vec3(.34,.36,.39),smoothstep(-.6,.9,p.y)),1.); }' })));
  caja('#fff4e8', 9, [-3.6, 3.4, 4], [2.6, 3.2, .05]); caja('#e9f1ff', 2.6, [4.6, 2, 2.6], [2, 3.6, .05]); caja('#ffffff', 6, [2.8, 3.6, -4.2], [1.6, 2.6, .05]); caja('#ffffff', 3, [0, 6, 0], [3, .05, 3]);
  const g = new THREE.PMREMGenerator(R), t = g.fromScene(s, .015).texture; g.dispose(); return t;
}
E.environment = estudio(); E.environmentIntensity = P.luz?.ambiente ?? .78;
const luz = (c, i, p, sombra) => { const l = new THREE.DirectionalLight(c, i); l.position.set(...p); l.target.position.set(0, 1.1, 0); E.add(l, l.target); if (sombra) { l.castShadow = true; l.shadow.mapSize.set(4096, 4096); Object.assign(l.shadow.camera, { left: -.75, right: .75, top: 1.05, bottom: -1.25, near: 1, far: 9 }); l.shadow.bias = -.00025; l.shadow.normalBias = .003; l.shadow.radius = 5; } return l; };
const LZ = P.luz || {}, principal = luz('#fff1e2', LZ.principal ?? 2.5, [-2.1, 3.3, 3.6], true); luz('#dfeaff', LZ.relleno ?? .55, [3.4, 1.8, 2.6]); luz('#ffffff', 1.7, [2, 2.7, -3.4], true).shadow.mapSize.set(2048, 2048);

/** Fondo de papel continuo: el piso se funde con la pared. */
E.background = new THREE.Color('#cfd3d6');
const piso = new THREE.Mesh(new THREE.CircleGeometry(6, 64), new THREE.ShadowMaterial({ opacity: .16, color: '#1c232b' })); piso.rotation.x = -Math.PI / 2; piso.receiveShadow = true; E.add(piso);
{ const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'), g = x.createRadialGradient(128, 128, 4, 128, 128, 128); g.addColorStop(0, 'rgba(20,26,32,.55)'); g.addColorStop(.45, 'rgba(20,26,32,.2)'); g.addColorStop(1, 'rgba(20,26,32,0)'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); const m = new THREE.Mesh(new THREE.PlaneGeometry(.75, .62), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, toneMapped: false })); m.rotation.x = -Math.PI / 2; m.position.set(0, .001, .05); E.add(m); }

let hechos = 0, total = 21; const avance = () => { $('barra').style.width = Math.min(100, ++hechos / total * 100) + '%'; };
const TL = new THREE.TextureLoader();
const T = async (n, color, rep) => { const t = await TL.loadAsync(base + 't/' + n + '.webp'); t.flipY = false; t.colorSpace = color ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = Math.min(8, R.capabilities.getMaxAnisotropy()); t.wrapS = t.wrapT = THREE.RepeatWrapping; avance(); return t; };

const VISTAS = { cuerpo: [.72, 2.36, 14], medio: [1.32, .94, 10], rostro: [1.61, .40, 18], manos: [0.88, .30, 40, 0.24, 0.20], pies: [.10, .42, 28] };
let meta = null;
function vista(n, ya) {
  const [y, alto, g, x = 0, z = .03] = VISTAS[n], a = cam.aspect, an = { cuerpo: 1.02, medio: .62, rostro: .27, manos: .26, pies: .40 }[n], d = Math.max(alto, an / a) / 2 / Math.tan(cam.fov * Math.PI / 360) * 1.06, r = (Q.has('g') ? +Q.get('g') : g) * Math.PI / 180;
  const o = new THREE.Vector3(x, y, z), p = new THREE.Vector3(x + Math.sin(r) * d, y + (n === 'pies' ? d * .42 : n === 'cuerpo' ? .12 : .01), Math.cos(r) * d + z);
  document.querySelectorAll('[data-v]').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === n)); actual = n;
  if (ya) { cam.position.copy(p); ctl.target.copy(o); ctl.update(); } else meta = { p, o };
}
let actual = 'cuerpo';
document.querySelectorAll('[data-v]').forEach(b => b.onclick = () => vista(b.dataset.v));
$('gira').onclick = () => { ctl.autoRotate = !ctl.autoRotate; $('gira').setAttribute('aria-pressed', ctl.autoRotate); };
ctl.addEventListener('start', () => meta = null);
function mide() { const w = innerWidth, h = innerHeight; R.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); vista(actual, true); }

async function arranca() {
  const [g, cc, cn, cr, bc, bn, br, iris, esc, dc, dn, pe, ce, ps, mi, shn, sha, son, soa, pu, te] = await Promise.all([new GLTFLoader().loadAsync(base + 'una.glb').then(x => (avance(), x)), T('cara_c', 1), T('cara_n'), T('cara_r'), T('cuerpo_c', 1), T('cuerpo_n'), T('cuerpo_r'), T('iris', 1), T('esclera', 1), T('dientes_c', 1), T('dientes_n'), T('pelo'), T('cejas'), T('pestanas'), T('micro_n', 0, 1), T('shirt_n'), T('shirt_ao'), T('short_n'), T('short_ao'), T('punto_n', 0, 1), T('tela_n', 0, 1)]);
  const escote = new THREE.Vector2(9, 9);  // desde qué altura la ropa deja ver piel en vez del conjunto deportivo
  const cara = M.piel({ c: cc, n: cn, r: cr }, mi, { k: 'c', rep: 26, micro: .12, sat: .72, tono: [1.15, 1.15, 1.17], escote, ...P.cara, foto: P.cara?.foto && await T(P.cara.foto) }), cuerpo = M.piel({ c: bc, n: bn, r: br }, mi, { k: 'b', rep: 70, micro: .06, n: .6, sat: .70, tono: [1.13, 1.13, 1.15], escote, ...P.cuerpo }), oj = M.ojo(esc, iris, P.ojo), pelo = M.pelo(pe, P.pelo), COLOR_CEJA = { k: 'j', raiz: [.045, .026, .014], punta: [.075, .044, .024], corte: .22, br: .15, ...P.ceja };
  const mats = { piel_cara: cara, cartilago: cara, piel_cuerpo: cuerpo, gym_cuerpo: cuerpo, gym_cuello: cara, ojo_i: oj, ojo_d: oj, pelo0: pelo, pelo1: pelo,
    cejas: M.pelo(ce, COLOR_CEJA), pestanas: M.pestanas(ps),
    dientes: new THREE.MeshPhysicalMaterial({ map: dc, normalMap: dn, normalScale: new THREE.Vector2(1, -1), roughness: .3 }),
    sombra_ojo: M.sombraOjo(),
    lagrimal: new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: .16, roughness: .04, depthWrite: false }),
    camisa: M.tela(shn, sha, pu, '#dcdcd8', { k: 'a', rep: 46, fino: .35 }), short: M.tela(son, soa, te, '#1c2a44', { k: 's', rep: 60, fino: .5 }) };
  for (const [n, o] of Object.entries(P.telas || {})) mats[n] = M.tejido(te, o);
  if (Q.has('prueba')) { const q = Q.get('prueba'); if (q.includes('n')) cuerpo.normalMap = null; if (q.includes('m')) cuerpo.map = null; }
  g.scene.traverse(o => { if (!o.isMesh) return; const n = o.parent && mats[o.parent.name] ? o.parent.name : o.name; o.material = mats[n] || o.material; o.castShadow = !/ojo|lagri|pest|dient|cartil/.test(n); o.receiveShadow = !/sombra|lagri/.test(n); if (n === 'pestanas') o.renderOrder = 3; if (n === 'lagrimal' || n === 'sombra_ojo') o.renderOrder = 2; o.frustumCulled = false; if (n === 'cejas' && P.ceja?.oculta) o.visible = false; });
  for (const [n, t, m] of [['pelo0', pe, P.pelo], ['pelo1', pe, P.pelo], ['cejas', ce, COLOR_CEJA]]) {  // segunda pasada: las puntas finas del pelo, transparentes
    const o = g.scene.getObjectByName(n), f = new THREE.Mesh(o.geometry, M.pelo(t, { ...(m || {}), orilla: true, k: (m?.k || '') + 'o' })); f.renderOrder = 5; f.frustumCulled = false; f.receiveShadow = true; o.add(f); o.customDepthMaterial = M.sombraPelo(t); o.userData.sinSombra = n === 'pelo0';
  }
  g.scene.traverse(o => { if (o.userData.sinSombra) o.castShadow = false; });
  E.add(g.scene); globalThis.RLR = { E, cam, ctl, R, mats, vista, principal, THREE };
  if (P.prendas) {  // persona con ropero: un botón por conjunto
    const todas = new Set(P.prendas.flatMap(q => q.piezas)), botones = P.prendas.map(q => { const b = document.createElement('button'); b.textContent = q.nombre; b.onclick = () => viste(q); $('ropero').append(b); return b; });
    const viste = q => { escote.set(...(q.escote || [9, 9])); for (const n of todas) g.scene.getObjectByName(n).visible = q.piezas.includes(n); botones.forEach((b, i) => b.setAttribute('aria-pressed', P.prendas[i] === q)); };
    viste(P.prendas.find(q => q.id === Q.get('ropa')) || P.prendas[0]);
  } else {
  const viste = gym => { for (const [n, v] of [['camisa', !gym], ['short', !gym], ['gym_cuerpo', gym], ['gym_cuello', gym]]) g.scene.getObjectByName(n).visible = v; $('ropa').textContent = gym ? 'Camiseta' : 'Gimnasio'; };
  let gym = Q.get('ropa') === 'gym'; viste(gym); $('ropa').onclick = () => viste(gym = !gym);
  }
  if (Q.has('v')) actual = Q.get('v'); if (Q.get('sin')) for (const n of Q.get('sin').split(',')) { const o = E.getObjectByName(n); if (o) o.visible = false; }
  mide(); if (Q.has('c')) { const [x, y, z, d, a] = Q.get('c').split(',').map(Number), r = a * Math.PI / 180; ctl.minDistance = .05; ctl.target.set(x, y, z); cam.position.set(x + Math.sin(r) * d, y, z + Math.cos(r) * d); ctl.update(); }  // cámara de taller para revisar de cerca
  addEventListener('resize', mide); $('carga').style.opacity = 0; setTimeout(() => $('carga').remove(), 500);
  R.setAnimationLoop(() => { if (meta) { cam.position.lerp(meta.p, .09); ctl.target.lerp(meta.o, .09); if (cam.position.distanceTo(meta.p) < .002) meta = null; } ctl.update(); R.render(E, cam); globalThis.LISTO = (globalThis.LISTO || 0) + 1; });
}
arranca().catch(e => { $('dice').textContent = 'No se pudo cargar: ' + e.message; console.error(e); });
