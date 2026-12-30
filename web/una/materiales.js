// RLR · Piel, ojos, pelo y tela para el navegador — Ricardo López Reyero
import * as THREE from 'three';
const _RLR = 'Ricardo López Reyero';

/** Cambia trozos del sombreador de Three sin pisar los de otro material. */
export function injerta(m, clave, uniformes, cambios, vert) {
  m.customProgramCacheKey = () => 'rlr-' + clave;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, uniformes); m.userData.u = s.uniforms;
    for (const [a, b] of cambios) { if (!s.fragmentShader.includes(a)) console.warn('no encontré', clave, a); s.fragmentShader = s.fragmentShader.replace(a, b); }
    if (vert) for (const [a, b] of vert) s.vertexShader = s.vertexShader.replace(a, b);
  };
  return m;
}

/** La luz se mete en la piel: el borde de la sombra se ve rojizo y suave, no gris y duro. */
const luzPiel = [`#include <lights_physical_pars_fragment>`, THREE.ShaderChunk.lights_physical_pars_fragment.replace('vec3 irradiance = dotNL * directLight.color;', `
  vec3 irradiance = dotNL * directLight.color; float crudo = dot( geometryNormal, directLight.direction );
  vec3 ancho = uSuave * vec3( .30, .12, .07 ); vec3 envuelta = clamp( ( crudo + ancho ) / ( 1. + ancho ), 0., 1. ); envuelta *= envuelta * ( 3. - 2. * envuelta ) * .35 + .65; vec3 difusa = envuelta * directLight.color;`)
  .replace('reflectedLight.directDiffuse += irradiance *', 'reflectedLight.directDiffuse += difusa *')];

export function piel(t, micro, o = {}) {
  const m = new THREE.MeshPhysicalMaterial({ map: t.c, normalMap: t.n, roughnessMap: t.r, normalScale: new THREE.Vector2(o.n ?? 1, -(o.n ?? 1)), roughness: 1, metalness: 0, specularIntensity: 1, sheen: .18, sheenRoughness: .55, sheenColor: new THREE.Color(1, .82, .74) });
  return injerta(m, 'piel' + (o.k || ''), { tMicro: { value: micro }, uMicro: { value: o.micro ?? .35 }, uRep: { value: o.rep ?? 60 }, uSuave: { value: .6 }, uTono: { value: new THREE.Color(...(o.tono || [1, 1, 1])) }, uSat: { value: o.sat ?? 1 }, uBrillo: { value: o.brillo ?? 0 } }, [
    ['#include <common>', '#include <common>\nuniform sampler2D tMicro; uniform float uMicro, uRep, uSuave, uSat, uBrillo; uniform vec3 uTono;'], luzPiel,
    ['#include <map_fragment>', '#include <map_fragment>\n float gr = dot( diffuseColor.rgb, vec3( .3, .59, .11 ) ); diffuseColor.rgb = mix( vec3( gr ), diffuseColor.rgb, uSat ) * uTono;'],
    ['#include <normal_fragment_maps>', `vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2. - 1.; vec2 mi = texture2D( tMicro, vNormalMapUv * uRep ).xy * 2. - 1.; mapN.xy = ( mapN.xy + mi * uMicro ) * normalScale; normal = normalize( tbn * mapN );`],
    ['#include <roughnessmap_fragment>', `float roughnessFactor = clamp( texture2D( roughnessMap, vRoughnessMapUv ).g + uBrillo, .18, .95 );`],
  ]);
}

