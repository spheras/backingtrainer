import {
  AdditiveBlending,
  BufferAttribute,
  BufferGeometry,
  CanvasTexture,
  type Color,
  Color as Tone,
  CylinderGeometry,
  DataTexture,
  DoubleSide,
  EquirectangularReflectionMapping,
  ExtrudeGeometry,
  FloatType,
  Fog,
  FramebufferTexture,
  Group,
  InstancedBufferAttribute,
  InstancedMesh,
  LatheGeometry,
  LinearFilter,
  LinearSRGBColorSpace,
  type Material,
  Matrix4,
  Mesh,
  MeshBasicMaterial,
  MeshStandardMaterial,
  NeutralToneMapping,
  type Object3D,
  PerspectiveCamera,
  PlaneGeometry,
  PMREMGenerator,
  Points,
  RepeatWrapping,
  RGBAFormat,
  Scene,
  ShaderMaterial,
  Shape,
  SphereGeometry,
  SRGBColorSpace,
  Texture,
  TorusGeometry,
  Vector2,
  Vector3,
  WebGLRenderer,
} from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { times, TOP, type Gem, type Run } from '../../core/hero';
import { bring } from '../wind/stuff';
import wood from '../../assets/floor.webp';
import env from '../../assets/rain/env.webp';
import theatre from '../../assets/rain/theatre.glb?url';
import theatreLight from '../../assets/rain/theatre-light.glb?url';
import { hole, Shards } from './crush';
import { beam, dial, lying, plume, trail, TUBE } from './energy';
import { figure } from './figure';
import { toned, written, type Look, type Road } from './road';

/**
 * The theatre of the rain of notes. The road is the neck of an instrument, lacquered, with a string for each lane and a fret on each beat, and it goes
 * through the hall towards the stage, with the great composers in the boxes. The hall is one bay that is repeated (tools/blender/theatre.py) with its light
 * already worked out: there are no lamps in the scene, only how much there is of each light. What shines on the floor is the whole hall drawn again,
 * upside down, under boards that let it through.
 *
 * It is a lot for a tablet, so there are steps (`RUNGS`), and each device is on the one that it can go up to: it is tried before the music (`warm`), and if
 * even so it cannot keep up, it goes down. In the last ones the hall stands still: it is photographed twice, dark and lit, and only the road is drawn.
 *
 * Metres. The eye is at x = 0 and looks straight ahead, towards −z, and the picture is moved up and down as in the cameras of architects: columns stay upright.
 */
export interface Cast {
  /** in the boxes */ people: string[];
  /** on the stage: whoever wrote it, or the picture of the work */ star?: string;
}
/** What the user wants: that the app chooses, or the hall always moving or always still */
export type Pace = 'auto' | 'moving' | 'still';
interface Rung {
  /** pixels of the canvas for each one of the page, at the most */ dots: number;
  /** the mesh of few triangles; the reflection always has it */ light?: boolean;
  mirror?: boolean;
  still?: boolean;
}
const RUNGS: Rung[] = [
    { dots: 2, mirror: true },
    { dots: 1.5, mirror: true, light: true },
    { dots: 1.25, light: true },
    { dots: 1.5, still: true },
    { dots: 1, still: true },
  ],
  STILL = 3,
  /** milliseconds that a picture may take when it is tried, one at a time: a phone gets hot, and then it is slower */ LIMIT =
    matchMedia('(pointer: coarse)').matches ? 11 : 13,
  /** over this, not even the still one: the road is drawn flat */ TOO_MUCH = 34;
const /** length of a bay */ BAY = 7,
  /** from the middle to the walls */ SIDE = 5.7,
  /** the stage */ END = 37,
  /** from the eye to where the notes are tapped */ NEAR = 6.4,
  /** metres in a second */ SPEED = 6.4,
  /** in a box */ SEATS = [
    [1.0, 0.95],
    [4.5, 0.7],
  ],
  /** of each side of a bay: sconces on its column */ GLOBES = [
    [-3.86, 4.28, 0.8],
    [-3.5, 4.44, 0.94],
    [-3.14, 4.28, 0.8],
  ],
  /** the faces are in one picture, in rows of */ ROW = 4,
  /** the light of the photograph of the hall in the dark */ DARK = 0.1,
  WARM = new Tone('#ffb45c'),
  HOT = new Tone('#ffe3b0');

type U<T> = { value: T };
/** What all the shaders look at */
interface Shared {
  /** how much there is of each light: from everywhere, walls, chandeliers */ uLight: U<Vector3>;
  uHaze: U<Color>;
  uTravel: U<number>;
  uTime: U<number>;
  uPixels: U<number>;
}

const canvas = (w: number, h = w) => {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  return [c, c.getContext('2d')!] as const;
};
const mixed = (a: string, b: string, k: number) => new Tone(a).lerp(new Tone(b), k);

/** The theatre in which everything is reflected: a real one, very small */
async function surroundings(gl: WebGLRenderer) {
  const i = await bring(env),
    [, c] = canvas(i.width, i.height);
  c.drawImage(i, 0, 0);
  const d = c.getImageData(0, 0, i.width, i.height).data,
    f = new Float32Array(d.length);
  for (let k = 0; k < d.length; k++) f[k] = k % 4 === 3 ? 1 : (d[k] / 255) ** 4 * 16;
  const t = new DataTexture(f, i.width, i.height, RGBAFormat, FloatType);
  t.mapping = EquirectangularReflectionMapping;
  t.colorSpace = LinearSRGBColorSpace;
  t.minFilter = t.magFilter = LinearFilter;
  t.flipY = true;
  t.needsUpdate = true;
  const p = new PMREMGenerator(gl),
    out = p.fromEquirectangular(t);
  p.dispose();
  t.dispose();
  return out;
}

/** A material whose light comes in the corners of the mesh */
function lit(m: MeshStandardMaterial, u: Shared, shine = 1) {
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec4 baked; varying vec3 vBaked;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvBaked = baked.rgb * baked.rgb;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vBaked; uniform vec3 uLight;')
      .replace(
        '#include <lights_fragment_end>',
        `#include <lights_fragment_end>
        vec3 lamps = vBaked.r * uLight.x * vec3(.72, .84, 1.12) + vBaked.g * uLight.y * vec3(1.2, .78, .42) + vBaked.b * uLight.z * vec3(1.14, .93, .68);
        lamps /= 1. + .42 * dot(lamps, vec3(.33));
        reflectedLight.indirectDiffuse = diffuseColor.rgb * lamps;
        reflectedLight.indirectSpecular *= ${shine.toFixed(2)} * (lamps + .02);`,
      );
  };
  m.customProgramCacheKey = () => `lit${shine}`;
  return m;
}

/** The hall that stands still: between its two photographs, and at the end towards the one of the stage */
function photograph() {
  const m = new Mesh(
    new PlaneGeometry(2, 2),
    new ShaderMaterial({
      uniforms: {
        uDark: { value: null as Texture | null },
        uFull: { value: null as Texture | null },
        uEnd: { value: null as Texture | null },
        /** how much light there is */ uLit: { value: 0 },
        uNear: { value: 0 },
      },
      depthTest: false,
      depthWrite: false,
      vertexShader: `varying vec2 vP; void main(){ vP = uv; gl_Position = vec4(position.xy, 0., 1.); }`,
      fragmentShader: `varying vec2 vP; uniform sampler2D uDark; uniform sampler2D uFull; uniform sampler2D uEnd; uniform float uLit; uniform float uNear;
        void main(){ vec3 c = mix(texture2D(uDark, vP).rgb, texture2D(uFull, vP).rgb, uLit);
          if (uNear > 0.) c = mix(c, texture2D(uEnd, vP).rgb, uNear);
          gl_FragColor = vec4(c, 1.); }`,
    }),
  );
  m.frustumCulled = false;
  m.renderOrder = -1;
  return m;
}

const SPRITE = `
float disc(vec2 p){ return smoothstep(1., 0., length(p)); }`;

/** Lights with a halo, and dust: points of a size in metres */
function glow(u: Shared, soft: number) {
  return new ShaderMaterial({
    uniforms: { ...u, uAll: { value: 1 } },
    transparent: true,
    depthWrite: false,
    blending: AdditiveBlending,
    vertexShader: `attribute float size; attribute vec3 tone; varying vec3 vTone; uniform float uPixels;
      void main(){ vec4 p = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * p;
        gl_PointSize = min(size * uPixels / max(.6, -p.z), 420.); vTone = tone * smoothstep(1.2, 4., -p.z) * smoothstep(46., 26., -p.z); }`,
    fragmentShader: `varying vec3 vTone; uniform float uAll; ${SPRITE}
      void main(){ float d = disc(gl_PointCoord * 2. - 1.); gl_FragColor = vec4(vTone * uAll * (pow(d, ${soft.toFixed(1)}) * .5 + pow(d, 14.)), 1.); }`,
  });
}

