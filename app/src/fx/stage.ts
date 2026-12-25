import type { Ambience } from '../core/types'

/**
 * Backdrop and particles behind the score. One full-screen shader, plus sparks that are written once with their
 * birth time: the graphics chip works out the whole flight, so the main thread stays free for the cursor.
 */
const FS = `precision highp float;uniform vec2 R;uniform float T,E,K;uniform vec4 P[8];uniform vec3 A,B,C;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float f(vec2 p){float a=.5,v=0.;for(int i=0;i<4;i++){v+=a*n(p);p=p*2.03+vec2(17.,9.);a*=.5;}return v;}
void main(){vec2 u=gl_FragCoord.xy/R.y;float t=T*.045;vec2 q=vec2(f(u*1.5+t),f(u*1.5+vec2(5.2,1.3)-t));float v=f(u*1.3+q*1.7+vec2(t*.6,0.));

if(K>.5){vec2 e=gl_FragCoord.xy/R-.5;float s=.13*smoothstep(.42,.72,v)+.20*smoothstep(.10,.55,dot(e,e)),m=.17*smoothstep(.45,.8,q.x)*smoothstep(.05,.4,dot(e,e));vec4 o=vec4(vec3(.24,.15,.07)*s,s);o=vec4(B*m,m)+o*(1.-m);
for(int i=0;i<8;i++){float a=T-P[i].z;if(a<0.||a>3.2)continue;float d=distance(gl_FragCoord.xy,P[i].xy)/R.y,k=1.-a/3.2;k*=k;float w=.012+.03*a,g=k*(.25*exp(-pow((d-a*.20)/w,2.))+.17*exp(-d*d/(.003+.012*a)));o=vec4(mix(C,B,P[i].w*.6)*g,g)+o*(1.-g);}
gl_FragColor=o;return;}
vec3 c=mix(A*.6,A*1.2,smoothstep(.2,.7,v));c=mix(c,B*.62,smoothstep(.45,.9,q.x)*.55);c+=C*.30*pow(max(0.,v-.42),2.)*(1.+3.*E);c*=.72+.28*gl_FragCoord.y/R.y;
for(int i=0;i<8;i++){float a=T-P[i].z;if(a<0.||a>3.2)continue;float d=distance(gl_FragCoord.xy,P[i].xy)/R.y,k=1.-a/3.2;k*=k;float w=.014+.03*a;
c+=mix(B,C,P[i].w)*k*(.15*exp(-pow((d-a*.20)/w,2.))+.10*exp(-d*d/(.004+.012*a)));}
float l=dot(c,vec3(.3,.59,.11));c*=min(1.,.24/max(l,.001));c+=(h(gl_FragCoord.xy+fract(T))-.5)/160.;gl_FragColor=vec4(c,1.);}`
// kinds: 0 drifting dust of a note, 1 firework, 2 rising spark, 3 fades in and out in place (ambience), 4 falls swaying
const VS = `attribute vec4 A,B;uniform vec2 R;uniform float T,Z;varying vec3 V;void main(){float a=T-B.x,l=a/B.y;V=vec3(0.);gl_Position=vec4(9.,9.,0.,1.);gl_PointSize=1.;if(a<0.||l>1.||B.y<=0.)return;
float k=floor(B.w),d=(1.-exp(-2.2*a))/2.2;vec2 p=A.xy+A.zw*(k>2.5?a:d);
if(k<.5)p+=vec2(sin(p.y*.021+a*2.3+B.x*7.),cos(p.x*.017+a*1.9))*a*a*Z*9.;else if(k<1.5)p.y-=Z*34.*a*a;else if(k>3.5)p.x+=sin(a*1.3+B.x*9.)*22.*Z;else if(k>2.5)p+=vec2(sin(a*.9+B.x*5.),cos(a*.7+B.x*3.))*14.*Z;
float f=k>2.5?sin(3.1416*l)*(.55+.45*sin(a*2.6+B.x*31.)):k>1.5?1.-l:pow(1.-l,1.4);if(k>3.5)f=min(1.,4.*(1.-l))*min(1.,a*2.);
V=vec3(fract(B.w),max(0.,f),k);gl_Position=vec4(p/R*2.-1.,0.,1.);gl_PointSize=B.z*1.5*Z*(k>2.5?1.:(.45+.55*f)*(1.+.25*sin(a*30.+B.x*50.)*step(.5,k)*step(k,1.5)));}`
const FP = `precision mediump float;varying vec3 V;uniform vec3 H[4];uniform float K;void main(){float r=length(gl_PointCoord-.5)*2.;if(r>1.)discard;float g=exp(-r*r*(V.z>3.5?2.6:5.));float h=V.x*4.;
vec3 k=h<1.?mix(H[0],H[1],smoothstep(.7,1.,h)):h<2.?mix(H[1],H[2],smoothstep(.7,1.,h-1.)):h<3.?mix(H[2],H[3],smoothstep(.7,1.,h-2.)):H[3];if(K>.5){float o=min(1.,(V.z>2.5?.4*g:smoothstep(1.,.35,r)*.8)*V.y);gl_FragColor=vec4(k*o,o);return;}gl_FragColor=vec4((k*g+vec3(.85)*exp(-r*r*28.)*step(V.z,3.5))*V.y,1.);}`

