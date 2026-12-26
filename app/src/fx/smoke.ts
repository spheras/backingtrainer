import type { Effect, Look, RGB, Struck } from './types';

/**
 * A written note that turns into smoke. Two things happen and they are the same matter:
 *  - the glyph itself (its exact shape, drawn once into a small texture) is eaten away by an uneven front while it melts;
 *  - exactly what the glyph loses in each frame is handed over, on the very spot, to a fluid simulation that carries it off.
 * Units: CSS pixels and seconds, y upwards inside the shaders.
 */
const VERT = `#version 300 es
in vec2 a;void main(){gl_Position=vec4(a,0.,1.);}`;
const QUAD = `#version 300 es
in vec2 a;uniform vec4 box;uniform vec2 R;out vec2 l;void main(){vec2 k=a*.5+.5;l=k*box.zw;gl_Position=vec4((box.xy+l)/R*2.-1.,0.,1.);}`;
const NOISE = `
vec3 h3(vec3 p){p=vec3(dot(p,vec3(127.1,311.7,74.7)),dot(p,vec3(269.5,183.3,246.1)),dot(p,vec3(113.5,271.9,124.6)));return -1.+2.*fract(sin(p)*43758.5453);}
float sn(vec3 p){vec3 i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.);
 return mix(mix(mix(dot(h3(i),f),dot(h3(i+vec3(1,0,0)),f-vec3(1,0,0)),u.x),mix(dot(h3(i+vec3(0,1,0)),f-vec3(0,1,0)),dot(h3(i+vec3(1,1,0)),f-vec3(1,1,0)),u.x),u.y),
  mix(mix(dot(h3(i+vec3(0,0,1)),f-vec3(0,0,1)),dot(h3(i+vec3(1,0,1)),f-vec3(1,0,1)),u.x),mix(dot(h3(i+vec3(0,1,1)),f-vec3(0,1,1)),dot(h3(i+vec3(1,1,1)),f-vec3(1,1,1)),u.x),u.y),u.z);}
vec2 curl(vec3 p){float e=.08;float a=sn(p+vec3(0,e,0)),b=sn(p-vec3(0,e,0)),c=sn(p+vec3(e,0,0)),d=sn(p-vec3(e,0,0));return vec2(a-b,d-c)/(2.*e);}`;
const HEAD = `#version 300 es
precision highp float;precision highp sampler2D;out vec4 o;`;
// How much of the glyph is left at one point: the front comes in through the edges and through the holes of a noise
const SOLID = `uniform sampler2D G;uniform vec2 gs;uniform float seed,ang;
float left(vec2 l,float p,float f,out float hot){
 vec2 w=curl(vec3(l/11.,seed+p*.9))*5.*p*p+curl(vec3(l/5.5,seed*2.+p*1.2))*.8*p*p+vec2(-2.,10.)*p*p*p;
 float g=texture(G,(l-w)/gs).r;
 float m=.5+.62*sn(vec3(l/6.5,seed))+.30*sn(vec3(l/2.6,seed+4.));vec2 c=(l-gs*.5)/length(gs);m=clamp(m*.72+.14+.55*dot(c,vec2(cos(ang),sin(ang))),.02,.98);
 float t=f*1.12-.06;float s=smoothstep(t-.035,t+.035,m);hot=g*s*(1.-smoothstep(t+.01,t+.09,m))*smoothstep(0.,.06,p);return g*s*(1.-.35*p*p);}`;
