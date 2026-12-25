/**
 * A written note that turns into smoke. Two things happen and they are the same matter:
 *  - the glyph itself (its exact shape, drawn once into a small texture) is eaten away by an uneven front while it melts;
 *  - exactly what the glyph loses in each frame is handed over, on the very spot, to a fluid simulation that carries it off.
 * Units: CSS pixels and seconds, y upwards inside the shaders.
 */
const VERT = `#version 300 es
in vec2 a;void main(){gl_Position=vec4(a,0.,1.);}`
const QUAD = `#version 300 es
in vec2 a;uniform vec4 box;uniform vec2 R;out vec2 l;void main(){vec2 k=a*.5+.5;l=k*box.zw;gl_Position=vec4((box.xy+l)/R*2.-1.,0.,1.);}`
const NOISE = `
vec3 h3(vec3 p){p=vec3(dot(p,vec3(127.1,311.7,74.7)),dot(p,vec3(269.5,183.3,246.1)),dot(p,vec3(113.5,271.9,124.6)));return -1.+2.*fract(sin(p)*43758.5453);}
float sn(vec3 p){vec3 i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.);
 return mix(mix(mix(dot(h3(i),f),dot(h3(i+vec3(1,0,0)),f-vec3(1,0,0)),u.x),mix(dot(h3(i+vec3(0,1,0)),f-vec3(0,1,0)),dot(h3(i+vec3(1,1,0)),f-vec3(1,1,0)),u.x),u.y),
  mix(mix(dot(h3(i+vec3(0,0,1)),f-vec3(0,0,1)),dot(h3(i+vec3(1,0,1)),f-vec3(1,0,1)),u.x),mix(dot(h3(i+vec3(0,1,1)),f-vec3(0,1,1)),dot(h3(i+vec3(1,1,1)),f-vec3(1,1,1)),u.x),u.y),u.z);}
vec2 curl(vec3 p){float e=.08;float a=sn(p+vec3(0,e,0)),b=sn(p-vec3(0,e,0)),c=sn(p+vec3(e,0,0)),d=sn(p-vec3(e,0,0));return vec2(a-b,d-c)/(2.*e);}`
const HEAD = `#version 300 es
precision highp float;precision highp sampler2D;out vec4 o;`
// How much of the glyph is left at one point: the front comes in through the edges and through the holes of a noise
const SOLID = `uniform sampler2D G;uniform vec2 gs;uniform float seed,ang;
float left(vec2 l,float p,float f,out float hot){
 vec2 w=curl(vec3(l/11.,seed+p*.9))*5.*p*p+curl(vec3(l/5.5,seed*2.+p*1.2))*.8*p*p+vec2(-2.,10.)*p*p*p;
 float g=texture(G,(l-w)/gs).r;
 float m=.5+.62*sn(vec3(l/6.5,seed))+.30*sn(vec3(l/2.6,seed+4.));vec2 c=(l-gs*.5)/length(gs);m=clamp(m*.72+.14+.55*dot(c,vec2(cos(ang),sin(ang))),.02,.98);
 float t=f*1.12-.06;float s=smoothstep(t-.035,t+.035,m);hot=g*s*(1.-smoothstep(t+.01,t+.09,m))*smoothstep(0.,.06,p);return g*s*(1.-.35*p*p);}`