/** Gold dust, thrown by the graphics card: each grain only knows when and how it left */
class Dust {
  readonly points: Points;
  private i = 0;
  private g = new BufferGeometry();
  private m: ShaderMaterial;
  constructor(
    private many: number,
    u: Shared,
  ) {
    const g = this.g;
    g.setAttribute('position', new BufferAttribute(new Float32Array(many * 3), 3));
    g.setAttribute('way', new BufferAttribute(new Float32Array(many * 3), 3));
    g.setAttribute('tone', new BufferAttribute(new Float32Array(many * 3), 3));
    g.setAttribute('born', new BufferAttribute(new Float32Array(many * 3).fill(-99), 3));
    this.m = new ShaderMaterial({
      uniforms: { ...u },
      transparent: true,
      depthWrite: false,
      blending: AdditiveBlending,
      vertexShader: `attribute vec3 way; attribute vec3 tone; attribute vec3 born; varying vec3 vTone; uniform float uTime; uniform float uPixels;
        void main(){ float t = uTime - born.x, k = t / born.y; vec3 p = position + way * (1. - exp(-2.6 * t)) / 2.6 + vec3(sin(t * 5. + born.x * 90.) * .05, -.55 * t * t, 0.);
          p.y = abs(p.y);
          vec4 q = modelViewMatrix * vec4(p, 1.); gl_Position = k > 1. ? vec4(9.) : projectionMatrix * q;
          gl_PointSize = born.z * uPixels / -q.z * (1. - .5 * k); vTone = tone * (1. - k) * (.65 + .35 * sin(t * 26. + born.x * 300.)); }`,
      fragmentShader: `varying vec3 vTone; ${SPRITE}
        void main(){ float d = disc(gl_PointCoord * 2. - 1.); gl_FragColor = vec4(vTone * (d * d + pow(d, 9.)), 1.); }`,
    });
    this.points = new Points(g, this.m);
    this.points.frustumCulled = false;
  }
  throw(at: Vector3, tone: Color, n: number, now: number, strength: number) {
    const [p, w, c, b] = ['position', 'way', 'tone', 'born'].map(
      (x) => this.g.getAttribute(x) as BufferAttribute,
    );
    for (let k = 0; k < n; k++) {
      const i = this.i++ % this.many,
        a = Math.random() * 7,
        out = (0.4 + Math.random()) * strength,
        gold = Math.random() < 0.55;
      p.setXYZ(i, at.x + Math.cos(a) * 0.3, at.y, at.z + Math.sin(a) * 0.2);
      w.setXYZ(i, Math.cos(a) * out, (1.6 + Math.random() * 2.8) * strength, Math.sin(a) * out * 0.7);
      const t = gold ? WARM : tone;
      c.setXYZ(i, t.r, t.g, t.b);
      b.setXYZ(i, now, 0.6 + Math.random() * 0.9, 0.05 + Math.random() * 0.11);
    }
    for (const x of [p, w, c, b]) x.needsUpdate = true;
  }
  /** One that goes with the energy, along the lane and up */
  rise(x: number, z: number, tone: Color, now: number) {
    const [p, w, c, b] = ['position', 'way', 'tone', 'born'].map(
        (k) => this.g.getAttribute(k) as BufferAttribute,
      ),
      i = this.i++ % this.many,
      t = Math.random() < 0.4 ? WARM : tone;
    p.setXYZ(i, x + (Math.random() - 0.5) * 0.5, 0.15 + Math.random() * 0.2, z);
    w.setXYZ(i, (Math.random() - 0.5) * 0.7, 1.5 + Math.random() * 1.6, -2.5 - Math.random() * 5);
    c.setXYZ(i, t.r, t.g, t.b);
    b.setXYZ(i, now, 0.7 + Math.random() * 0.6, 0.04 + Math.random() * 0.08);
    for (const k of [p, w, c, b]) k.needsUpdate = true;
  }
}
/** The letter at the bottom of a hole, if it is played with letters */
function letter(x: string | undefined): Texture {
  const [el, c] = canvas(128);
  if (x?.trim()) {
    c.translate(64, 64);
    c.scale(1, 1.3);
    c.font = "800 74px 'Gabarito Variable', sans-serif";
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillStyle = '#fff';
    c.fillText(x, 0, 4);
  }
  return new CanvasTexture(el);
}
interface Cup {
  is: Group;
  well: MeshBasicMaterial;
  on: number;
  held: boolean;
  hole: ShaderMaterial;
  /** the ring goes down on a spring: where it is, and how fast it goes */ y: number;
  v: number;
  /** the ring opens a little when it catches something */ wide: number;
  fast: number;
  tone: Color;
  dial: ShaderMaterial;
  plume: ShaderMaterial;
  beam: ShaderMaterial;
  /** how much it is charged, which comes and goes slowly */ charge: number;
}

/** The enamel of a note: engraved like the back of a good watch, under its colour */
function enamel(colour: string, name: string | [base: number, dot: boolean]): Texture {
  const N = 256,
    [el, c] = canvas(N),
    m = N / 2,
    base = new Tone(colour),
    css = (k: number) =>
      '#' +
      (k < 0
        ? base.clone().lerp(new Tone('#000'), -k)
        : base.clone().lerp(new Tone('#fff'), k)
      ).getHexString();
  const g = c.createRadialGradient(m, m, 4, m, m, m);
  g.addColorStop(0, css(0.22));
  g.addColorStop(0.55, css(0));
  g.addColorStop(1, css(-0.55));
  c.fillStyle = g;
  c.fillRect(0, 0, N, N);
  c.translate(m, m);
  for (let i = 0; i < 120; i++) {
    c.rotate((Math.PI * 2) / 120);
    c.beginPath();
    c.moveTo(18, 0);
    for (let r = 18; r < m; r += 6) c.lineTo(r, Math.sin(r / 7) * 2.2);
    c.strokeStyle = i % 2 ? '#ffffff1c' : '#0000001a';
    c.lineWidth = 2;
    c.stroke();
  }
  if (typeof name === 'object') {
    c.scale(1, 1.2);
    figure(c, ...name, 150, '#fffaf0', css(-0.82));
  } else if (name) {
    // Seen from low, letters lose half of their height
    c.scale(name.length > 2 ? 0.8 : 1, 1.28);
    c.font = `800 ${name.length > 1 ? 104 : 132}px 'Gabarito Variable', sans-serif`;
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.lineJoin = 'round';
    c.lineWidth = 15;
    c.strokeStyle = css(-0.82);
    c.strokeText(name, 0, 6);
    c.fillStyle = '#fffaf0';
    c.fillText(name, 0, 6);
  }
  const t = new CanvasTexture(el);
  t.colorSpace = SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}
/** Looked at from above, in the picture of the enamel */
function flatUv(g: BufferGeometry) {
  const p = g.getAttribute('position'),
    uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) uv.set([p.getX(i) / 2 + 0.5, -p.getZ(i) / 2 + 0.5], i * 2);
  g.setAttribute('uv', new BufferAttribute(uv, 2));
  return g;
}
const ring = (inner: number) =>
  new ShaderMaterial({
    uniforms: { uTone: { value: new Tone() }, uAge: { value: 1 } },
    transparent: true,
    depthWrite: false,
    blending: AdditiveBlending,
    vertexShader: `varying vec2 vP; void main(){ vP = uv * 2. - 1.; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`,
    fragmentShader: `varying vec2 vP; uniform vec3 uTone; uniform float uAge;
      void main(){ float r = length(vP), at = ${inner.toFixed(2)} + ${(0.95 - inner).toFixed(2)} * uAge, w = .05 + .1 * uAge;
        float a = exp(-pow((r - at) / w, 2.)) * (1. - uAge) * (1. - uAge) * step(r, 1.); gl_FragColor = vec4(uTone * a, 1.); }`,
  });

interface Coin {
  is: Group;
  tilt: Group;
  gold: Mesh[];
  top: Mesh;
  bar: Mesh<BufferGeometry, ShaderMaterial>;
}