const FR: Record<string, string> = {
  advect:
    HEAD +
    `uniform sampler2D V;uniform vec2 R,shift;uniform float dt;void main(){vec2 c=1./vec2(textureSize(V,0)),u=gl_FragCoord.xy*c;vec2 v=texture(V,u).xy;v=texture(V,u-dt*v/R-shift/R).xy;o=vec4(v*exp(-dt*1.5),0,1);}`,
  force:
    HEAD +
    NOISE +
    `uniform sampler2D V,D;uniform vec2 R,lift;uniform float dt,T,gust,swirl;uniform vec4 P[6];void main(){vec2 c=1./vec2(textureSize(V,0)),u=gl_FragCoord.xy*c,p=u*R;vec2 v=texture(V,u).xy;
 float d=0.;for(int i=0;i<9;i++)d+=min(1.5,texture(D,u+(vec2(i%3,i/3)-1.)*c*.6).r)/9.;
 float a=texture(V,u+vec2(c.x,0)).y-texture(V,u-vec2(c.x,0)).y-texture(V,u+vec2(0,c.y)).x+texture(V,u-vec2(0,c.y)).x;
 #define W(q) abs(texture(V,q+vec2(c.x,0)).y-texture(V,q-vec2(c.x,0)).y-texture(V,q+vec2(0,c.y)).x+texture(V,q-vec2(0,c.y)).x)
 vec2 n=vec2(W(u+vec2(c.x,0))-W(u-vec2(c.x,0)),W(u+vec2(0,c.y))-W(u-vec2(0,c.y)));n/=length(n)+1e-3;v+=dt*9.*vec2(n.y,-n.x)*a;
 float k=d/(d+.12);v+=dt*k*(lift+swirl*((150.+260.*gust)*curl(vec3(p/60.,T*.35))+70.*curl(vec3(p/27.,T*.6+9.))));
 for(int i=0;i<6;i++){vec2 q=(p-P[i].xy)/16.;v+=P[i].zw*exp(-dot(q,q))*dt;vec2 e=p-P[i].xy;float m=length(e)+.01;v+=e/m*P[i].w*3.2*exp(-(m-34.)*(m-34.)/420.)*dt;}
 o=vec4(clamp(v,-260.,260.),0,1);}`,
  div:
    HEAD +
    `uniform sampler2D V;void main(){vec2 c=1./vec2(textureSize(V,0)),u=gl_FragCoord.xy*c;o=vec4(.5*(texture(V,u+vec2(c.x,0)).x-texture(V,u-vec2(c.x,0)).x+texture(V,u+vec2(0,c.y)).y-texture(V,u-vec2(0,c.y)).y));}`,
  jacobi:
    HEAD +
    `uniform sampler2D Q,B;void main(){vec2 c=1./vec2(textureSize(Q,0)),u=gl_FragCoord.xy*c;o=vec4((texture(Q,u+vec2(c.x,0)).r+texture(Q,u-vec2(c.x,0)).r+texture(Q,u+vec2(0,c.y)).r+texture(Q,u-vec2(0,c.y)).r-texture(B,u).r)*.25);}`,
  project:
    HEAD +
    `uniform sampler2D V,Q;void main(){vec2 c=1./vec2(textureSize(V,0)),u=gl_FragCoord.xy*c;o=vec4(texture(V,u).xy-.5*vec2(texture(Q,u+vec2(c.x,0)).r-texture(Q,u-vec2(c.x,0)).r,texture(Q,u+vec2(0,c.y)).r-texture(Q,u-vec2(0,c.y)).r),0,1);}`,
  wind:
    HEAD +
    NOISE +
    `uniform vec2 R,grid;uniform float T;void main(){vec2 p=gl_FragCoord.xy/grid*R;o=vec4(curl(vec3(p/22.,T*.5)),curl(vec3(p/10.,T*.8+3.)));}`,
  // r density, g heat. The fine curls are not simulated: they are added here, where the resolution is that of the screen
  carry:
    HEAD +
    `uniform sampler2D D,V,N;uniform vec2 R,shift;uniform float dt,fine,soft,fade;
 vec4 cr(vec2 u){vec2 s=vec2(textureSize(D,0)),p=u*s,c=floor(p-.5)+.5,f=p-c,w0=f*(-.5+f*(1.-.5*f)),w1=1.+f*f*(-2.5+1.5*f),w2=f*(.5+f*(2.-1.5*f)),w3=f*f*(-.5+.5*f),w=w1+w2,a=(c-1.)/s,b=(c+w2/w)/s,e=(c+2.)/s;
  return texture(D,vec2(b.x,a.y))*w.x*w0.y+texture(D,vec2(a.x,b.y))*w0.x*w.y+texture(D,b)*w.x*w.y+texture(D,vec2(e.x,b.y))*w3.x*w.y+texture(D,vec2(b.x,e.y))*w.x*w3.y;}
 void main(){vec2 u=gl_FragCoord.xy/vec2(textureSize(D,0)),p=u*R;vec4 h=texture(D,u);float old=1.-clamp(h.g/max(h.r,.02),0.,1.);
 vec4 n=texture(N,u);vec2 f=fine*((7.+13.*old)*n.xy+(3.+2.*old)*n.zw);vec2 v=texture(V,u).xy+f;
 vec2 b=u-dt*v/R-shift/R,e=(.6+1.5*old)/R;vec4 d=max(vec4(0),cr(b));d=mix(d,(texture(D,b+vec2(e.x,e.y))+texture(D,b-vec2(e.x,e.y))+texture(D,b+vec2(e.x,-e.y))+texture(D,b+vec2(-e.x,e.y)))*.25,min(.9,dt*(1.+9.*old)*soft));float k=exp(-dt*(.26+.55*old)*fade),q=max(0.,d.r*k-dt*.010);o=vec4(q,d.g*exp(-dt*1.9),d.ba*(q/max(d.r,1e-4)));}`,
  emit:
    HEAD +
    NOISE +
    SOLID +
    `in vec2 l;uniform float p0,p1,gain;uniform vec2 dye;void main(){float h;float d=max(0.,left(l,p1,p0,h)-left(l,p1,p1,h))*gain;o=vec4(d,d,d*dye);}`,
  smoke:
    HEAD +
    `uniform sampler2D D;uniform vec2 R;uniform float night,tinted,hued;uniform vec3 C,A0,A1,A2;
 // With coloured notes the two spare channels carry the share of red and green instead of a place in the palette
 vec3 dye(vec2 m){if(hued<.5)return mix(mix(A0,A1,m.x),A2,m.y);vec3 c=vec3(m,max(0.,1.-m.x-m.y));c/=max(max(c.r,c.g),max(c.b,.01));return c*mix(.74,1.,night);}
 void main(){vec2 s=vec2(textureSize(D,0)),u=gl_FragCoord.xy/s,c=1.6/s;vec4 h=texture(D,u);float d=h.r,age=1.-clamp(h.g/max(d,.02),0.,1.);
 vec2 g=vec2(texture(D,u+vec2(c.x,0)).r-texture(D,u-vec2(c.x,0)).r,texture(D,u+vec2(0,c.y)).r-texture(D,u-vec2(0,c.y)).r);float lit=clamp(dot(g,normalize(vec2(.6,-.8)))*1.5/(d+.25),-1.,1.);
 float thick=1.-exp(-d*2.1);
 if(night<.5){float sh=0.;for(int i=0;i<7;i++){float n=float(i)*2.4;sh+=texture(D,u+(vec2(-6.,10.)+5.5*sqrt(float(i)/6.)*vec2(cos(n),sin(n)))/R).r/7.;}sh=(1.-exp(-sh*1.2))*.13;
  vec2 m=clamp(h.ba/max(d,1e-3),0.,1.);vec3 tint=dye(m);if(tinted>.5){thick=min(1.,thick*(.72+1.1*clamp(length(g)*2.2/(d+.15),0.,1.)));}
  vec3 ink=mix(mix(vec3(.38,.40,.44),vec3(.105,.085,.075),smoothstep(.12,.85,thick)),mix(tint,tint*.55,smoothstep(.45,1.,thick)),tinted);ink+=lit*vec3(.17,.165,.15)*(.4+thick);float a=thick*.93;
  o=vec4(clamp(ink,0.,1.)*a,a);o+=vec4(vec3(.20,.12,.06)*sh,sh)*(1.-o.a);}
 else{vec2 m=clamp(h.ba/max(d,1e-3),0.,1.);vec3 tint=dye(m);tint=tint/max(max(tint.r,tint.g),tint.b);vec3 cold=mix(vec3(.62,.72,.86),tint,tinted),k=mix(mix(C*1.15,tint,tinted),cold,smoothstep(.15,.95,age))*(.62+.55*lit+.25*thick);float a=thick*.78;o=vec4(max(vec3(0),k)*a+mix(C*vec3(1.,.72,.42),tint*.8,tinted)*h.g*.30,a*.8);}}`,
  glyph:
    HEAD +
    NOISE +
    SOLID +
    `in vec2 l;uniform float p1,night;uniform vec3 ink,C;void main(){float h;float s=left(l,p1,p1,h);vec3 ember=night>.5?mix(C,vec3(1.,.93,.78),.35)*1.5:vec3(.62,.20,.06);vec3 c=mix(ink,ember,h*(night>.5?1.:.85));o=vec4(c*s,s);}`,
};