const FR = {
 advect: HEAD + `uniform sampler2D V;uniform vec2 R,shift;uniform float dt;void main(){vec2 c=1./vec2(textureSize(V,0)),u=gl_FragCoord.xy*c;vec2 v=texture(V,u).xy;v=texture(V,u-dt*v/R-shift/R).xy;o=vec4(v*exp(-dt*1.5),0,1);}`,
 force: HEAD + NOISE + `uniform sampler2D V,D;uniform vec2 R;uniform float dt,T,gust;uniform vec4 P[6];void main(){vec2 c=1./vec2(textureSize(V,0)),u=gl_FragCoord.xy*c,p=u*R;vec2 v=texture(V,u).xy;
 float d=0.;for(int i=0;i<9;i++)d+=min(1.5,texture(D,u+(vec2(i%3,i/3)-1.)*c*.6).r)/9.;
 float a=texture(V,u+vec2(c.x,0)).y-texture(V,u-vec2(c.x,0)).y-texture(V,u+vec2(0,c.y)).x+texture(V,u-vec2(0,c.y)).x;
 #define W(q) abs(texture(V,q+vec2(c.x,0)).y-texture(V,q-vec2(c.x,0)).y-texture(V,q+vec2(0,c.y)).x+texture(V,q-vec2(0,c.y)).x)
 vec2 n=vec2(W(u+vec2(c.x,0))-W(u-vec2(c.x,0)),W(u+vec2(0,c.y))-W(u-vec2(0,c.y)));n/=length(n)+1e-3;v+=dt*9.*vec2(n.y,-n.x)*a;
 float k=d/(d+.12);v+=dt*k*(vec2(-30.,235.)+(150.+260.*gust)*curl(vec3(p/60.,T*.35))+70.*curl(vec3(p/27.,T*.6+9.)));
 for(int i=0;i<6;i++){vec2 q=(p-P[i].xy)/16.;v+=P[i].zw*exp(-dot(q,q))*dt;vec2 e=p-P[i].xy;float m=length(e)+.01;v+=e/m*P[i].w*3.2*exp(-(m-34.)*(m-34.)/420.)*dt;}
 o=vec4(clamp(v,-260.,260.),0,1);}`,
 div: HEAD + `uniform sampler2D V;void main(){vec2 c=1./vec2(textureSize(V,0)),u=gl_FragCoord.xy*c;o=vec4(.5*(texture(V,u+vec2(c.x,0)).x-texture(V,u-vec2(c.x,0)).x+texture(V,u+vec2(0,c.y)).y-texture(V,u-vec2(0,c.y)).y));}`,
 jacobi: HEAD + `uniform sampler2D Q,B;void main(){vec2 c=1./vec2(textureSize(Q,0)),u=gl_FragCoord.xy*c;o=vec4((texture(Q,u+vec2(c.x,0)).r+texture(Q,u-vec2(c.x,0)).r+texture(Q,u+vec2(0,c.y)).r+texture(Q,u-vec2(0,c.y)).r-texture(B,u).r)*.25);}`,
 project: HEAD + `uniform sampler2D V,Q;void main(){vec2 c=1./vec2(textureSize(V,0)),u=gl_FragCoord.xy*c;o=vec4(texture(V,u).xy-.5*vec2(texture(Q,u+vec2(c.x,0)).r-texture(Q,u-vec2(c.x,0)).r,texture(Q,u+vec2(0,c.y)).r-texture(Q,u-vec2(0,c.y)).r),0,1);}`,
 wind: HEAD + NOISE + `uniform vec2 R,grid;uniform float T;void main(){vec2 p=gl_FragCoord.xy/grid*R;o=vec4(curl(vec3(p/22.,T*.5)),curl(vec3(p/10.,T*.8+3.)));}`,
 // r density, g heat. The fine curls are not simulated: they are added here, where the resolution is that of the screen
 carry: HEAD + `uniform sampler2D D,V,N;uniform vec2 R,shift;uniform float dt;
 vec4 cr(vec2 u){vec2 s=vec2(textureSize(D,0)),p=u*s,c=floor(p-.5)+.5,f=p-c,w0=f*(-.5+f*(1.-.5*f)),w1=1.+f*f*(-2.5+1.5*f),w2=f*(.5+f*(2.-1.5*f)),w3=f*f*(-.5+.5*f),w=w1+w2,a=(c-1.)/s,b=(c+w2/w)/s,e=(c+2.)/s;
  return texture(D,vec2(b.x,a.y))*w.x*w0.y+texture(D,vec2(a.x,b.y))*w0.x*w.y+texture(D,b)*w.x*w.y+texture(D,vec2(e.x,b.y))*w3.x*w.y+texture(D,vec2(b.x,e.y))*w.x*w3.y;}
 void main(){vec2 u=gl_FragCoord.xy/vec2(textureSize(D,0)),p=u*R;vec4 h=texture(D,u);float old=1.-clamp(h.g/max(h.r,.02),0.,1.);
 vec4 n=texture(N,u);vec2 f=(7.+13.*old)*n.xy+(3.+2.*old)*n.zw;vec2 v=texture(V,u).xy+f;
 vec2 b=u-dt*v/R-shift/R,e=(.6+1.5*old)/R;vec4 d=max(vec4(0),cr(b));d=mix(d,(texture(D,b+vec2(e.x,e.y))+texture(D,b-vec2(e.x,e.y))+texture(D,b+vec2(e.x,-e.y))+texture(D,b+vec2(-e.x,e.y)))*.25,min(.9,dt*(1.+9.*old)));float k=exp(-dt*(.26+.55*old));o=vec4(max(0.,d.r*k-dt*.010),d.g*exp(-dt*1.9),0,1);}`,
 emit: HEAD + NOISE + SOLID + `in vec2 l;uniform float p0,p1,gain;void main(){float h;float d=max(0.,left(l,p1,p0,h)-left(l,p1,p1,h))*gain;o=vec4(d,d,0,0);}`,
 smoke: HEAD + `uniform sampler2D D;uniform vec2 R;uniform float night;uniform vec3 C;void main(){vec2 s=vec2(textureSize(D,0)),u=gl_FragCoord.xy/s,c=1.6/s;vec4 h=texture(D,u);float d=h.r,age=1.-clamp(h.g/max(d,.02),0.,1.);
 vec2 g=vec2(texture(D,u+vec2(c.x,0)).r-texture(D,u-vec2(c.x,0)).r,texture(D,u+vec2(0,c.y)).r-texture(D,u-vec2(0,c.y)).r);float lit=clamp(dot(g,normalize(vec2(.6,-.8)))*1.5/(d+.25),-1.,1.);
 float thick=1.-exp(-d*2.1);
 if(night<.5){float sh=0.;for(int i=0;i<7;i++){float n=float(i)*2.4;sh+=texture(D,u+(vec2(-6.,10.)+5.5*sqrt(float(i)/6.)*vec2(cos(n),sin(n)))/R).r/7.;}sh=(1.-exp(-sh*1.2))*.13;
  vec3 ink=mix(vec3(.38,.40,.44),vec3(.105,.085,.075),smoothstep(.12,.85,thick));ink+=lit*vec3(.17,.165,.15)*(.4+thick);float a=thick*.93;
  o=vec4(clamp(ink,0.,1.)*a,a);o+=vec4(vec3(.20,.12,.06)*sh,sh)*(1.-o.a);}
 else{vec3 cold=vec3(.62,.72,.86),k=mix(C*1.15,cold,smoothstep(.15,.95,age))*(.62+.55*lit+.25*thick);float a=thick*.78;o=vec4(max(vec3(0),k)*a+C*vec3(1.,.72,.42)*h.g*.30,a*.8);}}`,
 glyph: HEAD + NOISE + SOLID + `in vec2 l;uniform float p1,night,flash;uniform vec3 ink,C;void main(){float h;float s=left(l,p1,p1,h);vec3 ember=night>.5?mix(C,vec3(1.,.93,.78),.35)*1.5:vec3(.62,.20,.06);vec3 c=mix(ink,ember,h*(night>.5?1.:.85));c=mix(c,night>.5?vec3(1.,.97,.88):vec3(.93,.36,.03),min(1.,flash*1.3));o=vec4(c*s,s);}`,
 // The instant of the attack: a flare on the note, and the staff plucked like five strings (below)
 attack: HEAD + `in vec2 l;uniform vec2 gs;uniform float age,force,night;uniform vec3 C;void main(){float d=length(l-gs*.5),f=exp(-age*8.5)*force*(1.-smoothstep(gs.x*.36,gs.x*.5,d)),h=f*(.42*exp(-d*d/150.)+.13*exp(-d*d/800.));
 if(night>.5)o=vec4(C*h*1.25+vec3(1.,.96,.86)*f*.35*exp(-d*d/90.),0.);else{float a=min(.9,h);o=vec4(vec3(.98,.62,.12)*a,a);}}`,
 strings: HEAD + `in vec2 l;uniform float Y[5],th,night,k;uniform vec4 H[6];uniform vec3 ink,C;void main(){float a=0.,hot=0.,glow=0.;
 for(int i=0;i<5;i++){float y=0.,g=0.;for(int j=0;j<6;j++){float t=H[j].z;if(t<0.||t>1.1)continue;float dx=l.x-H[j].x,x=abs(dx),near=exp(-abs(Y[i]-H[j].y)/20.)*.8+.2,far=exp(-x/(dx>0.?95.:210.)),A=H[j].w*near*far;
   float c=620.*t,run=exp(-pow((x-c)/30.,2.))*exp(-t*2.6),stay=exp(-x*x/2600.)*exp(-t*6.5);
   y+=A*(5.2*run*sin((x-c)*.13+1.57)+4.4*stay*cos(t*88.+float(i)*.5));g+=A*(1.1*run+.9*stay);}
  float d=abs(l.y-Y[i]-y),e=clamp((th*.5-d)*k+.5,0.,1.),b=exp(-d*d/7.)*min(1.,g);a=max(a,e);hot=max(hot,min(1.,g*g*2.6));glow=max(glow,b);}
 vec3 w=night>.5?mix(C,vec3(1.),.25)*1.2:vec3(.90,.36,.03);o=vec4(mix(ink,w,hot)*a,a);if(night>.5)o.rgb+=w*glow*.55;else o+=vec4(vec3(.98,.55,.10),1.)*glow*.42*(1.-a);}`,
}