export class Hall implements Road {
  private gl: WebGLRenderer;
  private scene = new Scene();
  private eye = new PerspectiveCamera();
  /** all that is reflected */ private world = new Group();
  /** and of that, what does not change while one plays: it can be a photograph */ private house =
    new Group();
  /** what there is of each thing with all its triangles, and with few */ private shape: {
    is: Mesh;
    full: BufferGeometry;
    light: BufferGeometry;
  }[] = [];
  private bays = new Group();
  private u: Shared = {
    uLight: { value: new Vector3() },
    uHaze: { value: new Tone() },
    uTravel: { value: 0 },
    uTime: { value: 0 },
    uPixels: { value: 1 },
  };
  private W = 1;
  private H = 1;
  private top = -1;
  /** where the horizon is, and the line where notes are tapped, in pixels */ private far = 1;
  private line = 1;
  /** pixels of a metre at the line */ private metre = 1;
  /** metres from one lane to the next */ private each: number;
  private wide: number;
  private strings: { is: Mesh; swing: U<Vector3> }[] = [];
  private cups: Cup[] = [];
  /** when each note was hit: it is squashed on its key before it goes */ private struck = new Map<
    Gem,
    { at: number; broken: boolean }
  >();
  private holding: (Gem | undefined)[] = [];
  private shards = new Shards(150);
  private tide = 0;
  /** of what is held in each lane: metres that are full, and share of it */ private full: [
    number,
    number,
  ][] = [];
  private coins: Coin[] = [];
  private pops: { is: Group; age: number; tone: Color; ring: ShaderMaterial }[] = [];
  private enamels = new Map<string, MeshStandardMaterial>();
  private frets: InstancedMesh;
  private pearls: InstancedMesh;
  private gold: MeshStandardMaterial;
  private dust: Dust;
  /** in the boxes: who is in each one, of the faces in a single picture */ private seats?: InstancedMesh;
  private people = 0;
  private seated = NaN;
  private level = 0.1;
  private time = 0;
  private slow = 0;
  private many = 0;
  private last = 0;
  /** what a picture took on the step before, if it has just gone down */ private before = 0;
  /** in RUNGS */ private rung = 0;
  /** the hall in the dark, lit, and at the end */ private photos: FramebufferTexture[] = [];
  private taken = false;
  private backdrop = photograph();
  private gone = false;
  private halos: ShaderMaterial;
  private globes: MeshBasicMaterial;

  /** Throws if there is no way */
  static async open(
    el: HTMLCanvasElement,
    look: Look,
    cast: Cast,
    /** the first beat of each bar, in seconds */ bars: number[],
    pace: Pace,
    /** the step on which this device had to stay, and how it is told */ rung: number,
    settle: (rung: number) => void,
    lost: () => void,
  ) {
    const [glb, light, floor] = await Promise.all([
      new GLTFLoader().loadAsync(theatre),
      new GLTFLoader().loadAsync(theatreLight),
      bring(wood),
      document.fonts?.load("800 100px 'Gabarito Variable'").catch(() => {}),
    ]);
    const h = new Hall(el, look, bars, pace, settle, lost, floor);
    h.rung =
      pace === 'still'
        ? Math.max(STILL, rung)
        : Math.min(pace === 'moving' ? STILL - 1 : RUNGS.length - 1, rung);
    try {
      h.scene.environment = (await surroundings(h.gl)).texture;
      h.build(glb.scene, light.scene);
      await h.seat(cast);
    } catch (x) {
      h.end();
      throw x;
    }
    return h;
  }
  private constructor(
    readonly el: HTMLCanvasElement,
    private look: Look,
    bars: number[],
    private pace: Pace,
    private settle: (rung: number) => void,
    lost: () => void,
    floor: HTMLImageElement,
  ) {
    const gl = (this.gl = new WebGLRenderer({
      canvas: el,
      antialias: true,
      alpha: false,
      powerPreference: 'high-performance',
    }));
    gl.toneMapping = NeutralToneMapping;
    gl.toneMappingExposure = 1;
    gl.autoClear = false;
    el.addEventListener('webglcontextlost', (e) => {
      e.preventDefault();
      if (!this.gone) lost();
    });
    this.lines(bars);
    const [a, b] = look.palette;
    const haze = mixed(a, '#05070d', 0.62);
    this.u.uHaze.value = haze;
    this.scene.fog = new Fog(haze, 14, 52);
    this.scene.background = haze;
    this.scene.environmentIntensity = 0.9;
    this.scene.add(this.world);
    this.world.add(this.house);
    this.house.add(this.bays);
    this.backdrop.visible = false;
    this.scene.add(this.backdrop);
    this.each = look.lanes === 1 ? 2.3 : look.lanes === 3 ? 1.3 : 1.12;
    this.wide = this.each * look.lanes + (look.lanes === 1 ? 0.3 : 0.25);
    this.gold = new MeshStandardMaterial({
      color: '#f3cc80',
      metalness: 1,
      roughness: 0.2,
      envMapIntensity: 2.4,
    });
    this.halos = glow(this.u, 2.4);
    this.globes = new MeshBasicMaterial({ color: HOT });
    this.dust = new Dust(look.calm ? 1 : 760, this.u);
    this.world.add(this.dust.points);
    this.scene.add(this.shards.is);
    this.ground(floor, b);
    const fret = new CylinderGeometry(0.018, 0.018, this.wide, 7, 1);
    fret.rotateZ(Math.PI / 2);
    this.frets = new InstancedMesh(fret, this.gold, 40);
    const pearl = new CylinderGeometry(1, 1, 0.012, 22);
    this.pearls = new InstancedMesh(
      pearl,
      new MeshStandardMaterial({
        color: '#dfe9f2',
        metalness: 0.35,
        roughness: 0.22,
        envMapIntensity: 1.6,
        emissive: '#5d6f86',
        emissiveIntensity: 0.35,
      }),
      40,
    );
    for (const m of [this.frets, this.pearls]) {
      m.frustumCulled = false;
      this.scene.add(m);
    }
    this.lanes();
  }
  private bars = new Set<string>();

  /** The floor and the road: they are laid over the hall that is seen upside down */
  private ground(floor: HTMLImageElement, tone: string) {
    const t = new Texture(floor);
    t.wrapS = t.wrapT = RepeatWrapping;
    t.colorSpace = SRGBColorSpace;
    t.anisotropy = 8;
    t.needsUpdate = true;
    const boards = new ShaderMaterial({
      uniforms: {
        ...this.u,
        uWood: { value: t },
        uWide: { value: this.wide / 2 },
        uTone: { value: new Tone(tone) },
        uMirror: { value: 1 },
      },
      transparent: true,
      vertexShader: `varying vec3 vP; varying float vZ; void main(){ vP = position; vec4 p = modelViewMatrix * vec4(position, 1.); vZ = -p.z; gl_Position = projectionMatrix * p; }`,
      fragmentShader: `precision highp float; varying vec3 vP; varying float vZ;
        uniform sampler2D uWood; uniform vec3 uLight; uniform vec3 uHaze; uniform vec3 uTone; uniform float uTravel; uniform float uWide; uniform float uMirror;
        void main(){
          float z = vP.z - uTravel, x = abs(vP.x), road = smoothstep(.012, -.012, x - uWide), up = cameraPosition.y;
          vec3 v = normalize(cameraPosition - vP); float f = pow(1. - v.y, 3.);
          // Boards along the hall; the road is lacquered ebony, with its veins hardly seen
          vec3 w = texture2D(uWood, vec2(vP.x, z) / 3.1).rgb, e = texture2D(uWood, vec2(z * .16, vP.x * .55)).rgb;
          w = w * w;
          float bay = .5 + .5 * cos((z + 3.5) * 6.28318 / 7.), wall = exp(-(${SIDE.toFixed(1)} - x) * .55);
          vec3 light = uLight.x * .34 * vec3(.75, .86, 1.1) + uLight.y * vec3(1.25, .84, .46) * wall * (.25 + 1.1 * bay) + uLight.z * vec3(1.16, .95, .72) * (.5 + .4 * bay) * .8;
          vec3 c = w * light * 1.25;
          // The shade of the rails
          c *= 1. - .6 * exp(-max(0., x - uWide) * 7.);
          vec3 r = (e * e * .07 + vec3(.006, .006, .009) + uTone * .012) * (light + .25);
          c = mix(c, r, road);
          float a = mix(mix(.86, .5, f), mix(.8, .38, f), road);
          a = mix(1., a, uMirror);
          float h = smoothstep(14., 52., vZ);
          c = mix(c, uHaze, h); a = mix(a, 1., h * h);
          gl_FragColor = vec4(c, a);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`,
    });
    const m = new Mesh(new PlaneGeometry(2 * SIDE + 1, END + 6), boards);
    m.geometry.rotateX(-Math.PI / 2);
    m.position.z = 0;
    m.geometry.translate(0, 0, -(END + 6) / 2 + 4);
    m.renderOrder = 1;
    this.floor = m;
    this.scene.add(m);
    // The rails, with their moulding
    const s = new Shape();
    s.moveTo(-0.05, 0);
    s.lineTo(0.11, 0);
    s.lineTo(0.11, 0.05);
    s.quadraticCurveTo(0.1, 0.09, 0.05, 0.1);
    s.quadraticCurveTo(0.02, 0.15, -0.02, 0.13);
    s.lineTo(-0.05, 0.06);
    const rail = new ExtrudeGeometry(s, { depth: END + 1, bevelEnabled: false, curveSegments: 5 });
    for (const k of [-1, 1]) {
      const r = new Mesh(rail, this.gold);
      r.position.set((k * this.wide) / 2, 0, -END);
      if (k < 0) {
        r.rotation.y = Math.PI;
        r.position.z = 1;
      }
      this.house.add(r);
    }
  }
  private floor!: Mesh<BufferGeometry, ShaderMaterial>;