/** What makes one substance different from another. Speeds in pixels per second. */
interface Recipe {
  lift: [number, number];
  swirl: number;
  fine: number;
  soft: number;
  fade: number;
  gain: number;
  tinted: number;
  steps: number;
}
const RECIPES: Record<'smoke' | 'ink', Recipe> = {
  smoke: { lift: [-30, 235], swirl: 1, fine: 1, soft: 1, fade: 1, gain: 1.75, tinted: 0, steps: 16 },
  ink: { lift: [14, -58], swirl: 0.62, fine: 0.5, soft: 0.55, fade: 0.72, gain: 2.1, tinted: 1, steps: 16 },
};
type G = WebGL2RenderingContext;
interface Tex {
  t: WebGLTexture;
  f: WebGLFramebuffer;
  w: number;
  h: number;
}
class Pair {
  a: Tex;
  b: Tex;
  constructor(
    private g: G,
    w: number,
    h: number,
    two: boolean,
  ) {
    this.a = this.one(w, h);
    this.b = two ? this.one(w, h) : this.a;
  }
  private one(w: number, h: number): Tex {
    const g = this.g,
      t = g.createTexture()!;
    g.bindTexture(g.TEXTURE_2D, t);
    g.texImage2D(g.TEXTURE_2D, 0, g.RGBA16F, w, h, 0, g.RGBA, g.HALF_FLOAT, null);
    smoothEdges(g);
    const f = g.createFramebuffer()!;
    g.bindFramebuffer(g.FRAMEBUFFER, f);
    g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, t, 0);
    g.clearColor(0, 0, 0, 0);
    g.clear(g.COLOR_BUFFER_BIT);
    return { t, f, w, h };
  }
  swap() {
    [this.a, this.b] = [this.b, this.a];
  }
  drop() {
    for (const x of new Set([this.a, this.b])) {
      this.g.deleteTexture(x.t);
      this.g.deleteFramebuffer(x.f);
    }
  }
}
function smoothEdges(g: G) {
  for (const [k, v] of [
    [g.TEXTURE_MIN_FILTER, g.LINEAR],
    [g.TEXTURE_MAG_FILTER, g.LINEAR],
    [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE],
    [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE],
  ])
    g.texParameteri(g.TEXTURE_2D, k, v);
}
interface Burning {
  tex: WebGLTexture;
  x: number;
  y: number;
  w: number;
  h: number;
  hx: number;
  hy: number;
  born: number;
  life: number;
  p: number;
  seed: number;
  ang: number;
  dye: [number, number];
  ink?: RGB;
}
type Value = number | ArrayLike<number> | Tex | WebGLTexture;
const CELL = 5,
  PAD = 26,
  STAY = 4.5; // pixels per cell of the wind, margin around a glyph, seconds a cloud lasts