const MAX = 8000
type RGB = [number, number, number]
export const rgb = (h: string): RGB => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255) as RGB
const mix = (a: RGB, b: RGB, k: number) => a.map((x, i) => x + (b[i] - x) * k) as RGB
const rnd = (a: number, b: number) => a + Math.random() * (b - a)

export class Stage {
  private g: WebGLRenderingContext; private back: WebGLProgram; private dots: WebGLProgram
  private quad: WebGLBuffer; private buf: WebGLBuffer; private U: Record<string, WebGLUniformLocation | null> = {}
  private data = new Float32Array(MAX * 8).fill(-99); private at = 0; private sent = 0
  private rip = new Float32Array(32).fill(-99); private ri = 0
  private w = 0; private h = 0; private scale = 0.6; private raf = 0; private born = performance.now(); private last = 0; private slow = 0; private frames = 0
  private A: RGB = [0, 0, 0]; private B: RGB = [0, 0, 0]; private C: RGB = [0, 0, 0]; private nextAmb = 0
  level: 1 | 2 = 1; /** Ink on paper instead of light in the dark */ paper = false; energy = 0.2; ambience: Ambience = 'none'; quality = 1; lost = false
  onQuality: (q: number) => void = () => {}

  static make(cv: HTMLCanvasElement): Stage | null {
    const g = cv.getContext('webgl', { alpha: true, antialias: false, depth: false, powerPreference: 'low-power' })
    if (!g) return null
    try { return new Stage(cv, g) } catch (e) { console.warn('Sin efectos:', e); return null }
  }
  private constructor(private cv: HTMLCanvasElement, g: WebGLRenderingContext) {
    this.g = g; this.back = this.program('attribute vec2 A;void main(){gl_Position=vec4(A,0,1);}', FS); this.dots = this.program(VS, FP)
    this.quad = g.createBuffer()!; g.bindBuffer(g.ARRAY_BUFFER, this.quad); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW)
    this.buf = g.createBuffer()!; g.bindBuffer(g.ARRAY_BUFFER, this.buf); g.bufferData(g.ARRAY_BUFFER, this.data, g.DYNAMIC_DRAW)
    for (const n of ['R', 'T', 'E', 'P[0]', 'A', 'B', 'C', 'K']) this.U['b' + n] = g.getUniformLocation(this.back, n)
    for (const n of ['R', 'T', 'Z', 'H[0]', 'K']) this.U['d' + n] = g.getUniformLocation(this.dots, n)
    cv.addEventListener('webglcontextlost', e => { e.preventDefault(); this.lost = true; this.stop() })
  }
  private program(vs: string, fs: string) {
    const g = this.g, p = g.createProgram()!
    for (const [t, c] of [[g.VERTEX_SHADER, vs], [g.FRAGMENT_SHADER, fs]] as const) { const o = g.createShader(t)!; g.shaderSource(o, c); g.compileShader(o); if (!g.getShaderParameter(o, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(o) ?? 'shader'); g.attachShader(p, o) }
    g.bindAttribLocation(p, 0, 'A'); g.bindAttribLocation(p, 1, 'B'); g.linkProgram(p); if (!g.getProgramParameter(p, g.LINK_STATUS)) throw new Error(g.getProgramInfoLog(p) ?? 'link'); return p
  }
  palette(p: [string, string, string], amb: Ambience) { this.A = mix(rgb(p[0]), [0.02, 0.05, 0.08], 0.35); this.B = rgb(p[1]); this.C = rgb(p[2]); this.ambience = amb }
  /** Size in CSS pixels */
  size(w: number, h: number) { this.w = w; this.h = h; this.apply() }
  private apply() { this.scale = (this.level === 2 ? 0.8 : 0.55) * this.quality; this.cv.width = Math.max(1, Math.round(this.w * this.scale)); this.cv.height = Math.max(1, Math.round(this.h * this.scale)); this.g.viewport(0, 0, this.cv.width, this.cv.height) }
  setLevel(l: 1 | 2) { this.level = l; this.apply(); this.clear() }
  now() { return (performance.now() - this.born) / 1000 }
  clear() { this.data.fill(-99); this.rip.fill(-99); this.sent = this.at = 0; this.nextAmb = 0; const g = this.g; g.bindBuffer(g.ARRAY_BUFFER, this.buf); g.bufferSubData(g.ARRAY_BUFFER, 0, this.data) }
  start() { if (!this.raf && !this.lost) { this.last = 0; this.frames = this.slow = 0; const f = (t: number) => { this.raf = requestAnimationFrame(f); this.draw(t) }; this.raf = requestAnimationFrame(f) } }
  stop() { cancelAnimationFrame(this.raf); this.raf = 0 }
  dispose() { this.stop(); this.g.getExtension('WEBGL_lose_context')?.loseContext() }

  private spark(x: number, y: number, vx: number, vy: number, born: number, life: number, size: number, hue: number, kind: number) {
    const s = this.scale; this.data.set([x * s, (this.h - y) * s, vx * s, vy * s, born, life, size, kind + Math.min(0.999, Math.max(0, hue))], this.at * 8); this.at = (this.at + 1) % MAX
  }
  /** A ring of light from the note that has just sounded */
  ripple(x: number, y: number, warm: number) { this.rip.set([x * this.scale, (this.h - y) * this.scale, this.now(), warm], this.ri * 4); this.ri = (this.ri + 1) % 8 }
  /** The written note breaks up and drifts back, away from what is still to be read */
  burst(x0: number, x1: number, y0: number, y1: number, hue: number) {
    const n = Math.round(90 * this.quality), t = this.now()
    for (let i = 0; i < n; i++) this.spark(rnd(x0, x1), rnd(y0, y1), rnd(-150, 25), rnd(-20, 130), t + rnd(0, 0.12), rnd(0.9, 2.4), rnd(4, 13), hue + rnd(-0.06, 0.06), 0)
  }
  /** A note of the band, rising from the bottom edge exactly when it is heard */
  rise(at: number, midi: number, long: boolean) {
    const x = this.w * (0.04 + (0.92 * (midi - 30)) / 66), n = Math.round((long ? 6 : 8) * this.quality)
    for (let i = 0; i < n; i++) this.spark(x + rnd(-5, 5), this.h + 4, rnd(-18, 18), rnd(120, long ? 300 : 460), this.now() + at + i * 0.025, rnd(1.1, 2.2), rnd(5, long ? 14 : 9), (midi % 12) / 12, 2)
  }
  firework(at: number, count = 3) {
    for (let j = 0; j < count; j++) {
      const x = this.w * rnd(0.12, 0.88), y = this.h * rnd(0.12, 0.5), t = this.now() + at + j * 0.24, hue = Math.random(), r = Math.min(this.w, this.h) * rnd(0.55, 0.95)
      for (let i = 0; i < 26; i++) this.spark(x + rnd(-1.5, 1.5), y + (this.h - y) * (1 - i / 25), 0, 0, t - 0.9 * (1 - i / 25), 0.45, rnd(3, 6), 0.02, 2)
      for (let i = 0; i < 170 * this.quality; i++) { const a = Math.random() * 6.283, v = r * Math.sqrt(Math.random()) * rnd(0.85, 1.1); this.spark(x, y, Math.cos(a) * v, Math.sin(a) * v, t, rnd(1.2, 2.6), rnd(4, 9), i % 5 ? hue : hue + 0.25, 1) }
    }
  }
  private ambient(t: number) {
    const k = this.ambience, w = this.w, h = this.h; if (k === 'none' || t < this.nextAmb) return
    const every = { fireflies: 0.35, stars: 0.16, snow: 0.09, petals: 0.3, bubbles: 0.3, confetti: 0.2, sparks: 0.14 }[k] * (900 / Math.max(500, w)) / this.quality; this.nextAmb = t + every
    if (k === 'fireflies') this.spark(rnd(0, w), rnd(h * 0.2, h), rnd(-8, 8), rnd(-4, 10), t, rnd(4, 8), rnd(6, 11), rnd(0, 0.15), 3)
    if (k === 'stars') this.spark(rnd(0, w), rnd(0, h), 0, 0, t, rnd(2.5, 6), rnd(2.5, 6), Math.random() < 0.8 ? 0 : 0.3, 3)
    if (k === 'snow') this.spark(rnd(-40, w), -8, rnd(-6, 14), -rnd(26, 60), t, h / 40, rnd(4, 10), 0.99, 4)
    if (k === 'petals') this.spark(rnd(-40, w), -8, rnd(4, 26), -rnd(24, 46), t, h / 32, rnd(6, 12), rnd(0.4, 0.7), 4)
    if (k === 'bubbles') this.spark(rnd(0, w), h + 8, rnd(-6, 6), rnd(28, 64), t, rnd(5, 10), rnd(6, 16), rnd(0.2, 0.9), 3)
    if (k === 'confetti') this.spark(rnd(0, w), -8, rnd(-10, 10), -rnd(40, 80), t, h / 55, rnd(5, 9), Math.random(), 4)
    if (k === 'sparks') this.spark(rnd(0, w), h + 4, rnd(-16, 16), rnd(60, 160), t, rnd(1.6, 3.6), rnd(3, 6), rnd(0, 0.2), 2)
  }
  private draw(ms: number) {
    if (this.lost) return
    // Too many long frames: lower the resolution before anybody notices, and at the end give the particles up
    if (this.last) { const d = ms - this.last; this.frames++; if (d > 26) this.slow++; if (this.frames === 150) { if (this.slow > 22 && this.quality > 0.4) { this.quality = this.quality > 0.8 ? 0.7 : 0.4; this.apply(); this.onQuality(this.quality) } this.frames = this.slow = 0 } }
    this.last = ms
    const g = this.g, t = this.now(), U = this.U; if (this.level === 2) this.ambient(t)
    g.useProgram(this.back); g.bindBuffer(g.ARRAY_BUFFER, this.quad); g.enableVertexAttribArray(0); g.disableVertexAttribArray(1); g.vertexAttribPointer(0, 2, g.FLOAT, false, 0, 0)
    g.uniform2f(U.bR, this.cv.width, this.cv.height); g.uniform1f(U.bT, t); g.uniform1f(U.bK, +this.paper); g.uniform1f(U.bE, this.energy); g.uniform4fv(U['bP[0]'], this.rip); g.uniform3fv(U.bA, this.A); g.uniform3fv(U.bB, this.B); g.uniform3fv(U.bC, this.C); g.drawArrays(g.TRIANGLES, 0, 3)
    if (this.level !== 2) return
    g.useProgram(this.dots); g.bindBuffer(g.ARRAY_BUFFER, this.buf)
    if (this.sent !== this.at) { if (this.at < this.sent) { g.bufferSubData(g.ARRAY_BUFFER, this.sent * 32, this.data.subarray(this.sent * 8)); this.sent = 0 } if (this.at > this.sent) g.bufferSubData(g.ARRAY_BUFFER, this.sent * 32, this.data.subarray(this.sent * 8, this.at * 8)); this.sent = this.at }
    g.enableVertexAttribArray(1); g.vertexAttribPointer(0, 4, g.FLOAT, false, 32, 0); g.vertexAttribPointer(1, 4, g.FLOAT, false, 32, 16)
    g.uniform2f(U.dR, this.cv.width, this.cv.height); g.uniform1f(U.dT, t); g.uniform1f(U.dK, +this.paper); g.uniform1f(U.dZ, this.scale)
    const ink = (c: RGB) => this.paper ? mix(c, [0.16, 0.08, 0.1], 0.28) : c
    g.uniform3fv(U['dH[0]'], new Float32Array([this.C, mix(this.B, [1, 1, 1], this.paper ? 0 : 0.25), mix(this.C, [1, 0.35, 0.45], 0.6), mix(this.B, [0.85, 0.8, 1], this.paper ? 0.2 : 0.6)].flatMap(ink)))
    g.enable(g.BLEND); g.blendFunc(g.ONE, this.paper ? g.ONE_MINUS_SRC_ALPHA : g.ONE); g.drawArrays(g.POINTS, 0, MAX); g.disable(g.BLEND)
  }
}