  /** A string and a ring for each lane */
  private lanes() {
    const n = this.look.lanes,
      // From the edge of the holes to the stage
      begins = NEAR + this.head * 0.92,
      long = new CylinderGeometry(1, 1, END - begins, 6, 90, true);
    long.rotateX(Math.PI / 2);
    long.translate(0, 0, -(END + begins) / 2);
    const cup = new LatheGeometry(
      [
        [0.8, 0],
        [0.83, 0.07],
        [0.9, 0.11],
        [1, 0.1],
        [1.08, 0.05],
        [1.12, 0],
      ]
        .reverse()
        .map(([x, y]) => new Vector2(x, y)),
      56,
    );
    const // What is lit along the lane, from a little before the ring
      floor = new PlaneGeometry(this.each, END - NEAR + 1)
        .rotateX(-Math.PI / 2)
        .translate(0, 0, -(END - NEAR + 1) / 2 + 1);
    const well = new PlaneGeometry(2, 2).rotateX(-Math.PI / 2);
    const [el, c] = canvas(128),
      g = c.createRadialGradient(64, 64, 8, 64, 64, 64);
    g.addColorStop(0, '#fff2');
    g.addColorStop(0.7, '#fff7');
    g.addColorStop(0.8, '#ffff');
    g.addColorStop(0.86, '#fff0');
    c.fillStyle = g;
    c.fillRect(0, 0, 128, 128);
    const light = new CanvasTexture(el);
    for (let i = 0; i < n; i++) {
      // As in any instrument: the lowest one is the thickest
      const swing = { value: new Vector3() },
        m = this.gold.clone(),
        thick = n === 1 ? 0.03 : 0.036 - (0.018 * i) / (n - 1);
      m.color.set(i < n / 2 ? '#e8b25a' : '#e9dcc0');
      m.envMapIntensity = 2;
      m.onBeforeCompile = (s) => {
        s.uniforms.uSwing = swing;
        s.vertexShader = s.vertexShader
          .replace('#include <common>', '#include <common>\nuniform vec3 uSwing;')
          .replace(
            '#include <begin_vertex>',
            `#include <begin_vertex>
            float far = clamp((-transformed.z - ${NEAR.toFixed(1)} + 5.) / 26., 0., 1.);
            transformed.x += uSwing.x * sin(far * 3.14159) * sin(uSwing.y + far * 5.) / ${thick.toFixed(4)};`,
          );
      };
      m.customProgramCacheKey = () => `string${i}/${n}`;
      const s = new Mesh(long, m);
      s.scale.set(thick, thick, 1);
      s.position.set(this.x(i), 0.075, 0);
      s.frustumCulled = false;
      this.world.add(s);
      this.strings.push({ is: s, swing });
      const r = this.head,
        is = new Group(),
        w = new MeshBasicMaterial({
          map: light,
          transparent: true,
          depthWrite: false,
          blending: AdditiveBlending,
          color: '#000',
        });
      const a = new Mesh(cup, this.gold),
        b = new Mesh(well, w);
      a.scale.set(r * 1.02, r * 0.7, r * 0.86);
      b.scale.set(r * 1.0, 1, r * 0.84);
      b.position.y = 0.02;
      b.renderOrder = 3;
      const c2 = hole(letter(this.look.keys?.[i]), r * 0.84, r * 0.72),
        d = dial(),
        pl = plume(this.u),
        be = beam(this.u),
        ar = lying(d, 4),
        up = new Mesh(new PlaneGeometry(2.3 * r, 1.9).translate(0, 0.95, 0), pl),
        on = new Mesh(floor, be);
      ar.scale.set(r * 1.42, 1, r * 1.2);
      ar.position.y = 0.06;
      up.renderOrder = 6;
      on.renderOrder = 3;
      on.position.set(this.x(i), 0.03, -NEAR);
      on.frustumCulled = false;
      is.add(a, b, c2, ar, up);
      is.position.set(this.x(i), 0, -NEAR);
      this.scene.add(is, on);
      this.cups.push({
        is,
        well: w,
        on: 0,
        held: false,
        hole: c2.material,
        y: 0,
        v: 0,
        wide: 0,
        fast: 0,
        tone: WARM.clone(),
        dial: d,
        plume: pl,
        beam: be,
        charge: 0,
      });
    }
    // What opens when a note is hit
    const flat = new PlaneGeometry(2, 2).rotateX(-Math.PI / 2);
    for (let i = 0; i < 8; i++) {
      const is = new Group(),
        r = ring(0.35),
        m = new Mesh(flat, r);
      m.position.y = 0.05;
      m.renderOrder = 4;
      is.add(m);
      is.visible = false;
      this.scene.add(is);
      this.pops.push({ is, age: 1, tone: new Tone(), ring: r });
    }
  }
  /** half of how wide the head of a note is */
  private get head() {
    return this.look.lanes === 1 ? 0.5 : this.each * 0.43;
  }
  private x(lane: number) {
    return (lane - (this.look.lanes - 1) / 2) * this.each;
  }