export class Fluid implements Effect {
  private P: Record<string, { p: WebGLProgram; u: Record<string, [WebGLUniformLocation, number]> }> = {};
  private tri: WebGLBuffer;
  private quad: WebGLBuffer;
  private pen = document.createElement('canvas');
  private px: CanvasRenderingContext2D;
  private D?: Pair;
  private V?: Pair;
  private Q?: Pair;
  private B?: Pair;
  private N?: Pair;
  private notes: Burning[] = [];
  private free: WebGLTexture[] = [];
  private boxes: number[][] = [];
  private dirty = false;
  private w = 0;
  private h = 0;
  private k = 1;
  private time = 0;
  private dy = 0;
  private gust = 0;
  private seed = 3;
  private n = 0;
  private lost = false;
  private lk: Look = {
    night: false,
    ink: [0.114, 0.094, 0.082],
    palette: [
      [0, 0, 0],
      [0, 0, 0],
      [1, 0.8, 0.5],
    ],
    hued: false,
  };

  static make(cv: HTMLCanvasElement, kind: keyof typeof RECIPES): Fluid | null {
    const g = cv.getContext('webgl2', {
      alpha: true,
      antialias: false,
      depth: false,
      premultipliedAlpha: true,
    });
    if (!g || !(g.getExtension('EXT_color_buffer_half_float') || g.getExtension('EXT_color_buffer_float')))
      return null;
    try {
      return new Fluid(cv, g, RECIPES[kind]);
    } catch (e) {
      console.warn('Sin efectos:', e);
      return null;
    }
  }
  private constructor(
    private cv: HTMLCanvasElement,
    private g: G,
    private r: Recipe,
  ) {
    g.getExtension('EXT_color_buffer_float');
    g.getExtension('OES_texture_float_linear');
    for (const [n, f] of Object.entries(FR))
      this.P[n] = this.program(n === 'emit' || n === 'glyph' ? QUAD : VERT, f, n);
    const buf = (d: number[]) => {
      const b = g.createBuffer()!;
      g.bindBuffer(g.ARRAY_BUFFER, b);
      g.bufferData(g.ARRAY_BUFFER, new Float32Array(d), g.STATIC_DRAW);
      return b;
    };
    this.tri = buf([-1, -1, 3, -1, -1, 3]);
    this.quad = buf([-1, -1, 1, -1, -1, 1, 1, 1]);
    g.enableVertexAttribArray(0);
    this.px = this.pen.getContext('2d', { willReadFrequently: true })!;
    cv.addEventListener('webglcontextlost', (e) => {
      e.preventDefault();
      this.lost = true;
    });
  }
  private program(vs: string, fs: string, n: string) {
    const g = this.g,
      p = g.createProgram()!;
    for (const [t, s] of [
      [g.VERTEX_SHADER, vs],
      [g.FRAGMENT_SHADER, fs],
    ] as const) {
      const o = g.createShader(t)!;
      g.shaderSource(o, s);
      g.compileShader(o);
      if (!g.getShaderParameter(o, g.COMPILE_STATUS)) throw new Error(n + ': ' + g.getShaderInfoLog(o));
      g.attachShader(p, o);
    }
    g.bindAttribLocation(p, 0, 'a');
    g.linkProgram(p);
    if (!g.getProgramParameter(p, g.LINK_STATUS)) throw new Error(n + ': ' + g.getProgramInfoLog(p));
    const u: Record<string, [WebGLUniformLocation, number]> = {};
    for (let i = 0; i < g.getProgramParameter(p, g.ACTIVE_UNIFORMS); i++) {
      const a = g.getActiveUniform(p, i)!;
      u[a.name.replace('[0]', '')] = [g.getUniformLocation(p, a.name)!, a.type];
    }
    return { p, u };
  }
  size(w: number, h: number, scale: number) {
    if (this.lost) return;
    this.w = w;
    this.h = h;
    this.k = scale;
    const W = Math.max(1, Math.round(w * scale)),
      H = Math.max(1, Math.round(h * scale)),
      vw = Math.ceil(w / CELL),
      vh = Math.ceil(h / CELL);
    this.cv.width = W;
    this.cv.height = H;
    for (const x of [this.D, this.V, this.Q, this.B, this.N]) x?.drop();
    const g = this.g;
    this.D = new Pair(g, W, H, true);
    this.V = new Pair(g, vw, vh, true);
    this.Q = new Pair(g, vw, vh, true);
    this.B = new Pair(g, vw, vh, false);
    this.N = new Pair(g, vw, vh, false);
    this.dirty = true;
    this.clear();
    this.prime();
  }
  private ready = false;
  /** Graphics drivers finish building a shader the first time it is used: better now than on the first note */
  private prime() {
    if (this.ready) return;
    this.ready = true;
    const tex = this.g.createTexture()!;
    this.g.bindTexture(this.g.TEXTURE_2D, tex);
    this.g.texImage2D(
      this.g.TEXTURE_2D,
      0,
      this.g.RGBA,
      1,
      1,
      0,
      this.g.RGBA,
      this.g.UNSIGNED_BYTE,
      new Uint8Array(4),
    );
    smoothEdges(this.g);
    this.notes.push({
      tex,
      x: 0,
      y: 0,
      w: 8,
      h: 8,
      hx: 0,
      hy: 0,
      born: 0,
      life: 1,
      p: 0,
      seed: 1,
      ang: 0,
      dye: [0, 0],
    });
    this.frame(0.016);
    this.g.finish();
    this.clear();
  }
  look(l: Look) {
    this.lk = l;
  }
  band(f: number) {
    this.gust = Math.min(1, this.gust + f);
  }
  shift(d: number) {
    this.dy += d;
    for (const n of this.notes) {
      n.y -= d;
      n.hy -= d;
    }
  }
  clear() {
    for (const n of this.notes) this.free.push(n.tex);
    this.notes = [];
    this.boxes = [];
    if (!this.D || !this.V || !this.dirty) return;
    const g = this.g;
    g.disable(g.SCISSOR_TEST);
    g.clearColor(0, 0, 0, 0);
    for (const x of [this.D.a, this.D.b, this.V.a, this.V.b]) {
      g.bindFramebuffer(g.FRAMEBUFFER, x.f);
      g.clear(g.COLOR_BUFFER_BIT);
    }
    g.bindFramebuffer(g.FRAMEBUFFER, null);
    g.clear(g.COLOR_BUFFER_BIT);
    this.dirty = false;
  }
  dispose() {
    for (const x of [this.D, this.V, this.Q, this.B, this.N]) x?.drop();
    for (const t of [...this.free, ...this.notes.map((n) => n.tex)]) this.g.deleteTexture(t);
    this.D = undefined;
    this.g.getExtension('WEBGL_lose_context')?.loseContext();
  }

