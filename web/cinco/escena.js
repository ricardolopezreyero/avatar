// RLR · Estudio: luz, piso y cámara — Ricardo López Reyero
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
const _RLR = 'Ricardo López Reyero';

export function monta(lienzo, foto) {
  const R = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true, preserveDrawingBuffer: foto, powerPreference: 'high-performance' });
  R.setPixelRatio(Math.min(devicePixelRatio, 2)); R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = .98; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap;
  const E = new THREE.Scene(), cam = new THREE.PerspectiveCamera(26, 1, .05, 60), ctl = new OrbitControls(cam, lienzo); Object.assign(ctl, { enableDamping: true, dampingFactor: .08, minDistance: .28, maxDistance: 9, zoomSpeed: .8, maxPolarAngle: Math.PI * .53 });
  E.background = new THREE.Color('#d9d7d3'); E.fog = new THREE.Fog('#d9d7d3', 9, 24); E.environment = estudio(R); E.environmentIntensity = .98;
  const luz = (c, i, p) => { const l = new THREE.DirectionalLight(c, i); l.userData.d = new THREE.Vector3(...p); E.add(l, l.target); return l; }, principal = luz('#fff1e2', 1.75, [-2.1, 3.3, 3.6]), relleno = luz('#dfeaff', .9, [3.4, 1.8, 2.6]), contra = luz('#ffffff', 1.7, [2, 2.7, -3.4]);
  principal.castShadow = true; principal.shadow.mapSize.set(2048, 2048); Object.assign(principal.shadow.camera, { left: -1.3, right: 1.3, top: 1.3, bottom: -1.3, near: .5, far: 9 }); principal.shadow.bias = -.0004; principal.shadow.normalBias = .004; principal.shadow.radius = 5;
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'); x.fillStyle = '#e4e2de'; x.fillRect(0, 0, 512, 512); x.strokeStyle = '#cfccc6'; x.lineWidth = 3; x.strokeRect(0, 0, 512, 512); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(60, 60); t.anisotropy = 8; t.colorSpace = THREE.SRGBColorSpace;
  const piso = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshStandardMaterial({ map: t, roughness: .75, envMapIntensity: .55 })); piso.rotation.x = -Math.PI / 2; piso.receiveShadow = true; piso.name = 'piso'; E.add(piso);
  const sigue = p => { for (const l of [principal, relleno, contra]) { l.target.position.set(p.x, .9, p.z); l.position.copy(l.userData.d).add(l.target.position); l.position.y = l.userData.d.y; } }; sigue({ x: 0, z: 0 });
  return { R, E, cam, ctl, sigue, piso, principal };
}

function estudio(R) {
  const s = new THREE.Scene(), caja = (c, i, p, t) => { const m = new THREE.Mesh(new THREE.BoxGeometry(...t), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: THREE.DoubleSide })); m.position.set(...p); m.lookAt(0, 1, 0); s.add(m); };
  s.add(new THREE.Mesh(new THREE.SphereGeometry(10, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: 'varying vec3 p; void main(){ p=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec3 p; void main(){ gl_FragColor=vec4(mix(vec3(.10,.095,.09),vec3(.34,.36,.39),smoothstep(-.6,.9,p.y)),1.); }' })));
  caja('#fff4e8', 9, [-3.6, 3.4, 4], [2.6, 3.2, .05]); caja('#e9f1ff', 2.6, [4.6, 2, 2.6], [2, 3.6, .05]); caja('#ffffff', 6, [2.8, 3.6, -4.2], [1.6, 2.6, .05]); caja('#ffffff', 3, [0, 6, 0], [3, .05, 3]);
  const g = new THREE.PMREMGenerator(R), t = g.fromScene(s, .015).texture; g.dispose(); return t;
}