  private build(model: Group, light: Group) {
    const [a, b, c] = this.look.palette,
      u = this.u,
      plain = (color: Color | string, roughness: number, more = {}, shine = 1) =>
        lit(new MeshStandardMaterial({ color, roughness, side: DoubleSide, ...more }), u, shine),
      paint: Record<string, Material> = {
        gold: plain('#f2b84e', 0.3, { metalness: 1 }, 2),
        ivory: plain('#efe3cc', 0.62, {}, 0.5),
        marble: plain(mixed('#d9cbb8', b, 0.18), 0.22, {}, 1.2),
        wall: plain(mixed(a, b, 0.55).lerp(new Tone('#fff'), 0.06), 0.6, {}, 0.6),
        paper: plain(mixed(b, '#6e1f16', 0.8), 0.8, {}, 0.3),
        velvet: plain(mixed(b, '#a80f26', 0.86), 0.85, {}, 0.5),
        glass: plain('#fff', 0.05, { metalness: 0.6 }, 3),
        boards: plain('#b98a55', 0.4),
        lamp: this.globes,
        ceiling: this.stars(plain(mixed(a, b, 0.3), 0.8, {}, 0.2)),
      };
    void c;
    type Part = { geometry: BufferGeometry; light: BufferGeometry; material: Material };
    const parts: Record<string, Part[]> = { bay: [], chandelier: [], stage: [] },
      each = (from: Group, f: (of: string, kind: string, g: BufferGeometry) => void) =>
        from.traverse((o) => {
          if (!(o instanceof Mesh)) return;
          const of = Object.keys(parts).find((k) => o.name.startsWith(k) || o.parent?.name.startsWith(k)),
            g = o.geometry as BufferGeometry;
          if (!of) return;
          g.setAttribute('baked', g.getAttribute('color'));
          g.deleteAttribute('color');
          f(of, (o.material as Material).name, g);
        }),
      few = new Map<string, BufferGeometry>();
    each(light, (of, kind, g) => few.set(of + kind, g));
    each(model, (of, kind, g) =>
      parts[of].push({ geometry: g, light: few.get(of + kind) ?? g, material: paint[kind] ?? paint.ivory }),
    );
    const add = (to: Group, is: Mesh, { geometry: full, light }: Part) => {
      this.shape.push({ is, full, light });
      to.add(is);
      return is;
    };
    // From the one that is beside the eye, which goes by, to the one behind the stage
    const n = Math.ceil((END + 4) / BAY) + 1,
      m = new Matrix4(),
      q = new Matrix4();
    const glows: number[] = [],
      sizes: number[] = [];
    for (const o of parts.bay) {
      const x = new InstancedMesh(o.geometry, o.material, n * 2);
      x.frustumCulled = false;
      for (let i = 0; i < n; i++)
        for (const k of [0, 1]) {
          m.makeTranslation(k ? SIDE : -SIDE, 0, -i * BAY);
          m.multiply(q.makeRotationY(k ? -Math.PI / 2 : Math.PI / 2));
          x.setMatrixAt(i * 2 + k, m);
        }
      add(this.bays, x, o);
    }
    const p = new Vector3();
    for (let i = 0; i < n; i++)
      for (const k of [0, 1]) {
        m.makeTranslation(k ? SIDE : -SIDE, 0, -i * BAY);
        m.multiply(q.makeRotationY(k ? -Math.PI / 2 : Math.PI / 2));
        for (const [x, y, z] of GLOBES) {
          p.set(x, y, z).applyMatrix4(m);
          glows.push(p.x, p.y, p.z);
          sizes.push(1.5);
        }
      }
    // Chandeliers on both sides, so that the stage is seen between them
    for (const o of parts.chandelier) {
      const x = new InstancedMesh(o.geometry, o.material, n * 2);
      x.frustumCulled = false;
      for (let i = 0; i < n; i++)
        for (const k of [0, 1]) x.setMatrixAt(i * 2 + k, m.makeTranslation(k ? 3.1 : -3.1, 6.5, -i * BAY));
      add(this.bays, x, o);
    }
    for (let i = 0; i < n; i++)
      for (const k of [-1, 1]) {
        glows.push(3.1 * k, 6.75, -i * BAY);
        sizes.push(4.6);
      }
    const g = new BufferGeometry();
    g.setAttribute('position', new BufferAttribute(new Float32Array(glows), 3));
    g.setAttribute('size', new BufferAttribute(new Float32Array(sizes), 1));
    g.setAttribute(
      'tone',
      new BufferAttribute(
        new Float32Array(sizes.flatMap((s) => (s > 2 ? [0.42, 0.3, 0.17] : [0.8, 0.46, 0.18]))),
        3,
      ),
    );
    const halo = new Points(g, this.halos);
    halo.frustumCulled = false;
    halo.renderOrder = 5;
    this.bays.add(halo);
    for (const o of parts.stage) {
      const x = new Mesh(o.geometry, o.material);
      x.position.set(0, 0, -END);
      add(this.house, x, o);
    }
    // Somebody in each box
    const face = new PlaneGeometry(1.75, 1.75),
      as = new MeshBasicMaterial({ transparent: true, alphaTest: 0.35, color: '#000' });
    face.setAttribute('who', new InstancedBufferAttribute(new Float32Array(n * 4), 1));
    as.onBeforeCompile = (s) =>
      (s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nattribute float who;')
        .replace(
          '#include <uv_vertex>',
          `#include <uv_vertex>\nvMapUv = (vMapUv + vec2(mod(who, ${ROW}.), floor(who / ${ROW}.))) / ${ROW}.;`,
        ));
    const seats = (this.seats = new InstancedMesh(face, as, n * 4));
    seats.frustumCulled = false;
    seats.visible = false;
    for (let i = 0; i < n; i++)
      for (const k of [0, 1])
        for (const [j, [y, d]] of SEATS.entries()) {
          // Turned to whoever comes
          m.makeRotationY((k ? -1 : 1) * 0.95);
          m.setPosition(
            (k ? 1 : -1) * (SIDE + d - 0.2),
            y + 0.86,
            -i * BAY + (j ? 0.5 : -0.4) * (k ? 1 : -1),
          );
          seats.setMatrixAt(i * 4 + k * 2 + j, m);
        }
    this.bays.add(seats);
  }
  /** The vault is painted as a night, with stars of gold leaf */
  private stars(m: MeshStandardMaterial) {
    const before = m.onBeforeCompile;
    m.onBeforeCompile = (s, r) => {
      before.call(m, s, r);
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nvarying vec2 vSky;')
        .replace(
          '#include <begin_vertex>',
          `#include <begin_vertex>\nvSky = vec2(position.x, atan(max(0., position.y - 8.4), ${SIDE.toFixed(1)} - position.z) * 5.);`,
        );
      s.fragmentShader = s.fragmentShader
        .replace(
          '#include <common>',
          `#include <common>
          varying vec2 vSky;
          float leaf(vec2 p, float r){ float a = atan(p.x, p.y), k = cos(floor(.5 + a / 1.0472) * 1.0472 - a) * length(p); float s = abs(sin(a * 3.)); return smoothstep(.02, -.01, length(p) - r * mix(1., .42, pow(s, .55))); }`,
        )
        .replace(
          '#include <lights_fragment_end>',
          `vec2 cell = vSky / .875; float odd = mod(floor(cell.y), 2.); cell.x += odd * .5; vec2 id = floor(cell);
          float star = leaf((fract(cell) - .5) * .875, .09 + .07 * fract(sin(dot(id, vec2(12.9, 78.2))) * 437.5));
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(1.5, 1.05, .45), star);
          #include <lights_fragment_end>`,
        );
    };
    m.customProgramCacheKey = () => 'stars';
    return m;
  }
  private async seat({ people, star }: Cast) {
    const load = async (src: string, tone: (g: number) => string) => {
      const i = await bring(src),
        [el, c] = canvas(256);
      c.drawImage(i, 0, 0, 256, 256);
      // From black to white, through the light of the box
      const d = c.getImageData(0, 0, 256, 256),
        map = Array.from({ length: 256 }, (_, g) => new Tone(tone(g / 255)));
      for (let k = 0; k < d.data.length; k += 4) {
        const t = map[d.data[k]];
        d.data[k] = Math.round(255 * t.r ** (1 / 2.2));
        d.data[k + 1] = Math.round(255 * t.g ** (1 / 2.2));
        d.data[k + 2] = Math.round(255 * t.b ** (1 / 2.2));
      }
      c.putImageData(d, 0, 0);
      return el;
    };
    const [a, b, c] = this.look.palette,
      through = (l: string[]) => (g: number) => {
        const f = g * (l.length - 1),
          i = Math.min(l.length - 2, Math.floor(f));
        return '#' + mixed(l[i], l[i + 1], f - i).getHexString();
      };
    const warm = through(['#1a0d08', '#7b4a2a', '#e2b581', '#fff0d2']);
    // All of them in one picture: changing who is in a box is only a number
    const [all, f] = canvas(ROW * 256),
      faces = await Promise.all(people.slice(0, ROW * ROW).map((p) => load(p, warm)));
    faces.forEach((i, k) => f.drawImage(i, (k % ROW) * 256, (ROW - 1 - Math.floor(k / ROW)) * 256));
    const seen = new CanvasTexture(all);
    seen.colorSpace = SRGBColorSpace;
    (this.seats!.material as MeshBasicMaterial).map = seen;
    this.people = faces.length;
    this.seats!.visible = !!faces.length;
    // The scenery
    const [el, x] = canvas(1024, 1024),
      sky = x.createLinearGradient(0, 0, 0, 1024);
    sky.addColorStop(0, a);
    sky.addColorStop(0.7, b);
    sky.addColorStop(1, c);
    x.fillStyle = sky;
    x.fillRect(0, 0, 1024, 1024);
    const sun = x.createRadialGradient(512, 520, 60, 512, 520, 620);
    sun.addColorStop(0, c);
    sun.addColorStop(0.5, c + 'cc');
    sun.addColorStop(0.53, c + '66');
    sun.addColorStop(1, c + '00');
    x.fillStyle = sun;
    x.fillRect(0, 0, 1024, 1024);
    if (star) {
      const s = await load(
        star,
        through([mixed(a, '#000', 0.6).getStyle(), a, b, mixed(c, '#fff', 0.55).getStyle()]),
      );
      x.drawImage(s, 152, 200, 720, 720);
    }
    x.fillStyle = a;
    x.beginPath();
    x.moveTo(0, 1024);
    x.lineTo(0, 850);
    x.bezierCurveTo(260, 780, 420, 930, 640, 880);
    x.bezierCurveTo(820, 840, 900, 800, 1024, 850);
    x.lineTo(1024, 1024);
    x.fill();
    const t = new CanvasTexture(el);
    t.colorSpace = SRGBColorSpace;
    const back = new Mesh(new PlaneGeometry(8.6, 8.6), new MeshBasicMaterial({ map: t, fog: false }));
    back.position.set(0, 3.7, -END - 2.6);
    this.house.add(back);
    this.scenery = back.material;
  }
  private scenery?: MeshBasicMaterial;