  private pass(n: string, to: Tex | null, uni: Record<string, Value>, quad = false) {
    const g = this.g,
      { p, u } = this.P[n];
    g.useProgram(p);
    g.bindFramebuffer(g.FRAMEBUFFER, to ? to.f : null);
    g.viewport(0, 0, to ? to.w : this.cv.width, to ? to.h : this.cv.height);
    let unit = 0;
    for (const k in uni) {
      const x = u[k],
        v = uni[k];
      if (!x) continue;
      if (x[1] === g.SAMPLER_2D) {
        g.activeTexture(g.TEXTURE0 + unit);
        g.bindTexture(g.TEXTURE_2D, (v as Tex).t ?? v);
        g.uniform1i(x[0], unit++);
      } else if (x[1] === g.FLOAT) g.uniform1f(x[0], v as number);
      else if (x[1] === g.FLOAT_VEC2) g.uniform2fv(x[0], v as Float32Array);
      else if (x[1] === g.FLOAT_VEC3) g.uniform3fv(x[0], v as Float32Array);
      else g.uniform4fv(x[0], v as Float32Array);
    }
    g.bindBuffer(g.ARRAY_BUFFER, quad ? this.quad : this.tri);
    g.vertexAttribPointer(0, 2, g.FLOAT, false, 0, 0);
    g.drawArrays(quad ? g.TRIANGLE_STRIP : g.TRIANGLES, 0, quad ? 4 : 3);
  }