export class Smoke {
  static make(cv) { try { const g = cv.getContext('webgl2', { alpha: true, antialias: false, depth: false, premultipliedAlpha: true }); return g && (g.getExtension('EXT_color_buffer_half_float') || g.getExtension('EXT_color_buffer_float')) ? new Smoke(cv, g) : null } catch (e) { console.warn(e); return null } }
  constructor(cv, g) {
    this.cv = cv; this.g = g; g.getExtension('EXT_color_buffer_float'); g.getExtension('OES_texture_float_linear')
    this.P = {}; for (const [n, f] of Object.entries(FR)) this.P[n] = this.program(['emit', 'glyph', 'attack', 'strings'].includes(n) ? QUAD : VERT, f, n)
    const b = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, b); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); this.tri = b
    const q = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, q); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), g.STATIC_DRAW); this.quad = q
    g.enableVertexAttribArray(0); this.notes = []; this.hits = []; this.staffs = []; this.free = []; this.time = 0; this.dy = 0; this.gust = 0; this.night = false; this.color = [1, .8, .5]; this.ink = [.114, .094, .082]; this.pad = 26; this.quality = 1
    this.pen = document.createElement('canvas'); this.px = this.pen.getContext('2d', { willReadFrequently: true })
  }
  program(vs, fs, n) {
    const g = this.g, p = g.createProgram(); for (const [t, s] of [[g.VERTEX_SHADER, vs], [g.FRAGMENT_SHADER, fs]]) { const o = g.createShader(t); g.shaderSource(o, s); g.compileShader(o); if (!g.getShaderParameter(o, g.COMPILE_STATUS)) throw new Error(n + ': ' + g.getShaderInfoLog(o)); g.attachShader(p, o) }
    g.bindAttribLocation(p, 0, 'a'); g.linkProgram(p); if (!g.getProgramParameter(p, g.LINK_STATUS)) throw new Error(n + ': ' + g.getProgramInfoLog(p))
    const u = {}; for (let i = 0; i < g.getProgramParameter(p, g.ACTIVE_UNIFORMS); i++) { const a = g.getActiveUniform(p, i); u[a.name.replace('[0]', '')] = [g.getUniformLocation(p, a.name), a.type] } return { p, u }
  }
  target(w, h, two) {
    const g = this.g, one = () => { const t = g.createTexture(); g.bindTexture(g.TEXTURE_2D, t); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA16F, w, h, 0, g.RGBA, g.HALF_FLOAT, null); for (const [k, v] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, k, v)
      const f = g.createFramebuffer(); g.bindFramebuffer(g.FRAMEBUFFER, f); g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, t, 0); g.clearColor(0, 0, 0, 0); g.clear(g.COLOR_BUFFER_BIT); return { t, f, w, h } }
    const r = { a: one(), b: two ? one() : null }; r.swap = () => { [r.a, r.b] = [r.b, r.a] }; r.drop = () => [r.a, r.b].forEach(x => x && (g.deleteTexture(x.t), g.deleteFramebuffer(x.f))); return r
  }
  size(w, h, dpr = Math.min(2, devicePixelRatio || 1)) {
    this.w = w; this.h = h; this.k = dpr * this.quality; const W = Math.round(w * this.k), H = Math.round(h * this.k), c = 5; this.cv.width = W; this.cv.height = H
    for (const n of ['D', 'V', 'Q', 'B', 'N']) this[n]?.drop(); this.D = this.target(W, H, 1); const vw = Math.ceil(w / c), vh = Math.ceil(h / c); this.V = this.target(vw, vh, 1); this.Q = this.target(vw, vh, 1); this.B = this.target(vw, vh, 0); this.N = this.target(vw, vh, 0); this.rect = null; this.clear()
  }
  clear() { this.notes.forEach(n => this.free.push(n.tex)); this.notes = []; this.hits = []; if (!this.D) return; const g = this.g; g.disable(g.SCISSOR_TEST); for (const x of [this.D.a, this.D.b, this.V.a, this.V.b]) { g.bindFramebuffer(g.FRAMEBUFFER, x.f); g.clear(g.COLOR_BUFFER_BIT) } g.bindFramebuffer(g.FRAMEBUFFER, null); g.clear(g.COLOR_BUFFER_BIT); this.rect = null }
  pass(n, to, uni, quad) {
    const g = this.g, { p, u } = this.P[n]; g.useProgram(p); g.bindFramebuffer(g.FRAMEBUFFER, to ? to.f : null); g.viewport(0, 0, to ? to.w : this.cv.width, to ? to.h : this.cv.height); let unit = 0
    for (const [k, v] of Object.entries(uni)) { const x = u[k]; if (!x) continue; if (x[1] === g.SAMPLER_2D) { g.activeTexture(g.TEXTURE0 + unit); g.bindTexture(g.TEXTURE_2D, v.t ?? v); g.uniform1i(x[0], unit++) } else if (x[1] === g.FLOAT) typeof v === 'number' ? g.uniform1f(x[0], v) : g.uniform1fv(x[0], v); else if (x[1] === g.FLOAT_VEC2) g.uniform2fv(x[0], v); else if (x[1] === g.FLOAT_VEC3) g.uniform3fv(x[0], v); else g.uniform4fv(x[0], v) }
    g.bindBuffer(g.ARRAY_BUFFER, quad ? this.quad : this.tri); g.vertexAttribPointer(0, 2, g.FLOAT, false, 0, 0); g.drawArrays(quad ? g.TRIANGLE_STRIP : g.TRIANGLES, 0, quad ? 4 : 3)
  }
  /** els: the svg elements of the note. x, y: top left corner of the canvas on the page. life: how long the shape resists */
  burn(els, x, y, life, age = 0) {
    const leaves = els.flatMap(e => [...e.querySelectorAll('use,path,polygon,rect,ellipse,circle')]).concat(els.filter(e => e.matches('polygon,path,use'))).filter(e => !e.closest('defs')); if (!leaves.length) return
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const e of leaves) { const r = e.getBoundingClientRect(); x0 = Math.min(x0, r.left); y0 = Math.min(y0, r.top); x1 = Math.max(x1, r.right); y1 = Math.max(y1, r.bottom) }
    const hd = els[0].querySelector('.notehead')?.getBoundingClientRect() ?? els[0].getBoundingClientRect(); this.hits.push({ x: hd.left + hd.width / 2 - x, y: hd.top + hd.height / 2 - y, born: this.time - age, force: Math.min(1.25, .8 + life * .22) })
    const P = this.pad, k = this.k, ox = Math.floor(x0 - P), oy = Math.floor(y0 - P), w = Math.ceil(x1 + P) - ox, h = Math.ceil(y1 + P) - oy, c = this.px; this.pen.width = Math.ceil(w * k); this.pen.height = Math.ceil(h * k); c.fillStyle = c.strokeStyle = '#fff'
    for (const e of leaves) {
      const m = e.getScreenCTM(); if (!m) continue; c.setTransform(k * m.a, k * m.b, k * m.c, k * m.d, k * (m.e - ox), k * (m.f - oy))
      if (e.localName === 'use') { const s = e.ownerSVGElement.getElementById?.((e.getAttribute('href') ?? e.getAttribute('xlink:href')).slice(1)) ?? document.getElementById((e.getAttribute('href') ?? '').slice(1)); if (!s) continue; const d = s.localName === 'path' ? s : s.querySelector('path'), t = d.transform.baseVal.consolidate()?.matrix; if (t) c.transform(t.a, t.b, t.c, t.d, t.e, t.f); c.fill(new Path2D(d.getAttribute('d'))) }
      else if (e.localName === 'polygon') { const p = new Path2D(); [...e.points].forEach((q, i) => i ? p.lineTo(q.x, q.y) : p.moveTo(q.x, q.y)); p.closePath(); c.fill(p) }
      else if (e.localName === 'rect') c.fillRect(e.x.baseVal.value, e.y.baseVal.value, e.width.baseVal.value, e.height.baseVal.value)
      else if (e.localName === 'path') { const p = new Path2D(e.getAttribute('d')), sw = +(e.getAttribute('stroke-width') ?? 0); if (sw) { c.lineWidth = sw; c.stroke(p) } else c.fill(p) }
      else { const p = new Path2D(); p.ellipse(e.cx.baseVal.value, e.cy.baseVal.value, (e.rx ?? e.r).baseVal.value, (e.ry ?? e.r).baseVal.value, 0, 0, 7); c.fill(p) }
    }
    const g = this.g, tex = this.free.pop() ?? g.createTexture(); g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, tex); g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, true); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, this.pen); g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, false)
    for (const [a, b] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, a, b)
    // pen pixels are whole: the box has to be exactly as large as the drawing
    const hit = this.hits.at(-1); this.notes.push({ hx: hit.x, hy: hit.y, tex, x: ox - x, y: oy - y, w: this.pen.width / k, h: this.pen.height / k, born: this.time - age, life, p: 0, seed: (this.seed = ((this.seed ?? 3) * 1.7 + 11.3) % 97), ang: 2.4 + Math.sin(this.seed) * 1.1 })
  }
  /** The page has moved this many pixels up under the glass */
  shift(d) { this.dy += d; for (const n of this.notes) { n.y -= d; n.hy -= d } for (const n of this.hits) n.y -= d }
  /** Frames that arrive late: fewer pixels for the smoke, before anybody notices */
  watch(ms) { this.seen = (this.seen ?? 0) + 1; if (ms > 24) this.late = (this.late ?? 0) + 1; if (this.seen < 90) return; if ((this.late ?? 0) > 12 && this.quality > .4) { this.quality *= .72; this.size(this.w, this.h) } this.seen = this.late = 0 }
  step(dt) {
    if (!this.D) return; const g = this.g; dt = Math.min(dt, 1 / 24); this.time += dt; this.gust *= Math.exp(-dt * 5); const R = [this.w, this.h], shift = [0, this.dy]; this.dy = 0
    // Only the part of the screen with smoke is computed
    let r = this.rect ? [this.rect[0], this.rect[1] + shift[1], this.rect[2], this.rect[3] + shift[1], this.rect[4]] : null
    if (this.notes.length) { const b = this.notes.reduce((a, n) => [Math.min(a[0], n.x), Math.min(a[1], this.h - n.y - n.h), Math.max(a[2], n.x + n.w), Math.max(a[3], this.h - n.y)], [1e9, 1e9, -1e9, -1e9]); this.boxes = (this.boxes ?? []).filter(x => this.time - x[4] < 4.5); this.boxes.push([b[0] - 130, b[1] - 50, b[2] + 70, b[3] + 210, this.time]) }
    const B = (this.boxes ?? []).filter(x => this.time - x[4] < 4.5); if (shift[1]) for (const x of B) { x[1] += shift[1]; x[3] += shift[1] }
    if (!B.length) { if (!this.staffs.length) { if (this.rect) { this.clear(); this.boxes = [] } return } B.push([0, 0, 2, 2, 0]) }
    r = B.reduce((a, x) => [Math.min(a[0], x[0]), Math.min(a[1], x[1]), Math.max(a[2], x[2]), Math.max(a[3], x[3])], [1e9, 1e9, -1e9, -1e9]); r = [Math.max(0, r[0]), Math.max(0, r[1]), Math.min(this.w, r[2]), Math.min(this.h, r[3])]; if (r[2] <= r[0] || r[3] <= r[1]) r = [0, 0, 2, 2]
    const px = r.map(v => Math.round(v * this.k)), sc = [px[0], px[1], px[2] - px[0], px[3] - px[1]]; g.disable(g.BLEND); g.disable(g.SCISSOR_TEST)
    this.pass('advect', this.V.b, { V: this.V.a, R, shift, dt }); this.V.swap()
    const puff = new Float32Array(24); this.notes.slice(-6).forEach((n, i) => { const a = this.time - n.born; puff.set([n.hx, this.h - n.hy, Math.sin(n.seed * 3) * 260, a < .18 ? 520 : 0], i * 4) })
    this.pass('force', this.V.b, { V: this.V.a, D: this.D.a, R, dt, T: this.time, gust: this.gust, P: puff }); this.V.swap()
    this.pass('div', this.B.a, { V: this.V.a }); for (let i = 0; i < 16; i++) { this.pass('jacobi', this.Q.b, { Q: this.Q.a, B: this.B.a }); this.Q.swap() }
    this.pass('project', this.V.b, { V: this.V.a, Q: this.Q.a }); this.V.swap()
    this.pass('wind', this.N.a, { R, grid: [this.N.a.w, this.N.a.h], T: this.time })
    // What fell outside is wiped, so that nothing old comes back when the area grows
    g.bindFramebuffer(g.FRAMEBUFFER, this.D.b.f); g.clearColor(0, 0, 0, 0); g.clear(g.COLOR_BUFFER_BIT); g.enable(g.SCISSOR_TEST); g.scissor(...sc); this.pass('carry', this.D.b, { D: this.D.a, V: this.V.a, N: this.N.a, R, shift, dt }); this.D.swap()
    g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE)
    for (const n of this.notes) { const p = Math.max(0, Math.min(1, (this.time - n.born) / n.life)), p1 = Math.pow(p, .82); this.pass('emit', this.D.a, this.uni(n, { p0: n.p, p1, gain: 1.75 }), true); n.p = p1 }
    g.disable(g.SCISSOR_TEST); g.bindFramebuffer(g.FRAMEBUFFER, null); g.clear(g.COLOR_BUFFER_BIT); g.disable(g.BLEND); g.enable(g.SCISSOR_TEST); g.scissor(...sc); this.pass('smoke', null, { D: this.D.a, R, night: +this.night, C: this.color })
    g.disable(g.SCISSOR_TEST); g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA); this.hits = this.hits.filter(n => this.time - n.born < .75)
    for (const f of this.staffs) {
      const b = this.h - f.y[4] - 20, H = new Float32Array(24).fill(-1); this.hits.slice(-6).forEach((n, i) => { if (n.y > f.y[0] - 60 && n.y < f.y[4] + 60) H.set([n.x - f.x0, this.h - n.y - b, this.time - n.born, n.force], i * 4) })
      this.pass('strings', null, { box: [f.x0, b, f.x1 - f.x0, f.y[4] - f.y[0] + 40], R, Y: f.y.map(y => this.h - y - b), th: f.th, k: this.k, H, night: +this.night, ink: this.ink, C: this.color }, true)
    }
    for (const n of this.hits) this.pass('attack', null, { box: [n.x - 90, this.h - n.y - 90, 180, 180], gs: [180, 180], R, age: this.time - n.born, force: n.force, night: +this.night, C: this.color }, true)
    for (const n of this.notes) this.pass('glyph', null, this.uni(n, { p1: n.p, flash: Math.exp(-(this.time - n.born) * 9), night: +this.night, ink: this.ink, C: this.color }), true)
    g.disable(g.SCISSOR_TEST); g.disable(g.BLEND); this.rect = r
    this.notes = this.notes.filter(n => n.p < 1 || (this.free.push(n.tex), false))
  }
  uni(n, x) { return { G: n.tex, gs: [n.w, n.h], seed: n.seed, ang: n.ang, box: [n.x, this.h - n.y - n.h, n.w, n.h], R: [this.w, this.h], ...x } }
}