/** Ojo: esclera + iris hundido bajo la córnea (se corre con la mirada) + brillo húmedo. */
export function ojo(esclera, iris) {
  const m = new THREE.MeshPhysicalMaterial({ map: esclera, roughness: .06, metalness: 0, clearcoat: 1, clearcoatRoughness: .02, specularIntensity: 1 });
  return injerta(m, 'ojo', { tIris: { value: iris }, uIris: { value: .150 }, uLuzIris: { value: 2.6 }, uBlanco: { value: 1.12 } }, [
    ['#include <common>', '#include <common>\nuniform sampler2D tIris; uniform float uIris, uLuzIris, uBlanco; varying vec3 vMundoT, vMundoB;'],
    ['#include <map_fragment>', `
      vec2 c = vMapUv - .5; float r = length( c );
      vec3 esc = texture2D( map, vMapUv ).rgb * uBlanco; float ge = dot( esc, vec3( .333 ) ); esc = mix( vec3( ge ), esc, .55 );
      vec3 V = normalize( vViewPosition ); vec2 corre = vec2( dot( V, normalize( vMundoT ) ), dot( V, normalize( vMundoB ) ) );
      float hondo = .028 * smoothstep( uIris, 0., r ); vec2 q = ( c - corre * hondo ) / uIris; float ri = length( q );
      vec3 ir = texture2D( tIris, q * .455 + .5 ).rgb * uLuzIris; ir *= mix( 1., .22, smoothstep( .78, 1.0, ri ) );
      float borde = smoothstep( uIris * 1.07, uIris * .90, r ); diffuseColor.rgb = mix( esc, ir, borde );`],
  ], [['#include <common>', '#include <common>\nvarying vec3 vMundoT, vMundoB; attribute vec4 tangent;'], ['#include <begin_vertex>', `#include <begin_vertex>\n vMundoT = normalMatrix * tangent.xyz; vMundoB = normalMatrix * cross( normal, tangent.xyz ) * tangent.w;`]]);
}

/** Pelo en tarjetas: cada mechón con su tono, raíz más oscura y dos brillos a lo largo de la hebra. */
export function pelo(atlas, o = {}) {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .75, metalness: 0, envMapIntensity: .8, side: THREE.DoubleSide, alphaTest: .001 });
  if (o.orilla) { m.transparent = true; m.depthWrite = false; }
  return injerta(m, 'pelo' + (o.k || ''), { tPelo: { value: atlas }, uRaiz: { value: new THREE.Color(...(o.raiz || [.115, .064, .036])) }, uPunta: { value: new THREE.Color(...(o.punta || [.50, .335, .195])) }, uVar: { value: o.vari ?? .85 }, uBr: { value: o.br ?? 1 }, uCorte: { value: o.corte ?? .42 } }, [
    ['#include <common>', '#include <common>\nuniform sampler2D tPelo; uniform vec3 uRaiz, uPunta; uniform float uVar, uBr, uCorte; varying vec2 vU; varying vec3 vHebra;'],
    ['#include <map_fragment>', `vec4 at = texture2D( tPelo, vU ); float raiz = smoothstep( 0., .55, at.g ); float sem = at.b;
      diffuseColor.rgb = mix( uRaiz, uPunta, raiz ) * ( 1. + ( sem - .5 ) * uVar );
      diffuseColor.a = at.r;`],
    ['#include <alphatest_fragment>', o.orilla ? 'if ( diffuseColor.a < .04 || diffuseColor.a >= uCorte ) discard; diffuseColor.a = min( 1., diffuseColor.a / uCorte );' : 'if ( diffuseColor.a < uCorte ) discard; diffuseColor.a = 1.;'],
    ['#include <lights_physical_pars_fragment>', THREE.ShaderChunk.lights_physical_pars_fragment.replace('reflectedLight.directSpecular +=', `
      vec3 T = normalize( vHebra ); vec3 H = normalize( directLight.direction + geometryViewDir ); float corrido = ( hSem - .5 ) * .22;
      vec3 T1 = normalize( T + geometryNormal * ( corrido - .10 ) ), T2 = normalize( T + geometryNormal * ( corrido + .16 ) );
      float s1 = pow( sqrt( max( 0., 1. - pow2( dot( T1, H ) ) ) ), 170. ), s2 = pow( sqrt( max( 0., 1. - pow2( dot( T2, H ) ) ) ), 38. ); float paso = smoothstep( -.25, .45, dot( geometryNormal, directLight.direction ) );
      reflectedLight.directDiffuse += directLight.color * paso * uBr * ( s1 * .022 + s2 * .42 * material.diffuseColor );
      reflectedLight.directSpecular += .0 *`).replace('vec3 irradiance = dotNL * directLight.color;', 'dotNL = saturate( ( dot( geometryNormal, directLight.direction ) + .35 ) / 1.35 ); vec3 irradiance = dotNL * directLight.color;').replace('float dotNL = saturate( dot( geometryNormal, directLight.direction ) );', 'float dotNL = 0.; ')],
    ['void main() {', 'float hSem = .5;\nvoid main() {\n hSem = texture2D( tPelo, vU ).b;'],
  ], [['#include <common>', '#include <common>\nvarying vec2 vU; varying vec3 vHebra; attribute vec4 tangent;'], ['#include <begin_vertex>', '#include <begin_vertex>\n vU = uv; vHebra = normalMatrix * cross( normal, tangent.xyz );']]);
}