  size(w: number, h: number, top: number) {
    if (w === this.W && h === this.H && top === this.top) return;
    this.W = w;
    this.H = h;
    this.top = top;
    const n = this.look.lanes,
      low = h < 460;
    this.line = h * (low ? 0.8 : 0.83);
    this.far = top + Math.max(16, (this.line - top) * (low ? 0.27 : 0.2));
    const deep = this.line - this.far,
      // Never so low that the road is seen from its side
      road = Math.min(w * (n === 1 ? 0.66 : 0.95), n === 1 ? 400 : 160 * n, (deep * this.wide) / 1.9);
    this.metre = road / this.wide;
    this.tall = deep / this.metre;
    this.lens();
    this.pixels();
  }
  /** how high the eye is */ private tall = 3;
  /** since when it is over, and with how many stars */ private over?: { at: number; stars: number };
  /** what was seen in front of the hall when it was over */ private seen: Object3D[] = [];
  bow(stars: number) {
    this.over = { at: this.time, stars };
    this.taken = false;
  }
  rewind() {
    for (const x of this.seen) x.visible = true;
    this.seen = [];
    this.over = undefined;
    this.level = DARK;
    this.tide = 0;
    this.struck.clear();
    this.holding = [];
    for (const c of this.cups) {
      c.held = false;
      c.on = c.charge = 0;
    }
    // Before the photographs are taken again, the eye goes back to its place
    this.lens();
    this.pixels();
    this.slow = this.many = this.before = 0;
    this.last = -1e9;
  }
  /** Where the eye is, and where it has the horizon. When it is over it goes along the road, until the stage is all there is */
  private lens(end = !!this.over) {
    const f = this.metre * NEAR,
      near = 0.5,
      k = near / f,
      { W: w, H: h, eye } = this,
      low = h < 520 && w > h,
      part =
        end && this.over
          ? this.look.calm || RUNGS[this.rung].still
            ? 1
            : Math.min(1, (this.time - this.over.at) / 3.6)
          : 0,
      go = part * part * (3 - 2 * part),
      // The stage is some nine metres wide, and seven high
      left = Math.max((9 * f) / (w * (low ? 0.5 : 0.94)), (7 * f) / (h * (low ? 0.8 : 0.44))),
      far = this.far + ((low ? 0.52 : 0.36) * h - this.far) * go;
    eye.position.set(0, this.tall + (3.6 - this.tall) * go, -Math.max(0, END + 2.6 - left) * go);
    // Lying down, the points are at the right
    const aside = low ? w * 0.22 * go : 0;
    eye.projectionMatrix.makePerspective(
      (-w / 2 + aside) * k,
      (w / 2 + aside) * k,
      far * k,
      -(h - far) * k,
      near,
      90,
    );
    eye.projectionMatrixInverse.copy(eye.projectionMatrix).invert();
  }
  private pixels(f = this.metre * NEAR) {
    const ratio = Math.min(RUNGS[this.rung].dots, devicePixelRatio || 1);
    this.gl.setPixelRatio(ratio);
    this.gl.setSize(this.W, this.H, false);
    this.u.uPixels.value = f * ratio;
    this.taken = false;
  }
  lane(x: number) {
    const n = this.look.lanes;
    return Math.max(
      0,
      Math.min(n - 1, Math.round((x - this.W / 2) / (this.each * this.metre) + (n - 1) / 2)),
    );
  }
  spot(lane: number) {
    return { x: this.W / 2 + this.x(lane) * this.metre, y: this.line, r: this.head * 1.12 * this.metre };
  }
  under() {
    const deep = this.line - this.far,
      // The edge of the rings that is nearest to the eye
      top = this.far + (deep * NEAR) / (NEAR - this.head * 1.12 * 0.86),
      wide = Math.min(this.W - 16, this.wide * this.metre * 1.12);
    return { top, left: (this.W - wide) / 2, wide };
  }
  lines(bars: number[]) {
    this.bars = new Set(bars.map((b) => b.toFixed(3)));
  }
  press(lane: number) {
    const c = this.cups[lane];
    c.held = true;
    c.on = 1;
    c.v -= 3.2;
    // Until it is known whether there was something there, it is only a key that goes down
    c.tone.copy(WARM).multiplyScalar(0.55);
  }
  release(lane: number) {
    this.cups[lane].held = false;
  }
  burst(lane: number, gem: Gem, exact: boolean) {
    const tone = new Tone(toned(gem)),
      p = this.pops.reduce((a, b) => (b.age > a.age ? b : a)),
      at = new Vector3(this.x(lane), 0.2, -NEAR),
      c = this.cups[lane];
    p.age = 0;
    p.tone = tone;
    p.is.position.set(at.x, 0, at.z);
    c.tone.copy(tone);
    c.fast += exact ? 5 : 2.6;
    if (gem.end > gem.at) this.holding[lane] = gem;
    else this.crush(lane, gem, tone, exact ? 13 : 6);
    this.pulse(lane, tone, exact ? 1 : 0.6);
    this.strings[lane].swing.value.x = exact ? 0.13 : 0.08;
    if (!this.look.calm) this.dust.throw(at, tone, exact ? 40 : 16, this.time, exact ? 1.2 : 0.8);
  }
  whole(lane: number, gem: Gem) {
    const tone = new Tone(toned(gem));
    this.pulse(lane, tone, 1.7);
    this.cups[lane].fast += 6;
    this.holding[lane] = undefined;
    this.crush(lane, gem, tone, 18);
    this.strings[lane].swing.value.x = 0.16;
    if (!this.look.calm) {
      this.dust.throw(new Vector3(this.x(lane), 0.3, -NEAR), tone, 46, this.time, 1.5);
      for (let i = 0; i < 26; i++) this.dust.rise(this.x(lane), -NEAR - Math.random() * 9, tone, this.time);
    }
  }
  cheer() {
    for (let i = 0; i < this.cups.length; i++) this.pulse(i, WARM, 1.5);
    if (this.look.calm) return;
    for (const k of [-1, 1])
      for (let i = 0; i < 40; i++)
        this.dust.rise((k * this.wide) / 2, -NEAR - Math.random() * 14, WARM, this.time);
  }
  /** It breaks, and goes down its hole */
  private crush(lane: number, gem: Gem, tone: Color, n: number) {
    const calm = this.look.calm;
    this.struck.set(gem, { at: this.time, broken: n > 9 && !calm });
    if (!calm)
      this.shards.break(
        new Vector3(this.x(lane), 0, -NEAR),
        tone,
        this.head * (gem.beat ? 0.7 : 1),
        n,
        0.75 + n / 40,
      );
  }
  /** Light that goes away along a lane */
  private pulse(lane: number, tone: Color, strength: number) {
    const b = this.cups[lane].beam.uniforms;
    b.uAt.value = 0;
    b.uPulse.value = strength;
    (b.uTone.value as Color).copy(tone);
  }

  /* ── The notes ── */
  /** With its name on it, or its figure where only the rhythm counts */
  private skin(m: Gem, lost: boolean) {
    const name = m.beat ? '' : this.look.name ? this.look.name(m) : written(m.d),
      colour = lost ? '#4a5358' : toned(m),
      k = `${colour}/${name}`;
    let x = this.enamels.get(k);
    if (!x) {
      x = new MeshStandardMaterial({
        map: enamel(colour, name),
        roughness: lost ? 0.7 : 0.16,
        metalness: 0.1,
        envMapIntensity: lost ? 0.4 : 1.5,
        emissive: '#fff',
        emissiveIntensity: lost ? 0.05 : 0.62,
      });
      x.emissiveMap = x.map;
      this.enamels.set(k, x);
    }
    return x;
  }
  private shapes?: {
    dome: BufferGeometry;
    rim: BufferGeometry;
    bar: BufferGeometry;
  };
  private coin(i: number): Coin {
    const had = this.coins[i];
    if (had) return had;
    if (!this.shapes) {
      const dome = flatUv(new SphereGeometry(1, 40, 10, 0, Math.PI * 2, 0, Math.PI / 2));
      this.shapes = {
        dome,
        rim: new TorusGeometry(1, 0.1, 10, 44).rotateX(Math.PI / 2),
        bar: TUBE(),
      };
    }
    const s = this.shapes,
      is = new Group(),
      tilt = new Group(),
      lying = new Group(),
      top = new Mesh(s.dome, this.gold),
      rim = new Mesh(s.rim, this.gold),
      foot = new Mesh(s.dome, this.gold),
      bar = new Mesh(s.bar, trail(this.u));
    foot.scale.set(1, -0.22, 1);
    top.scale.set(0.97, 0.34, 0.97);
    lying.add(top, rim, foot);
    lying.scale.set(1.12, 1, 0.84);
    tilt.add(lying);
    is.add(tilt, bar);
    this.world.add(is);
    return (this.coins[i] = { is, tilt, gold: [rim, foot], top, bar });
  }
  private notes(run: Run, now: number) {
    const z = (t: number) => -NEAR - ((t - now) / run.rate) * SPEED,
      last = -END + 1;
    let n = 0;
    for (const g of run.gems) {
      const at = z(g.at),
        long = g.end > g.at,
        till = long ? z(g.end) : at;
      if (till > -0.8) continue;
      if (at < last) break;
      const held = g.is === 'hit' && long && run.down.get(g.lane) === g;
      // What is hit is squashed on its key, and is gone
      if (g.is === 'hit' && !held && this.holding[g.lane] === g) {
        // It was let go before its end
        this.holding[g.lane] = undefined;
        this.struck.set(g, { at: this.time, broken: false });
      }
      const old = g.is === 'hit' && !held ? (this.time - (this.struck.get(g)?.at ?? -9)) / 0.17 : 0;
      if (old >= 1) continue;
      const lost = g.is === 'missed',
        c = this.coin(n++),
        // A beat is a pearl, smaller than a note
        r = this.head * (g.beat ? 0.66 : 1),
        skin = this.skin(g, lost),
        near = g.is === 'hit' ? -NEAR : at,
        // They rise from the road far away, rather than coming out of nothing
        up = Math.min(1, (at - last) / 5);
      c.is.visible = true;
      c.is.position.set(this.x(g.lane), 0.1, near);
      c.tilt.scale.setScalar(r * (0.35 + 0.65 * up));
      c.tilt.rotation.x = 0.34;
      c.tilt.position.y = lost ? 0.02 : r * 0.36;
      if (g.is === 'hit') {
        // First it is flattened against the ring, and then it falls in
        const flat = Math.min(1, old / 0.3),
          fall = Math.max(0, (old - 0.3) / 0.7) ** 1.6,
          part = held ? Math.min(1, Math.max(0, (now - g.at) / (g.end - g.at))) : 0,
          beat = held && !this.look.calm ? 1 + 0.03 * Math.sin(this.time * 26) : 1,
          wide = r * (held ? 0.92 - 0.1 * part : 0.92 + 0.2 * flat * (1 - fall) - 0.62 * fall) * beat;
        c.tilt.scale.set(wide, r * (held ? 0.85 - 0.45 * part : 1 - 0.7 * flat), wide);
        c.tilt.rotation.x = held ? 0.24 * (1 - part) : 0.2 * (1 - flat);
        c.tilt.position.y = r * (held ? 0.14 - 0.18 * part : 0.3 - 0.24 * flat - 0.2 * fall);
        c.top.visible = !(old && this.struck.get(g)?.broken);
      } else c.top.visible = true;
      c.top.material = skin;
      for (const m of c.gold) m.material = lost ? skin : this.gold;
      c.bar.visible = long && !old;
      if (c.bar.visible) {
        const u = c.bar.material.uniforms,
          far = near - Math.max(last, till),
          part = held ? Math.min(1, Math.max(0, (now - g.at) / (g.end - g.at))) : 0;
        c.bar.scale.set(r * 0.36, r * 0.3, Math.max(0.05, far));
        c.bar.position.y = -0.04;
        u.uLong.value = far;
        u.uFull.value = far * (1 - (1 - part) ** 2.4);
        u.uOn.value = held ? 1 : 0;
        u.uLost.value = lost ? 1 : 0;
        (u.uTone.value as Color).set(toned(g));
        if (held) this.full[g.lane] = [u.uFull.value, part];
      }
    }
    for (let i = n; i < this.coins.length; i++) this.coins[i].is.visible = false;
  }

