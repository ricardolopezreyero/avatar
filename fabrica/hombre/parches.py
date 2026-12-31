"""RLR · Cambios al motor de photohuman para el cuerpo propio de H1 (pies de cinco dedos, uñas con cuerpo, bóxer pintado en la piel, sin camisa sólo con short) — Ricardo López Reyero
Lo usa arma.py: parches(carpeta_motor, carpeta_cuerpo)."""
import os, shutil
_RLR = "Ricardo López Reyero"
CAMBIOS = {
 'src/core/human.js': [
  ('g(r[k]&65535u)-p; q[2*k+1]=g(r[k]>>16)-p;', 'g(uint(yo+(int(r[k]<<16)>>16)))-p; q[2*k+1]=g(uint(yo+(int(r[k])>>16)))-p;'),
  ('void main(){ ivec2 t=ivec2(gl_FragCoord.xy); vec3 p=texelFetch(tPos,t,0).xyz; uvec4 r', 'void main(){ ivec2 t=ivec2(gl_FragCoord.xy); int yo=t.y*512+t.x; vec3 p=texelFetch(tPos,t,0).xyz; uvec4 r'),
  ('r[i] = ((ring[2 * i] + (this._ringBase | 0)) | ((ring[2 * i + 1] + (this._ringBase | 0)) << 16)) >>> 0;', '{ const m = (this._ringBase | 0) - off - (i >> 2); r[i] = ((ring[2 * i] + m & 65535) | (ring[2 * i + 1] + m & 65535) << 16) >>> 0; } /* vecinos contados desde uno mismo: así caben más de 65536 puntos */'),
  ('if (off + g.n > 65536)', 'if (off + g.n > this.capacity)'),
  ('this.drop = shoe ? this.heel.stand(shoe) : 0;', 'this.drop = shoe ? this.heel.stand(shoe) : this.meta.cuerpo?.suelo || 0;')],
 'src/cloth/collider.js': [('uint near(uint i,int k){uint r=texelFetch(tRing,at(i),0)[k>>1];return (k&1)==0?r&65535u:r>>16;}', 'uint near(uint i,int k){uint r=texelFetch(tRing,at(i),0)[k>>1];return uint(int(i)+((k&1)==0?int(r<<16)>>16:int(r)>>16));}')],
 'src/clothes.js': [
  ("label: 'Shorts', slots: ['shell', 'shell']", "label: 'Shorts', slots: ['heavy', 'heavy']"),
  ("id === 'none' && kind === 'shoes' ? null", "id === 'none' && (kind === 'shoes' || kind === 'top' && human.meta.cuerpo && engine.params.clothes.bottom === 'shorts') ? null"),
  ('for (let i = 0; i < hid.length; i++) hid[i] |= g.hidden[i]; }', 'for (let i = 0; i < hid.length; i++) hid[i] |= g.hidden[i]; if (g.def.kind === \'shoes\') hid.fill(1, ...human.meta.cuerpo.pies); }'),
  ('else if (Math.abs(human.template[i * 3]) > .1) for (const j of L) hid[j] = 1; }', 'else if (i < human.meta.cuerpo.unas && Math.abs(human.template[i * 3]) > .1) for (const j of L) hid[j] = 1; }'),
  ('M[r * 3 + k] += F.inv[r][c] * Y[c * 3 + k];', 'M[r * 3 + k] += F.inv[r][c] * Y[c * 3 + k]; for (const k of [0, 2]) { M[9 + k] += M[3 + k] * .02; M[3 + k] = 0; } /* el tenis no se ladea con el tobillo */'),
  (': smooth(.055, .10, y);', ': smooth(.10, .16, y);'),
  ('const L = []; for (let i = nHead; i < nBody; i++) if (T[i * 3 + 1] < .09', 'const L = []; for (let i = nHead; i < 37105; i++) if (T[i * 3 + 1] < .09'),
  ("return !!top && !!(top.def.dress ? at('under') : at('bottom')); };", "return top ? !!(top.def.dress ? at('under') : at('bottom')) : human.meta.cuerpo && at('bottom')?.def === GARMENTS.shorts; };  // sin camisa, sólo con short")],
 'src/people.js': [
  ("else if (c[k] === 'none' || clothed() && engine.clothes) c[k] = wore[k] || d[k]; }", "else if (k === 'top' && c.top === 'none' && c.bottom === 'shorts' && H.meta.cuerpo) continue; /* sin camisa: siempre con short */ else if (c[k] === 'none' || clothed() && engine.clothes) c[k] = wore[k] || d[k]; }"),
  ("ok = ['top', 'bottom'].every(k => w.some(g => g.def?.kind === k && !g.def.cast));", "ok = ['top', 'bottom'].every(k => w.some(g => g.def?.kind === k && !g.def.cast)) || H.meta.cuerpo && c.top === 'none' && w.some(g => g.def?.kind === 'bottom');")],
 'src/materials/skin.js': [
  ('g+ivec2(0,74)', 'g+ivec2(0,${FILAS})'), ('g+ivec2(0,148)', 'g+ivec2(0,${2 * FILAS})'), ('const VS = `layout', 'const FILAS = 95; // renglones por capa en skin_verts.png\nconst VS = `layout'),
  ('uniform sampler2D tInk;', 'uniform sampler2D tPiel;uniform float uPiel;uniform sampler2D tInk;'),
  # el tamaño del cuadro puede cambiar: de cerca llega uno de 4096
  ('max(dot(ux,ux),dot(uy,uy)))+11.)', 'max(dot(ux,ux),dot(uy,uy)))-log2(t.x))'),
  # placas de uña: cada una en su cuadrito de la franja v .484–.5
  ('float palm=smoothstep(.04,.40,B.g)*(1.-nailBy)', 'bool placa=!head&&vUV.x<.13&&vUV.y>.484&&vUV.y<.5;if(placa){B=vec4(.5,0.,0.,1.);nk=int(clamp(vUV.x/.0122-.328,0.,9.)+.5);nq=(vUV-vec2(.004+.0122*(float(nk)+.5),.492))/(.0042*.97);nailR=nailRim(vec2(min(nq.x,1.),nq.y));nailW=.02;nail=1.;nailBy=1.;}\n float palm=smoothstep(.04,.40,B.g)*(1.-nailBy)'),
  ('if(nailBy>0.){vec2 q=vec2(.75+abs(vUV.x-.75),vUV.y);const float s=1e-4;', 'if(placa){hs=vec2(0);cav=0.;}else if(nailBy>0.){vec2 q=vec2(.75+abs(vUV.x-.75),vUV.y);const float s=1e-4;'),
  ('if(uS0.z>0.){float zone', 'if(!head&&!placa&&uPiel>0.)alb*=exp((texture(tPiel,TUV(vUV)).rgb-.5)*2.*uPiel*mix(1.,.8,smoothstep(.14,.2,vRest.y))*smoothstep(.0,.06,rimD)*(1.-nail));\n if(uS0.z>0.){float zone'),
  ('alb*=mix(1.,cavity,.45);alb=clamp(alb,.002,.92);', 'float boxer=0.;if(!head&&!placa&&vUV.y<.484){float w=fwidth(vRest.y)+.0004;boxer=smoothstep(.700,.700+w,vRest.y)*(1.-smoothstep(.945,.945+w,vRest.y));if(boxer>0.){float cinta=smoothstep(.915,.915+w,vRest.y),t=.5+.5*sin(vUV.x*5200.)*sin(vRest.y*5200.);alb=mix(alb,vec3(.022,.023,.026)*(1.+.25*t+.5*cinta),boxer);}} /* bóxer liso: es parte del cuerpo, no se quita */\n alb*=mix(1.,cavity,.45);alb=clamp(alb,.002,.92);'),
  ('rough=mix(rough,.26,nail);', 'rough=mix(rough,.24,nail);rough=mix(rough,.85,boxer);'),
  ("tBody: body, tAlb", "tBody: body, tPiel: piel, uPiel: 1, tAlb"),
  ("const [verts, m1, m2, wrk, body, ...F]", "const [verts, m1, m2, wrk, body, piel, ...F]"),
  ("imageTexture(gl, url + 'body.png', { aniso: 2 }), ", "imageTexture(gl, url + 'body.png', { aniso: 4 }), imageTexture(gl, url + 'piel.webp', { aniso: 4 }), "),
  ("material, look, ink, textures: T,", "material, look, ink, textures: T, async cerca() { if (self._c) return; self._c = 1; const [a, b] = await Promise.all([imageTexture(gl, url + 'body_4k.png', { aniso: 8 }), imageTexture(gl, url + 'piel_4k.webp', { aniso: 8 })]); freeTex(gl, T.tBody); freeTex(gl, T.tPiel); T.tBody = a; T.tPiel = b; }, /* manos, pies y piel finos: sólo si alguien se acerca */")],
}
def parches(M, C):
    for f, L in CAMBIOS.items():
        r = os.path.join(M, f); s = open(r, encoding='utf8').read()
        for v, n in L:
            assert s.count(v) == 1, (f, s.count(v), v[:90]); s = s.replace(v, n)
        open(r, 'w', encoding='utf8').write(s)
    for de, a in (('human.bin', 'human.bin'), ('human.json', 'human.json'), ('skin_verts.png', 'tex/skin_verts.png'), ('skin_body_2048.png', 'tex/skin_body.png'), ('piel_color_2048.webp', 'tex/skin_piel.webp'), ('skin_body_4096.png', 'tex/skin_body_4k.png'), ('piel_color_4096.webp', 'tex/skin_piel_4k.webp')):
        if os.path.exists(os.path.join(C, de)): shutil.copyfile(os.path.join(C, de), os.path.join(M, 'assets', a))