  /** Takes the exact shape of the note, from the same outlines the page is drawn with */
  note({ els, left, top, x, y, life, age, hue }: Struck) {
    if (!this.D || this.lost) return;
    const leaves = (
      els
        .flatMap((e) => [...e.querySelectorAll('use,path,polygon,rect,ellipse,circle')])
        .concat(els.filter((e) => e.matches('polygon,path,use'))) as SVGGraphicsElement[]
    ).filter((e) => !e.closest('defs'));
    if (!leaves.length) return;
    let x0 = 1e9,
      y0 = 1e9,
      x1 = -1e9,
      y1 = -1e9;
    for (const e of leaves) {
      const r = e.getBoundingClientRect();
      x0 = Math.min(x0, r.left);
      y0 = Math.min(y0, r.top);
      x1 = Math.max(x1, r.right);
      y1 = Math.max(y1, r.bottom);
    }
    const k = this.k,
      ox = Math.floor(x0 - PAD),
      oy = Math.floor(y0 - PAD),
      w = Math.ceil(x1 + PAD) - ox,
      h = Math.ceil(y1 + PAD) - oy,
      c = this.px;
    this.pen.width = Math.ceil(w * k);
    this.pen.height = Math.ceil(h * k);
    c.fillStyle = c.strokeStyle = '#fff';
    for (const e of leaves) {
      const m = e.getScreenCTM();
      if (!m) continue;
      c.setTransform(k * m.a, k * m.b, k * m.c, k * m.d, k * (m.e - ox), k * (m.f - oy));
      if (e.localName === 'use') {
        const id = (e.getAttribute('href') ?? e.getAttribute('xlink:href') ?? '').slice(1),
          s = document.getElementById(id) as unknown as SVGElement | null,
          d = (s?.localName === 'path' ? s : s?.querySelector('path')) as SVGPathElement | null;
        if (!d) continue;
        const t = d.transform.baseVal.consolidate()?.matrix;
        if (t) c.transform(t.a, t.b, t.c, t.d, t.e, t.f);
        c.fill(new Path2D(d.getAttribute('d') ?? ''));
      } else if (e.localName === 'polygon') {
        const p = new Path2D();
        [...(e as SVGPolygonElement).points].forEach((q, i) => (i ? p.lineTo(q.x, q.y) : p.moveTo(q.x, q.y)));
        p.closePath();
        c.fill(p);
      } else if (e.localName === 'rect') {
        const r = e as SVGRectElement;
        c.fillRect(r.x.baseVal.value, r.y.baseVal.value, r.width.baseVal.value, r.height.baseVal.value);
      } else if (e.localName === 'path') {
        const p = new Path2D(e.getAttribute('d') ?? ''),
          sw = +(e.getAttribute('stroke-width') ?? 0);
        if (sw) {
          c.lineWidth = sw;
          c.stroke(p);
        } else c.fill(p);
      } else {
        const z = e as SVGEllipseElement & SVGCircleElement,
          p = new Path2D();
        p.ellipse(
          z.cx.baseVal.value,
          z.cy.baseVal.value,
          (z.rx ?? z.r).baseVal.value,
          (z.ry ?? z.r).baseVal.value,
          0,
          0,
          7,
        );
        c.fill(p);
      }
    }
    const g = this.g,
      tex = this.free.pop() ?? g.createTexture()!;
    g.activeTexture(g.TEXTURE0);
    g.bindTexture(g.TEXTURE_2D, tex);
    g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, true);
    g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, this.pen);
    g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, false);
    smoothEdges(g);
    // pen pixels are whole: the box has to be exactly as large as the drawing
    this.seed = (this.seed * 1.7 + 11.3) % 97;
    const j = this.n++ % 3,
      own = hue ?? this.lk.ink,
      sum = own[0] + own[1] + own[2] || 1;
    this.notes.push({
      tex,
      x: ox - left,
      y: oy - top,
      w: this.pen.width / k,
      h: this.pen.height / k,
      hx: x,
      hy: y,
      born: this.time - age,
      life: Math.min(3.2, Math.max(0.5, life * 1.08)),
      p: 0,
      seed: this.seed,
      ang: 2.4 + Math.sin(this.seed) * 1.1,
      ink: hue,
      dye: this.lk.hued ? [own[0] / sum, own[1] / sum] : [j === 1 ? 1 : 0, j === 2 ? 1 : 0],
    });
  }

  frame(dt: number) {
    const { D, V, Q, B, N } = this;
    if (!D || !V || !Q || !B || !N || this.lost) return;
    const g = this.g,
      { lift, swirl, fine, soft, fade, gain, steps } = this.r,
      { night, ink, palette, hued } = this.lk,
      tinted = hued ? 1 : this.r.tinted;
    dt = Math.min(dt, 1 / 24);
    this.time += dt;
    this.gust *= Math.exp(-dt * 5);
    const R = [this.w, this.h],
      up = this.dy,
      shift = [0, up];
    this.dy = 0;
    // Only the part of the screen with smoke is computed
    if (up)
      for (const x of this.boxes) {
        x[1] += up;
        x[3] += up;
      }
    if (this.notes.length) {
      const b = this.notes.reduce(
          (a, n) => [
            Math.min(a[0], n.x),
            Math.min(a[1], this.h - n.y - n.h),
            Math.max(a[2], n.x + n.w),
            Math.max(a[3], this.h - n.y),
          ],
          [1e9, 1e9, -1e9, -1e9],
        ),
        rise = lift[1] > 0;
      this.boxes.push([b[0] - 130, b[1] - (rise ? 50 : 170), b[2] + 90, b[3] + (rise ? 210 : 90), this.time]);
    }
    this.boxes = this.boxes.filter((x) => this.time - x[4] < STAY);
    if (!this.boxes.length) {
      this.clear();
      return;
    }
    const u = this.boxes.reduce(
      (a, x) => [Math.min(a[0], x[0]), Math.min(a[1], x[1]), Math.max(a[2], x[2]), Math.max(a[3], x[3])],
      [1e9, 1e9, -1e9, -1e9],
    );
    let r = [Math.max(0, u[0]), Math.max(0, u[1]), Math.min(this.w, u[2]), Math.min(this.h, u[3])];
    if (r[2] <= r[0] || r[3] <= r[1]) r = [0, 0, 2, 2];
    const px = r.map((v) => Math.round(v * this.k)),
      sc = [px[0], px[1], px[2] - px[0], px[3] - px[1]] as const;
    this.dirty = true;
    g.disable(g.BLEND);
    g.disable(g.SCISSOR_TEST);
    this.pass('advect', V.b, { V: V.a, R, shift, dt });
    V.swap();
    const puff = new Float32Array(24);
    this.notes.slice(-6).forEach((n, i) => {
      const a = this.time - n.born;
      puff.set([n.hx, this.h - n.hy, Math.sin(n.seed * 3) * 260 * swirl, a < 0.18 ? 520 * swirl : 0], i * 4);
    });
    this.pass('force', V.b, { V: V.a, D: D.a, R, dt, T: this.time, gust: this.gust, P: puff, lift, swirl });
    V.swap();
    this.pass('div', B.a, { V: V.a });
    for (let i = 0; i < steps; i++) {
      this.pass('jacobi', Q.b, { Q: Q.a, B: B.a });
      Q.swap();
    }
    this.pass('project', V.b, { V: V.a, Q: Q.a });
    V.swap();
    this.pass('wind', N.a, { R, grid: [N.a.w, N.a.h], T: this.time });
    // What fell outside is wiped, so that nothing old comes back when the area grows
    g.bindFramebuffer(g.FRAMEBUFFER, D.b.f);
    g.clearColor(0, 0, 0, 0);
    g.clear(g.COLOR_BUFFER_BIT);
    g.enable(g.SCISSOR_TEST);
    g.scissor(...sc);
    this.pass('carry', D.b, { D: D.a, V: V.a, N: N.a, R, shift, dt, fine, soft, fade });
    D.swap();
    g.enable(g.BLEND);
    g.blendFunc(g.ONE, g.ONE);
    for (const n of this.notes) {
      const p = Math.max(0, Math.min(1, (this.time - n.born) / n.life)),
        p1 = Math.pow(p, 0.82);
      this.pass('emit', D.a, { ...this.uni(n), p0: n.p, p1, gain, dye: n.dye }, true);
      n.p = p1;
    }
    const C = palette[2];
    g.disable(g.SCISSOR_TEST);
    g.bindFramebuffer(g.FRAMEBUFFER, null);
    g.clear(g.COLOR_BUFFER_BIT);
    g.disable(g.BLEND);
    g.enable(g.SCISSOR_TEST);
    g.scissor(...sc);
    this.pass('smoke', null, {
      D: D.a,
      R,
      night: +night,
      C,
      tinted,
      hued: +hued,
      A0: this.tint(0),
      A1: this.tint(1),
      A2: this.tint(2),
    });
    g.enable(g.BLEND);
    g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA);
    for (const n of this.notes)
      this.pass('glyph', null, { ...this.uni(n), p1: n.p, night: +night, ink: n.ink ?? ink, C }, true);
    g.disable(g.SCISSOR_TEST);
    g.disable(g.BLEND);
    this.notes = this.notes.filter((n) => n.p < 1 || (this.free.push(n.tex), false));
  }
  /** A colour of the piece as ink: light colours are taken down until they can be read on paper */
  private tint(i: number): RGB {
    const c = this.lk.palette[i],
      l = c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11,
      k = this.lk.night ? 1 : Math.min(1, 0.36 / Math.max(l, 0.01)),
      m = l * k;
    return c.map((x) => Math.max(0, Math.min(1, m + (x * k - m) * 1.35))) as RGB;
  }
  private uni(n: Burning) {
    return {
      G: n.tex,
      gs: [n.w, n.h],
      seed: n.seed,
      ang: n.ang,
      box: [n.x, this.h - n.y - n.h, n.w, n.h],
      R: [this.w, this.h],
    };
  }
}
