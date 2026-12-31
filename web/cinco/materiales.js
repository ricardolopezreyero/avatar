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
  return injerta(m, 'piel' + (o.k || '') + (o.foto ? 'f' : ''), { tMicro: { value: micro }, uMicro: { value: o.micro ?? .35 }, uRep: { value: o.rep ?? 60 }, uSuave: { value: .6 }, uTono: { value: new THREE.Color(...(o.tono || [1, 1, 1])) }, uSat: { value: o.sat ?? 1 }, uBrillo: { value: o.brillo ?? 0 }, uEscote: { value: o.escote || new THREE.Vector2(9, 9) }, uPielBase: { value: new THREE.Color(o.base || '#b78b71') }, ...(o.foto && { tFoto: { value: o.foto }, uFoto: { value: new THREE.Vector4(...(o.mezcla || [1.475, 1.525, .25, .6])) }, uFotoTono: { value: new THREE.Color().setRGB(...(o.fotoTono || [1, 1, 1])) }, uRaya: { value: o.raya || 1 }, uCuero: { value: new THREE.Vector3(...(o.cuero || [.125, .082, .060])) }, uAlto: { value: o.alto || 0 } }) }, [
    ['#include <common>', '#include <common>\nuniform sampler2D tMicro; uniform float uMicro, uRep, uSuave, uSat, uBrillo; uniform vec3 uTono, uPielBase; uniform vec2 uEscote; varying vec3 vCuerpo; varying float vCuero;'], luzPiel,
    ['#include <map_fragment>', '#include <map_fragment>\n float esc = smoothstep( -.004, .004, vCuerpo.y - ( vCuerpo.z > .0 ? uEscote.x : uEscote.y ) ) * step( vCuerpo.y, 1.49 ); diffuseColor.rgb = mix( diffuseColor.rgb, uPielBase, esc * max( smoothstep( -.22, -.13, diffuseColor.b - diffuseColor.r * .92 ), smoothstep( .30, .18, diffuseColor.r ) ) );\n float gr = dot( diffuseColor.rgb, vec3( .3, .59, .11 ) ); diffuseColor.rgb = mix( vec3( gr ), diffuseColor.rgb, uSat ) * uTono;'],
    ['#include <normal_fragment_maps>', `vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2. - 1.; vec2 mi = texture2D( tMicro, vNormalMapUv * uRep ).xy * 2. - 1.; mapN.xy = ( mapN.xy + mi * uMicro ) * normalScale; normal = normalize( tbn * mapN );`],
    ['#include <roughnessmap_fragment>', `float roughnessFactor = clamp( texture2D( roughnessMap, vRoughnessMapUv ).g + uBrillo, .18, .95 );`],
    // piel fotografiada en Unreal: ya trae su luz; aquí sólo se le suma un poco del relieve de esta escena y se funde con el cuello
    ...(o.foto ? [['uniform sampler2D tMicro;', 'uniform sampler2D tFoto; uniform vec4 uFoto; uniform vec3 uFotoTono, uCuero; uniform float uRaya, uAlto; uniform sampler2D tMicro;'], ['#include <colorspace_fragment>', `#include <colorspace_fragment>
 vec3 fot = texture2D( tFoto, vMapUv ).rgb * uFotoTono; fot *= mix( 1., clamp( dot( gl_FragColor.rgb, vec3( .3, .59, .11 ) ) / uFoto.w, .55, 1.25 ), uFoto.z ); gl_FragColor.rgb = mix( gl_FragColor.rgb, fot, smoothstep( uFoto.x, uFoto.y, vCuerpo.y ) );
 float ra = abs( vCuerpo.x * uRaya - .010 - .015 * ( .02 - clamp( vCuerpo.z, -.05, .09 ) ) ), linea = smoothstep( .0026, .0006, ra ) * step( 1.66, vCuerpo.y ) * step( -.05, vCuerpo.z ); gl_FragColor.rgb = mix( gl_FragColor.rgb, uCuero + .03 * gl_FragColor.rgb, max( smoothstep( .35, 1., vCuero ), smoothstep( 1.703, 1.722, vCuerpo.y - uAlto ) ) * ( 1. - .5 * linea ) );`]] : []),
  ], [['#include <common>', '#include <common>\nvarying vec3 vCuerpo; varying float vCuero; attribute float cuero;'], ['#include <begin_vertex>', '#include <begin_vertex>\n vCuerpo = position; vCuero = cuero;']]);
}

