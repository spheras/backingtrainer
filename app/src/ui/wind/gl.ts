import { REACH, type Cut } from './paper';
import type { Decal, Painter, Rect, Sheet, Stuff } from './painter';
import type { Room } from './light';

/**
 * The room, drawn by the graphics card. A sheet of paper is a net of points: the wind moves them, each one takes the light by how it leans, and
 * the same net pressed on the floor, away from the sun and more blurred the higher it is, is its shadow.
 */
const NX = 26,
  NY = 8,
  /** height of the eye over the floor, in pixels of the screen */ EYE = 1500;

const VIEW = `
precision highp float;
uniform vec2 uView;
vec4 seen(vec3 p){
  float k = ${EYE}.0 / (${EYE}.0 - p.z);
  vec2 s = (uView * .5 + (p.xy - uView * .5) * k) / uView * 2. - 1.;
  return vec4(s.x, -s.y, 0., 1.);
}`;
const SHEET_V = `${VIEW}
attribute vec2 a;
uniform vec4 uAt;     // x, y, height, turn
uniform vec2 uHalf;   // half of its size
uniform vec4 uAir;    // height of the wave, where it is, corners, how many waves
uniform vec2 uTilt;
uniform float uShade; // 1: its shadow
uniform float uBleed; // what the shadow adds around it
varying vec2 vUv; varying vec3 vN; varying vec3 vP; varying vec2 vPaper; varying float vH;
float lift(vec2 p){
  p = clamp(p, -1., 1.);
  float x = abs(p.x), w = sin(p.x * uAir.w + p.y * .8 - uAir.y) + .35 * sin(p.x * uAir.w * 2.1 - p.y * 1.3 - uAir.y * 1.7);
  float c = p.x * p.y > 0. ? 1. : .45;
  return uAir.x * (w + 1.) * (.4 + .6 * x) + uAir.z * (x * x * x * (.35 + .65 * p.y * p.y) * c + .12 * p.y * p.y);
}
vec3 at(vec2 p){
  vec3 q = vec3(p * uHalf, lift(p));
  float c = cos(uTilt.x), s = sin(uTilt.x);
  q = vec3(q.x, q.y * c - q.z * s, q.y * s + q.z * c);
  c = cos(uTilt.y); s = sin(uTilt.y);
  q = vec3(q.x * c + q.z * s, q.y, -q.x * s + q.z * c);
  c = cos(uAt.w); s = sin(uAt.w);
  return vec3(uAt.x + q.x * c - q.y * s, uAt.y + q.x * s + q.y * c, uAt.z + q.z);
}
void main(){
  vec2 b = a * (1. + uShade * uBleed / uHalf);
  vec3 p = at(b);
  vec2 e = vec2(b.x > 0. ? -.03 : .03, b.y > 0. ? -.06 : .06);
  vN = cross((at(b + vec2(e.x, 0.)) - p) * sign(e.x), (at(b + vec2(0., e.y)) - p) * sign(e.y));
  vH = p.z;
  if (uShade > .5) p = vec3(p.xy + vec2(.42, .7) * max(p.z, 0.) + vec2(1.5, 2.5), 0.);
  vP = p;
  vUv = a * .5 + .5;
  vPaper = a * uHalf;
  gl_Position = seen(p);
}`;
const LIGHT = `
uniform sampler2D uSun; uniform vec3 uSky; uniform vec3 uRay;
uniform vec2 uField; // the screen, in the picture of the light
float sun(vec2 p){ return texture2D(uSun, clamp(p / uField, .002, .998)).r; }`;
const SHEET_F = `
precision highp float;
varying vec2 vUv; varying vec3 vN; varying vec3 vP; varying vec2 vPaper; varying float vH;
uniform sampler2D uCut; uniform sampler2D uPaper;
uniform vec4 uLit; uniform vec4 uMix; // seed x, seed y, alpha, glow
${LIGHT}
void main(){
  vec3 t = texture2D(uCut, vUv, -.7).rgb;
  if (t.g < .02) discard;
  vec2 q = (vPaper + uMix.xy) / 560.;
  vec3 paper = texture2D(uPaper, q).rgb;
  float grain = dot(paper - texture2D(uPaper, q + vec2(.0016, .0022)).rgb, vec3(.6));
  vec3 n = normalize(vN);
  bool back = n.z < 0.;
  if (back) n = -n;
  // The core of the paper is whiter, and it is seen where it was torn
  float print = back ? 1. : smoothstep(.35, .75, t.b);
  vec3 c = mix(vec3(1., .985, .95), paper * vec3(1., .985, .955), print);
  vec2 l = (vUv - uLit.xy) / max(uLit.zw, vec2(.0001));
  float red = step(0., l.x) * step(l.x, 1.) * step(0., l.y) * step(l.y, 1.);
  c = mix(c, mix(vec3(.13, .095, .07), vec3(.80, .12, .06), red), t.r * (back ? .09 : .95));
  vec3 L = normalize(vec3(-.42, -.7, .95));
  float lean = max(dot(n, L), 0.) / L.z, m = sun(vP.xy - vec2(.42, .7) * vP.z);
  vec3 lit = uSky * (.8 + .2 * n.z + .16 * (n.x * -.4 + n.y * -.7)) + uRay * m * lean;
  c *= lit * (1. + grain * (.5 + .8 * m));
  // Against the light, thin paper lets some through
  c += uRay * m * .05 * (1. - n.z);
  c += uMix.w * vec3(.20, .12, .03);
  float a = smoothstep(.12, .6, t.g) * uMix.z;
  gl_FragColor = vec4(c * a, a);
}`;
const SHADE_F = `
precision highp float;
varying vec2 vUv; varying vec3 vP; varying float vH;
uniform sampler2D uCut; uniform vec4 uMix;
${LIGHT}
void main(){
  vec2 s = texture2D(uCut, vUv).rg;
  float h = max(vH, 0.), m = sun(vP.xy);
  float a = mix(s.r, s.g, smoothstep(2., 60., h));
  // In the shade there is hardly any, only where the paper touches
  a *= mix(.3 * exp(-h / 26.), .66 * (.35 + .65 * exp(-h / 190.)), m);
  a *= uMix.z;
  gl_FragColor = vec4(vec3(.055, .028, .012) * a, a);
}`;
const FLAT_V = `${VIEW}
attribute vec2 a;
uniform vec4 uAt; uniform vec2 uHalf;
varying vec2 vUv; varying vec2 vP;
void main(){
  float c = cos(uAt.w), s = sin(uAt.w); vec2 q = a * uHalf;
  vP = vec2(uAt.x + q.x * c - q.y * s, uAt.y + q.x * s + q.y * c);
  vUv = a * .5 + .5;
  gl_Position = seen(vec3(vP, 0.));
}`;
/** What: 0, the floor; 1, the cloth of the folder; 2, a drawing on something; 3, the shadow of the folder */
const FLAT_F = `
precision highp float;
varying vec2 vUv; varying vec2 vP;
uniform sampler2D uTex; uniform float uWhat; uniform vec2 uHalf; uniform vec4 uMix; uniform vec2 uView;
${LIGHT}
float box(vec2 p, vec2 b, float r){ vec2 d = abs(p) - b + r; return length(max(d, 0.)) + min(max(d.x, d.y), 0.) - r; }
void main(){
  float m = sun(vP);
  vec3 lit = uSky + uRay * m;
  if (uWhat < .5) {
    vec2 p = vP - uView * .5; p = vec2(p.x * .9986 + p.y * .0523, p.y * .9986 - p.x * .0523);
    vec3 w = texture2D(uTex, p / 660. + vec2(.13, .31)).rgb;
    // Seen from above, the corners of the room are darker
    vec2 v = vP / uView - .5; float d = 1. - .5 * dot(v, v);
    w = mix(vec3(dot(w, vec3(.4, .45, .15))), w, .74);
    gl_FragColor = vec4((w * w * .95 + w * .2) * lit * d + uRay * m * .018, 1.);
  } else if (uWhat < 1.5) {
    vec2 p = (vUv - .5) * 2. * uHalf; float d = box(p, uHalf, 7.);
    vec3 w = texture2D(uTex, p / 420.).rgb;
    // Its corners have leather
    vec2 q = uHalf - abs(p); float k = smoothstep(.6, -.6, q.x + q.y - 34.);
    w = mix(w * .92, vec3(.30, .17, .10) * (.86 + .5 * w.g), k);
    w *= 1. - .3 * smoothstep(3.2, .4, abs(q.x + q.y - 35.));
    float up = clamp(-(p.x + p.y * 1.6) / (abs(p.x) + abs(p.y) * 1.6 + 1.), -1., 1.);
    w *= 1. + .5 * up * smoothstep(-2.6, -.6, d) - .18 * smoothstep(-9., -3., d);
    float a = smoothstep(.6, -.6, d);
    gl_FragColor = vec4(w * lit * a, a);
  } else if (uWhat < 2.5) {
    vec4 t = texture2D(uTex, vUv);
    float a = uMix.z * smoothstep(0., .012, uMix.x - vUv.x);
    gl_FragColor = vec4(t.rgb * min(lit * 1.02, vec3(1.15)), t.a) * a;
  } else {
    vec2 p = (vUv - .5) * 2. * uHalf; float d = box(p, uHalf - 30., 9.);
    float a = smoothstep(26., -8., d) * mix(.42, .8, m);
    gl_FragColor = vec4(vec3(.05, .025, .01) * a, a);
  }
}`;