export function pestanas(cob) {
  const m = new THREE.MeshStandardMaterial({ color: 0x0d0806, roughness: .6, side: THREE.DoubleSide, transparent: true, depthWrite: false });
  return injerta(m, 'pest', { tC: { value: cob } }, [['#include <common>', '#include <common>\nuniform sampler2D tC; varying vec2 vU;'], ['#include <map_fragment>', 'diffuseColor.a = .92 * smoothstep( .05, .5, texture2D( tC, vU ).r );']], [['#include <common>', '#include <common>\nvarying vec2 vU;'], ['#include <begin_vertex>', '#include <begin_vertex>\n vU = uv;']]);
}

export function tela(n, ao, fino, color, o = {}) {
  const m = new THREE.MeshPhysicalMaterial({ color, normalMap: n, aoMap: ao, aoMapIntensity: 1, normalScale: new THREE.Vector2(o.n ?? 1, -(o.n ?? 1)), roughness: .88, sheen: .35, sheenRoughness: .6, sheenColor: new THREE.Color(color).lerp(new THREE.Color(1, 1, 1), .4), side: THREE.DoubleSide });
  return injerta(m, 'tela' + (o.k || ''), { tFino: { value: fino }, uFino: { value: o.fino ?? .5 }, uRep: { value: o.rep ?? 70 } }, [
    ['#include <common>', '#include <common>\nuniform sampler2D tFino; uniform float uFino, uRep;'],
    ['#include <normal_fragment_maps>', `vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2. - 1.; mapN.xy = ( mapN.xy + ( texture2D( tFino, vNormalMapUv * uRep ).xy * 2. - 1. ) * uFino ) * normalScale; normal = normalize( tbn * mapN );`]]);
}

/** Sombra del pelo: sólo donde hay hebras. */
export function sombraPelo(atlas) {
  const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, alphaMap: atlas, alphaTest: .8, side: THREE.DoubleSide });
  m.customProgramCacheKey = () => 'rlr-sombrapelo'; m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <alphamap_fragment>', '#ifdef USE_ALPHAMAP\n diffuseColor.a *= texture2D( alphaMap, vAlphaMapUv ).r;\n#endif'); }; return m;
}

/** Sombra suave del párpado sobre el ojo: quita la mirada de susto. */
export function sombraOjo() {
  const m = new THREE.MeshBasicMaterial({ color: 0x2a120c, transparent: true, depthWrite: false });
  return injerta(m, 'sombraojo', {}, [['#include <common>', '#include <common>\nvarying vec2 vU;'], ['#include <map_fragment>', 'float la = min( vU.x, 1. - vU.x ); diffuseColor.a = 1. - ( 1. - .72 * ( 1. - smoothstep( .02, .42, vU.y ) ) ) * ( 1. - .35 * ( 1. - smoothstep( 0., .16, 1. - vU.y ) ) ) * ( 1. - .55 * ( 1. - smoothstep( 0., .22, la ) ) );']], [['#include <common>', '#include <common>\nvarying vec2 vU;'], ['#include <begin_vertex>', '#include <begin_vertex>\n vU = uv;']]);
}