/** Ojo: esclera + iris hundido bajo la córnea (se corre con la mirada) + brillo húmedo. */
export function ojo(esclera, iris, o = {}) {
  const m = new THREE.MeshPhysicalMaterial({ map: esclera, roughness: .06, metalness: 0, clearcoat: 1, clearcoatRoughness: .02, specularIntensity: 1 });
  return injerta(m, 'ojo', { tIris: { value: iris }, uIris: { value: o.iris ?? .150 }, uLuzIris: { value: o.luz ?? 2.6 }, uBlanco: { value: o.blanco ?? 1.12 }, uTinte: { value: new THREE.Color(...(o.tinte || [1, 1, 1])) } }, [
    ['#include <common>', '#include <common>\nuniform sampler2D tIris; uniform float uIris, uLuzIris, uBlanco; uniform vec3 uTinte; varying vec3 vMundoT, vMundoB;'],
    ['#include <map_fragment>', `
      vec2 c = vMapUv - .5; float r = length( c );
      vec3 esc = texture2D( map, vMapUv ).rgb * uBlanco; float ge = dot( esc, vec3( .333 ) ); esc = mix( vec3( ge ), esc, .55 );
      vec3 V = normalize( vViewPosition ); vec2 corre = vec2( dot( V, normalize( vMundoT ) ), dot( V, normalize( vMundoB ) ) );
      float hondo = .028 * smoothstep( uIris, 0., r ); vec2 q = ( c - corre * hondo ) / uIris; float ri = length( q );
      vec3 ir = texture2D( tIris, q * .455 + .5 ).rgb * uLuzIris * uTinte; ir *= mix( 1., .22, smoothstep( .78, 1.0, ri ) );
      float borde = smoothstep( uIris * 1.07, uIris * .90, r ); diffuseColor.rgb = mix( esc, ir, borde );`],
  ], [['#include <common>', '#include <common>\nvarying vec3 vMundoT, vMundoB; attribute vec4 tangent;'], ['#include <begin_vertex>', `#include <begin_vertex>\n vec3 ta = tangent.xyz, no = normal;
#ifdef USE_SKINNING
 ta = ( skinMatrix * vec4( ta, 0. ) ).xyz; no = ( skinMatrix * vec4( no, 0. ) ).xyz;
#endif
 vMundoT = normalMatrix * ta; vMundoB = normalMatrix * cross( no, ta ) * tangent.w;`]]);
}

/** Pelo en tarjetas: cada mechón con su tono, raíz más oscura y dos brillos a lo largo de la hebra. */
export function pelo(atlas, o = {}) {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .8, metalness: 0, envMapIntensity: .5, side: THREE.DoubleSide, alphaTest: .001 });
  if (o.orilla) { m.transparent = true; m.depthWrite = false; }
  return injerta(m, 'pelo' + (o.k || ''), { tPelo: { value: atlas }, uRaiz: { value: new THREE.Color(...(o.raiz || [.115, .064, .036])) }, uPunta: { value: new THREE.Color(...(o.punta || [.50, .335, .195])) }, uVar: { value: o.vari ?? .85 }, uBr: { value: o.br ?? 1 }, uCorte: { value: o.corte ?? .42 } }, [
    ['#include <common>', '#include <common>\nuniform sampler2D tPelo; uniform vec3 uRaiz, uPunta; uniform float uVar, uBr, uCorte; varying vec2 vU; varying vec3 vHebra;'],
    ['#include <map_fragment>', `vec4 at = texture2D( tPelo, vU ); float raiz = smoothstep( 0., .55, at.g ); float sem = at.b;
      diffuseColor.rgb = mix( uRaiz, uPunta, raiz ) * ( 1. + ( sem - .5 ) * uVar );
      diffuseColor.a = at.r;`],
    ['#include <alphatest_fragment>', o.orilla ? 'if ( diffuseColor.a < .04 || diffuseColor.a >= uCorte ) discard; diffuseColor.a = min( 1., diffuseColor.a / uCorte );' : 'if ( diffuseColor.a < uCorte ) discard; diffuseColor.a = 1.;'],
    ['#include <lights_physical_pars_fragment>', THREE.ShaderChunk.lights_physical_pars_fragment.replace('reflectedLight.directSpecular +=', `
      vec3 T = normalize( vHebra + vec3( 0., 1e-4, 0. ) ); vec3 H = normalize( directLight.direction + geometryViewDir ); float corrido = ( hSem - .5 ) * .22;
      vec3 T1 = normalize( T + geometryNormal * ( corrido - .10 ) ), T2 = normalize( T + geometryNormal * ( corrido + .16 ) );
      float s1 = pow( sqrt( max( 0., 1. - pow2( dot( T1, H ) ) ) ), 170. ), s2 = pow( sqrt( max( 0., 1. - pow2( dot( T2, H ) ) ) ), 38. ); float paso = smoothstep( -.25, .45, dot( geometryNormal, directLight.direction ) );
      reflectedLight.directDiffuse += directLight.color * paso * uBr * ( s1 * vec3( .017, .012, .008 ) + s2 * .42 * material.diffuseColor );
      reflectedLight.directSpecular += .0 *`).replace('vec3 irradiance = dotNL * directLight.color;', 'dotNL = saturate( ( dot( geometryNormal, directLight.direction ) + .35 ) / 1.35 ); vec3 irradiance = dotNL * directLight.color;').replace('float dotNL = saturate( dot( geometryNormal, directLight.direction ) );', 'float dotNL = 0.; ')],
    ['#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n material.specularF90 = .12;'],
    ['#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n if ( ! ( dot( normal, normal ) > .5 ) ) normal = normalize( vViewPosition );'],
    ['#include <opaque_fragment>', 'if ( ! ( dot( outgoingLight, outgoingLight ) < 3. ) ) outgoingLight = diffuseColor.rgb;\n#include <opaque_fragment>'],
    ['void main() {', 'float hSem = .5;\nvoid main() {\n hSem = texture2D( tPelo, vU ).b;'],
  ], [['#include <common>', '#include <common>\nvarying vec2 vU; varying vec3 vHebra; attribute vec4 tangent;'], ['#include <begin_vertex>', '#include <begin_vertex>\n vU = uv; vHebra = normalMatrix * cross( normal, tangent.xyz ); if ( dot( vHebra, vHebra ) < 1e-6 ) vHebra = normalMatrix * vec3( 0., 1., 0. );']]);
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