  draw(run: Run, now: number, beats: number[], dt: number) {
    if (this.gone) return;
    const u = this.u,
      calm = this.look.calm;
    this.time += dt;
    u.uTime.value = this.time;
    /* The hall is lit by whoever plays: it wakes up as the notes are hit one after another */
    const end = this.over,
      want = end ? [0.08, 0.6, 0.85, 1][end.stars] : 0.4 + 0.6 * Math.min(1, run.streak / 30);
    this.level += (want - this.level) * (1 - Math.exp(-dt * (end ? 1.3 : want > this.level ? 0.9 : 0.5)));
    const still = !!RUNGS[this.rung].still;
    if (end && !still) this.lens();
    if (still && !this.taken) this.develop();
    this.lamps(
      this.level,
      calm || still ? 1 : 1 + 0.02 * Math.sin(this.time * 7.3) * Math.sin(this.time * 3.1),
    );
    this.stroll(calm || still ? 0 : (now / run.rate) * SPEED);
    if (still) {
      const v = this.backdrop.material.uniforms,
        k = Math.max(0, (this.level - DARK) / (1 - DARK));
      if (end) v.uNear.value = Math.min(1, v.uNear.value + dt / (calm ? 0.01 : 1.4));
      else v.uLit.value = k * (0.6 + 0.4 * k);
    }

    /* Frets and pearls */
    const m = new Matrix4();
    let nf = 0,
      np = 0;
    for (const b of beats) {
      const z = -NEAR - ((b - now) / run.rate) * SPEED;
      if (z > 0.5) continue;
      if (z < -END + 0.5 || nf >= 40) break;
      const bar = this.bars.has(b.toFixed(3));
      m.makeScale(1, bar ? 1.7 : 1, bar ? 1.7 : 1).setPosition(0, 0.012, z);
      this.frets.setMatrixAt(nf++, m);
      if (bar)
        for (const k of [-1, 1]) {
          m.makeScale(0.085, 1, 0.085).setPosition(k * (this.wide / 2 - 0.17), 0.012, z - 0.35);
          if (np < 40) this.pearls.setMatrixAt(np++, m);
        }
    }
    this.frets.count = nf;
    this.pearls.count = np;
    this.frets.instanceMatrix.needsUpdate = this.pearls.instanceMatrix.needsUpdate = true;

    this.notes(run, now);
    this.tide += ((times(run.streak) === TOP && !calm ? 1 : 0) - this.tide) * (1 - Math.exp(-dt * 1.6));
    for (const [i, s] of this.strings.entries()) {
      const v = s.swing.value,
        held = run.down.has(i);
      v.x = held ? Math.max(v.x * Math.exp(-dt * 3), 0.05) : v.x * Math.exp(-dt * 4.2);
      if (calm) v.x = 0;
      v.y += dt * (95 + i * 14);
      const c = this.cups[i],
        g = held ? run.down.get(i)! : null;
      if (!c.held) c.on = Math.max(0, c.on - dt * 5);
      if (g) c.tone.set(toned(g));
      // The key and the ring go on their springs, in steps that never get out of hand
      for (let k = 0; k < 4; k++) {
        const h = Math.min(dt, 0.04) / 4;
        c.v += (-1500 * (c.y - (c.held ? -0.15 : 0)) - 46 * c.v) * h;
        c.y += c.v * h;
        c.fast += (-520 * c.wide - 20 * c.fast) * h;
        c.wide += c.fast * h;
      }
      const wide = calm ? 1 : 1 + Math.max(-0.06, Math.min(0.2, c.wide));
      c.is.scale.set(wide, 1, wide);
      c.is.position.y = this.head * Math.max(-0.1, c.y * 0.6);
      c.hole.uniforms.uOn.value = Math.max(c.on, c.charge);
      (c.hole.uniforms.uTone.value as Color).copy(c.tone);
      c.well.color.copy(c.on ? c.tone : WARM).multiplyScalar(0.35 * c.on);
      c.charge += ((g ? 1 : 0) - c.charge) * (1 - Math.exp(-dt * (g ? 9 : 5)));
      const [far, part] = this.full[i] ?? [0, 0],
        b = c.beam.uniforms;
      for (const m of [c.dial, c.plume]) {
        m.uniforms.uOn.value = c.charge;
        (m.uniforms.uTone.value as Color).copy(c.tone);
      }
      c.dial.uniforms.uPart.value = part;
      if (g && b.uAt.value > 6) (b.uTone.value as Color).copy(c.tone);
      b.uAt.value += dt * 34;
      if (b.uAt.value > 36) b.uPulse.value = 0;
      b.uFull.value = far;
      b.uOn.value = c.charge;
      b.uTide.value = this.tide;
      if (g && !calm)
        for (let k = dt * (30 + 50 * part); k > Math.random(); k--)
          this.dust.rise(this.x(i), -NEAR - Math.random() * far, c.tone, this.time);
    }
    for (const p of this.pops) {
      p.age = Math.min(1, p.age + dt / 0.55);
      p.is.visible = p.age < 1;
      if (!p.is.visible) continue;
      p.is.scale.set(1.7, 1, 1.45);
      p.ring.uniforms.uAge.value = p.age;
      p.ring.uniforms.uTone.value.copy(p.tone).multiplyScalar(0.9);
    }
    this.shards.move(dt);
    this.render();
    if (dt) this.watch();
  }
  /** `l`: how much light there is, up to 1 */
  private lamps(l: number, breath = 1) {
    this.u.uLight.value.set(0.75 + 0.35 * l, (0.3 + 0.85 * l) * breath, 0.1 + 0.8 * l * l);
    this.halos.uniforms.uAll.value = (0.3 + 0.8 * l) * breath;
    this.globes.color.copy(HOT).multiplyScalar(0.55 + 1.3 * l);
    this.scenery?.color.setScalar(0.62 + 0.42 * l);
    this.scene.environmentIntensity = 0.55 + 0.5 * l;
    if (this.seats) (this.seats.material as MeshBasicMaterial).color.setScalar(0.22 + 0.72 * l);
  }
  /** The bays go by, and with each one there are others in the boxes. Metres. */
  private stroll(travel: number) {
    const off = ((travel % BAY) + BAY) % BAY,
      first = Math.round((travel - off) / BAY),
      n = this.people;
    // The one beside the eye was a bay further on
    this.bays.position.z = off;
    this.u.uTravel.value = off;
    if (first === this.seated || !n) return;
    this.seated = first;
    const who = this.seats!.geometry.getAttribute('who') as BufferAttribute;
    for (let i = 0; i < who.count; i++) who.setX(i, ((((i + 4 + first * 4) * 7) % n) + n) % n);
    who.needsUpdate = true;
  }
  private render() {
    const gl = this.gl,
      { mirror, light, still } = RUNGS[this.rung];
    gl.clear();
    this.floor.material.uniforms.uMirror.value = mirror ? 1 : 0;
    if (mirror && !still) this.upside();
    this.carve(!!light);
    // What is under the floor is already there
    const b = this.scene.background;
    if (mirror && !still) this.scene.background = null;
    gl.render(this.scene, this.eye);
    this.scene.background = b;
  }
  /** The hall upside down, which is what the floor lets through */
  private upside() {
    const w = this.world,
      over = this.scene.children.filter((x) => x !== w),
      seen = over.map((x) => x.visible);
    this.carve(true);
    over.forEach((x) => (x.visible = false));
    w.scale.y = -1;
    w.updateMatrixWorld(true);
    this.gl.render(this.scene, this.eye);
    w.scale.y = 1;
    over.forEach((x, i) => (x.visible = seen[i]));
  }
  private carve(light: boolean) {
    for (const s of this.shape) s.is.geometry = light ? s.light : s.full;
  }