type Names = Record<string, WebGLUniformLocation | null>;
interface Program {
  p: WebGLProgram;
  u: Names;
}
export class Gl implements Painter {
  private gl: WebGLRenderingContext;
  private sheet: Program;
  private shade: Program;
  private flat: Program;
  private net: WebGLBuffer;
  private order: WebGLBuffer;
  private many = 0;
  private quad: WebGLBuffer;
  private made = new Map<object, WebGLTexture>();
  private sun: WebGLTexture;
  private W = 1;
  private H = 1;
  private k = 1;
  private room: Room = { sky: [1, 1, 1], sun: [0, 0, 0] };
  /** the newer one can make smaller copies of a picture of any size: without them, staffs seen small are broken lines */ private two: boolean;

  /** Throws if there is no way */
  constructor(
    readonly el: HTMLCanvasElement,
    private stuff: Stuff,
  ) {
    const o: WebGLContextAttributes = {
        alpha: false,
        antialias: true,
        powerPreference: 'low-power',
        failIfMajorPerformanceCaveat: false,
      },
      two = el.getContext('webgl2', o) as unknown as WebGLRenderingContext | null,
      gl = two ?? el.getContext('webgl', o);
    if (!gl) throw new Error('There is no graphics card to draw with');
    this.gl = gl;
    this.two = !!two;
    this.sheet = this.program(SHEET_V, SHEET_F);
    this.shade = this.program(SHEET_V, SHADE_F);
    this.flat = this.program(FLAT_V, FLAT_F);
    const p: number[] = [],
      t: number[] = [];
    for (let j = 0; j <= NY; j++) for (let i = 0; i <= NX; i++) p.push((i / NX) * 2 - 1, (j / NY) * 2 - 1);
    for (let j = 0; j < NY; j++)
      for (let i = 0; i < NX; i++) {
        const a = j * (NX + 1) + i;
        t.push(a, a + 1, a + NX + 1, a + 1, a + NX + 2, a + NX + 1);
      }
    this.net = this.buffer(gl.ARRAY_BUFFER, new Float32Array(p));
    this.order = this.buffer(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(t));
    this.many = t.length;
    this.quad = this.buffer(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]));
    for (const x of [stuff.floor, stuff.cloth, stuff.paper]) this.texture(x, true);
    this.sun = gl.createTexture()!;
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  }
  private program(v: string, f: string): Program {
    const gl = this.gl,
      p = gl.createProgram()!;
    for (const [type, src] of [
      [gl.VERTEX_SHADER, v],
      [gl.FRAGMENT_SHADER, f],
    ] as const) {
      const s = gl.createShader(type)!;
      gl.shaderSource(s, src);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS) && !gl.isContextLost())
        throw new Error(gl.getShaderInfoLog(s) ?? 'shader');
      gl.attachShader(p, s);
      gl.deleteShader(s);
    }
    gl.bindAttribLocation(p, 0, 'a');
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost())
      throw new Error(gl.getProgramInfoLog(p) ?? 'program');
    const u: Names = {};
    for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) {
      const n = gl.getActiveUniform(p, i)!.name;
      u[n] = gl.getUniformLocation(p, n);
    }
    return { p, u };
  }
  private buffer(kind: number, d: BufferSource) {
    const gl = this.gl,
      b = gl.createBuffer()!;
    gl.bindBuffer(kind, b);
    gl.bufferData(kind, d, gl.STATIC_DRAW);
    return b;
  }
  private texture(x: HTMLImageElement | HTMLCanvasElement, tile = false, clear = false): WebGLTexture {
    const had = this.made.get(x);
    if (had) return had;
    const gl = this.gl,
      t = gl.createTexture()!,
      small = this.two || tile; // the tiles are 1024 by 1024: that any card can
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, clear);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, x);
    if (small) gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, small ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    for (const s of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T])
      gl.texParameteri(gl.TEXTURE_2D, s, tile ? gl.REPEAT : gl.CLAMP_TO_EDGE);
    this.made.set(x, t);
    return t;
  }
  size(w: number, h: number, k: number) {
    [this.W, this.H, this.k] = [w, h, k];
    this.el.width = Math.round(w * k);
    this.el.height = Math.round(h * k);
    this.gl.viewport(0, 0, this.el.width, this.el.height);
  }
  light(sun: HTMLCanvasElement, room: Room) {
    const gl = this.gl;
    this.room = room;
    gl.activeTexture(gl.TEXTURE1);
    gl.bindTexture(gl.TEXTURE_2D, this.sun);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, sun);
    for (const f of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER])
      gl.texParameteri(gl.TEXTURE_2D, f, gl.LINEAR);
    for (const s of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T])
      gl.texParameteri(gl.TEXTURE_2D, s, gl.CLAMP_TO_EDGE);
    gl.activeTexture(gl.TEXTURE0);
  }
  private use({ p, u }: Program) {
    const gl = this.gl;
    gl.useProgram(p);
    gl.uniform2f(u.uView, this.W, this.H);
    const D = Math.max(this.W, this.H);
    gl.uniform2f(u.uField, D, D);
    gl.uniform3fv(u.uSky, this.room.sky);
    gl.uniform3fv(u.uRay, this.room.sun);
    gl.uniform1i(u.uSun, 1);
    return u;
  }
  private flatly(what: number, r: Rect & { rot?: number }, t: WebGLTexture | null, mix = [1, 0, 1, 0]) {
    const gl = this.gl,
      u = this.use(this.flat);
    gl.bindBuffer(gl.ARRAY_BUFFER, this.quad);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    if (t) gl.bindTexture(gl.TEXTURE_2D, t);
    gl.uniform1i(u.uTex, 0);
    gl.uniform1f(u.uWhat, what);
    gl.uniform4f(u.uAt, r.x + r.w / 2, r.y + r.h / 2, 0, r.rot ?? 0);
    gl.uniform2f(u.uHalf, r.w / 2, r.h / 2);
    gl.uniform4fv(u.uMix, mix);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  }
  floor() {
    this.flatly(0, { x: 0, y: 0, w: this.W, h: this.H }, this.texture(this.stuff.floor, true));
  }
  board(r: Rect) {
    this.flatly(3, { x: r.x - 26, y: r.y - 18, w: r.w + 60, h: r.h + 56 }, null);
    this.flatly(1, r, this.texture(this.stuff.cloth, true));
  }
  decal(d: Decal) {
    this.flatly(2, d, this.texture(d.of, false, true), [d.upto ?? 1, 0, d.alpha ?? 1, 0]);
  }
  clip(r?: Rect) {
    const gl = this.gl,
      k = this.k;
    if (!r) return gl.disable(gl.SCISSOR_TEST);
    gl.enable(gl.SCISSOR_TEST);
    gl.scissor(r.x * k, (this.H - r.y - r.h) * k, r.w * k, r.h * k);
  }
  sheets(l: Sheet[]) {
    const gl = this.gl;
    gl.bindBuffer(gl.ARRAY_BUFFER, this.net);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.order);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    // Each one with its shadow, which also falls on those below
    for (const s of l)
      for (const shade of [true, false]) {
        const u = this.use(shade ? this.shade : this.sheet),
          { w, h, pad, seed } = s.cut;
        gl.bindTexture(gl.TEXTURE_2D, this.texture(shade ? s.cut.shade : s.cut.mask));
        gl.uniform1i(u.uCut, 0);
        gl.uniform4f(u.uAt, s.x, s.y, s.z, s.rot);
        gl.uniform2f(u.uHalf, (w / 2 + pad) * s.scale, (h / 2 + pad) * s.scale);
        gl.uniform4f(u.uAir, s.wave, s.phase, s.curl, Math.min(4.6, 1.5 + w / h));
        gl.uniform2f(u.uTilt, s.pitch, s.roll);
        gl.uniform1f(u.uShade, shade ? 1 : 0);
        gl.uniform1f(u.uBleed, shade ? REACH * s.scale : 0);
        gl.uniform4f(u.uMix, seed * 131, seed * 57, s.alpha, s.glow);
        if (!shade) {
          gl.activeTexture(gl.TEXTURE2);
          gl.bindTexture(gl.TEXTURE_2D, this.texture(this.stuff.paper, true));
          gl.activeTexture(gl.TEXTURE0);
          gl.uniform1i(u.uPaper, 2);
          const W = w + 2 * pad,
            H = h + 2 * pad,
            b = s.lit;
          if (b)
            gl.uniform4f(u.uLit, (pad + b[0] * w) / W, (pad + b[1] * h) / H, (b[2] * w) / W, (b[3] * h) / H);
          else gl.uniform4f(u.uLit, -9, -9, 0.001, 0.001);
        }
        gl.drawElements(gl.TRIANGLES, this.many, gl.UNSIGNED_SHORT, 0);
      }
  }
  drop(c: Cut | HTMLCanvasElement) {
    for (const x of 'mask' in c ? [c.mask, c.shade] : [c]) {
      const t = this.made.get(x);
      if (t) this.gl.deleteTexture(t);
      this.made.delete(x);
    }
  }
  end() {
    this.gl.getExtension('WEBGL_lose_context')?.loseContext();
    this.made.clear();
  }
}