/** Tela del ropero: trama fina, dobladillo cosido y, si se pide, flores estampadas. Se calcula sobre el cuerpo, sin mapa propio. */
export function tejido(trama, o = {}) {
  const m = new THREE.MeshPhysicalMaterial({ color: o.color || '#24324c', roughness: o.aspero ?? .85, sheen: o.brillo ?? .3, sheenRoughness: .5, sheenColor: new THREE.Color(o.color || '#24324c').lerp(new THREE.Color(1, 1, 1), .45), side: THREE.DoubleSide });
  return injerta(m, 'tejido' + (o.flores ? 'f' : ''), { tTrama: { value: trama }, uTrama: { value: o.trama ?? .35 }, uRepT: { value: o.rep ?? 45 }, uArruga: { value: o.arruga ?? .25 }, uCostura: { value: o.costura ?? .8 }, uFlor: { value: new THREE.Color(o.flores || '#000') } }, [
    ['#include <common>', `#include <common>
      uniform sampler2D tTrama; uniform float uTrama, uRepT, uArruga, uCostura; uniform vec3 uFlor; varying vec3 vP; varying vec3 vNo; varying float vOrilla;
      vec2 az( vec2 p ){ return fract( sin( vec2( dot( p, vec2( 127.1, 311.7 ) ), dot( p, vec2( 269.5, 183.3 ) ) ) ) * 43758.5453 ); }
      vec2 plano(){ return abs( vNo.z ) > abs( vNo.x ) ? vP.xy : vP.zy + 3.7; }
      float ramo( vec2 p ){ float s = 0.; vec2 c = floor( p ); for ( int i = -1; i < 2; i ++ ) for ( int j = -1; j < 2; j ++ ) { vec2 q = c + vec2( i, j ), h = az( q ), d = p - q - .25 - .5 * h; float a = atan( d.y, d.x ) + h.x * 6.28, r = length( d ), pet = .22 + .07 * cos( a * 5. ); float f = smoothstep( pet, pet - .05, r ) * ( 1. - smoothstep( .06, .03, r ) * .9 );
        vec2 e = d - vec2( cos( h.y * 6.28 ), sin( h.y * 6.28 ) ) * .36; float w = h.x * 6.28; e = mat2( cos( w ), -sin( w ), sin( w ), cos( w ) ) * e; f = max( f, .8 * smoothstep( .02, 0., length( e * vec2( 1., 2.6 ) ) - .11 ) ); s = max( s, f ); } return s; }
      float arr( vec3 p ){ return sin( p.y * 46. + sin( p.x * 21. ) * 2.2 + p.z * 17. ) * sin( p.x * 13. + p.y * 9. + 1.3 ) + .5 * sin( p.y * 83. + p.x * 37. ); }`],
    ['#include <map_fragment>', (o.flores ? 'diffuseColor.rgb = mix( diffuseColor.rgb, uFlor, ramo( plano() * 26. ) );' : '') + ' float pt = smoothstep( .0012, .0002, abs( vOrilla - .009 ) ); diffuseColor.rgb *= 1. - .28 * uCostura * pt;'],
    ['#include <normal_fragment_maps>', `vec2 tr = texture2D( tTrama, plano() * uRepT ).xy * 2. - 1.; float e0 = .0015; vec3 gA = vec3( arr( vP + vec3( e0, 0., 0. ) ), arr( vP + vec3( 0., e0, 0. ) ), arr( vP + vec3( 0., 0., e0 ) ) ) - arr( vP );
      normal = normalize( normal + ( viewMatrix * vec4( gA * uArruga * -.45 + vec3( tr.x, tr.y, tr.x ) * uTrama * .35, 0. ) ).xyz );
      vec3 nG = normalize( cross( dFdx( vViewPosition ), dFdy( vViewPosition ) ) ); normal = normalize( mix( normal, nG, smoothstep( .92, .55, dot( normal, nG ) ) ) );  // donde la tela se estira, manda su forma real`],
  ], [['#include <common>', '#include <common>\nvarying vec3 vP; varying vec3 vNo; varying float vOrilla;'], ['#include <begin_vertex>', '#include <begin_vertex>\n vP = position; vNo = normal; vOrilla = uv.x;']]);
}