  /* ── The hall in a photograph ── */
  /** What is in front of the eye, as it is drawn */
  private shoot(i: number) {
    const { width, height } = this.gl.domElement,
      had = this.photos[i]?.image as { width: number; height: number } | undefined;
    if (had?.width !== width || had.height !== height) {
      this.photos[i]?.dispose();
      this.photos[i] = new FramebufferTexture(width, height);
    }
    this.gl.copyFramebufferToTexture(this.photos[i]);
  }
  /** What moves while one plays */
  private get alive(): Object3D[] {
    return [
      ...this.scene.children.filter((x) => x !== this.world && x !== this.floor && x !== this.backdrop),
      ...this.world.children.filter((x) => x !== this.house),
    ];
  }
  /** The hall alone, with all that it has, however long it takes */
  private pose(i: number, light: number) {
    const out = this.alive.filter((x) => x.visible),
      gl = this.gl;
    for (const x of out) x.visible = false;
    this.house.visible = this.floor.visible = true;
    this.backdrop.visible = false;
    this.lamps(light);
    this.stroll(0);
    this.floor.material.uniforms.uMirror.value = 1;
    gl.clear();
    this.upside();
    this.carve(false);
    const b = this.scene.background;
    this.scene.background = null;
    gl.render(this.scene, this.eye);
    this.scene.background = b;
    this.shoot(i);
    for (const x of out) x.visible = true;
  }
  /** The photographs are taken again: there are none, or the page has another size */
  private develop() {
    const u = this.backdrop.material.uniforms,
      end = this.over;
    this.taken = true;
    if (end) {
      // From what is seen, to the stage from near
      if (this.backdrop.visible && this.photos.length === 2) {
        this.render();
        this.shoot(0);
        u.uLit.value = 0;
      }
      this.lens(true);
      this.pose(2, [0.08, 0.6, 0.85, 1][end.stars]);
      this.seen = [...new Set([...this.seen, ...this.alive.filter((x) => x.visible)])];
      for (const x of this.alive) x.visible = x === this.dust.points;
      u.uEnd.value = this.photos[2];
    } else {
      this.lens();
      this.pose(0, DARK);
      this.pose(1, 1);
      u.uNear.value = 0;
    }
    u.uDark.value = this.photos[0];
    u.uFull.value = this.photos[1];
    this.house.visible = this.floor.visible = false;
    this.backdrop.visible = true;
  }

  /* ── What the device can do ── */
  private step(rung: number) {
    if (RUNGS[this.rung].still && !RUNGS[rung].still) {
      this.house.visible = this.floor.visible = true;
      this.backdrop.visible = false;
    }
    this.rung = rung;
    this.pixels();
  }
  /**
   * Everything is prepared before the music, and not when it is first seen: a picture that is painted or a program that is made on the way is a jump. And
   * the step is found on which this device goes easily. -> false if there is none
   */
  async warm(run: Run, beats: number[]): Promise<boolean> {
    const gl = this.gl,
      at = run.gems[0]?.at ?? 0,
      c = gl.getContext(),
      dot = new Uint8Array(4),
      breathe = () => new Promise((ok) => setTimeout(ok)),
      drawn = () => {
        const t = performance.now();
        this.draw(run, at - 1, beats, 0);
        // It does not answer until all is drawn
        c.readPixels(0, 0, 1, 1, c.RGBA, c.UNSIGNED_BYTE, dot);
        return performance.now() - t;
      };
    // As many notes as can be seen at once
    let most = 1;
    for (let i = 0, j = 0; i < run.gems.length; i++) {
      while (run.gems[i].at - run.gems[j].at > ((END + 1) / SPEED) * run.rate) j++;
      most = Math.max(most, i - j + 2);
    }
    for (let i = 0; i < Math.min(60, most); i++) this.coin(i);
    const skins = new Set(run.gems.flatMap((g) => [this.skin(g, false), this.skin(g, true)])),
      trial = new Group(),
      plate = new PlaneGeometry(0.01, 0.01);
    let k = 0;
    for (const m of skins) {
      gl.initTexture(m.map!);
      trial.add(new Mesh(plate, m));
      if (++k % 8 === 0) await breathe();
    }
    if (this.gone) return true;
    trial.position.z = -3;
    this.scene.add(trial);
    const hidden: Object3D[] = [];
    this.notes(run, at - 1);
    this.scene.traverse((x) => {
      if (!x.visible && x !== this.backdrop) hidden.push(x);
    });
    for (const x of hidden) x.visible = true;
    this.lamps(this.level);
    this.render();
    for (const x of hidden) x.visible = false;
    this.scene.remove(trial);
    plate.dispose();
    drawn();
    if ((globalThis as { __still?: boolean }).__still) return true;
    for (;;) {
      const l: number[] = [];
      for (let i = 0; i < 6 && !(l.length > 1 && l[l.length - 1] > 4 * LIMIT); i++) {
        l.push(drawn());
        await breathe();
        if (this.gone) return true;
      }
      // The first ones wake it up
      const took = Math.min(...l.slice(1)),
        next = this.lower(took > 3 * LIMIT);
      this.tried.push([this.rung, Math.round(took * 10) / 10]);
      if (took < LIMIT || next === this.rung)
        // Where it has stood once it stands: a device that is busy for a moment does not lose its theatre
        return (Hall.stood ||= this.pace !== 'auto' || this.rung < RUNGS.length - 1 || took < TOO_MUCH);
      this.step(next);
    }
  }
  /** it has been good enough here, since the app was opened */ private static stood = false;
  /** What each step took, for whoever wants to know */ readonly tried: [rung: number, ms: number][] = [];
  /** The next step down. `far`: it is so slow that there is no use in trying them one by one */
  private lower(far: boolean) {
    const last = this.pace === 'moving' ? STILL - 1 : RUNGS.length - 1,
      next = Math.min(last, this.rung + 1);
    return far ? Math.min(last, Math.max(STILL, next)) : next;
  }
  /** If even so it cannot keep up with the music, it goes down a step, and stays there also the next time */
  private watch() {
    const now = performance.now(),
      took = (now - this.last) / 1000;
    this.last = now;
    // It was put aside for a while
    if (took > 0.5 || (globalThis as { __still?: boolean }).__still) return;
    this.slow += took;
    this.many++;
    if (this.slow < 1.6 || this.many < 12) return;
    const mean = this.slow / this.many,
      { before } = this;
    this.slow = this.many = this.before = 0;
    // Where going down was of no use, it is the screen that is slow (some save the battery like that)
    if (before && mean < before * 0.9) this.settle(this.rung);
    if (mean < 0.0215 || (before && mean > before * 0.93)) return;
    const next = this.lower(mean > 0.045);
    if (next === this.rung || this.over) return;
    this.before = mean;
    this.step(next);
    // What it takes to change does not count
    this.last = -1e9;
  }
  end() {
    if (this.gone) return;
    this.gone = true;
    this.scene.traverse((o) => {
      const m = o as Mesh;
      m.geometry?.dispose();
      for (const x of [m.material ?? []].flat() as MeshBasicMaterial[]) {
        x.map?.dispose();
        x.dispose();
      }
    });
    for (const t of this.photos) t.dispose();
    this.scene.environment?.dispose();
    this.gl.dispose();
    this.gl.forceContextLoss();
  }
}
