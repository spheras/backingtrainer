import {
  AdditiveBlending,
  type Color,
  Color as Tone,
  CylinderGeometry,
  DoubleSide,
  Mesh,
  NormalBlending,
  PlaneGeometry,
  ShaderMaterial,
} from 'three';
/** What a note is charged with while it is held (hall.ts): it goes up its trail from the ring, and when it gets to the end it leaves along the road. Metres. */
type U<T> = { value: T };
export interface Around {
  uTime: U<number>;
  uHaze: U<Color>;
}
const NOISE = `
float hash(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
float noise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(hash(i), hash(i + vec2(1., 0.)), f.x), mix(hash(i + vec2(0., 1.)), hash(i + 1.), f.x), f.y); }
float smoke(vec2 p){ return noise(p) * .6 + noise(p * 2.1 + 7.) * .3 + noise(p * 4.3 + 3.) * .1; }`;

/** Half a tube, from z = 0 to −1 */
export const TUBE = () =>
  new CylinderGeometry(1, 1, 1, 14, 28, true, -Math.PI / 2, Math.PI)
    .rotateX(-Math.PI / 2)
    .translate(0, 0, -0.5);
/** The trail of a long note: a tube of glass, which fills up */
export const trail = (u: Around) =>
  new ShaderMaterial({
    uniforms: {
      ...u,
      uTone: { value: new Tone() },
      /** how long it is, and how far it is full */ uLong: { value: 1 },
      uFull: { value: 0 },
      /** it is being held; it got away */ uOn: { value: 0 },
      uLost: { value: 0 },
    },
    transparent: true,
    side: DoubleSide,
    blending: NormalBlending,
    vertexShader: `varying float vS; varying float vX; varying float vZ; uniform float uLong; uniform float uOn; uniform float uFull; uniform float uTime;
      void main(){ vS = -position.z * uLong; vX = position.x; vec3 p = position;
        // It swells where the energy goes by
        float in_ = uOn * smoothstep(uFull + .1, uFull - .5, vS);
        p.xy *= 1. + in_ * (.14 + .1 * sin(vS * 3.4 - uTime * 13.)) + uOn * .45 * exp(-pow((vS - uFull) / .3, 2.));
        vec4 q = modelViewMatrix * vec4(p, 1.); vZ = -q.z; gl_Position = projectionMatrix * q; }`,
    fragmentShader: `precision highp float; varying float vS; varying float vX; varying float vZ;
      uniform vec3 uTone; uniform vec3 uHaze; uniform float uLong; uniform float uFull; uniform float uOn; uniform float uLost; uniform float uTime; ${NOISE}
      void main(){
        float x = vX, side = pow(abs(x), 3.), t = uTime;
        vec3 glass = uTone * (.3 + .55 * side) + vec3(1., .95, .85) * .35 * exp(-pow((x + .42) / .13, 2.));
        // It comes from the ring and goes away from it, in two threads that turn around each other
        float n = smoke(vec2(x * 1.7 + 3., vS * 1.25 - t * 4.6)), w = .5 * sin(vS * 2.6 - t * 8.);
        float threads = .05 / (abs(x - w) + .05) + .05 / (abs(x + w) + .05);
        vec3 hot = mix(uTone, vec3(1., .93, .74), .72), mana = uTone * (.12 + 1.05 * n) + hot * threads * (.4 + .5 * n);
        float in_ = uOn * smoothstep(uFull + .08, uFull - .28, vS), crest = uOn * exp(-pow((vS - uFull) / .16, 2.));
        vec3 c = mix(glass, mana, in_) + hot * crest * .9;
        c = mix(c, vec3(.16, .19, .21), uLost);
        float a = mix(.62 + .3 * side, .95, max(in_, crest)) * mix(1., .4, uLost) * smoothstep(0., .22, uLong - vS + .02);
        c = mix(c, uHaze, smoothstep(20., 46., vZ));
        gl_FragColor = vec4(c, a);
        #include <colorspace_fragment>
      }`,
  });

/** The light over a lane, on the road: around what is held, what runs along it when a note is hit, and a slow tide when all goes well */
export const beam = (u: Around) =>
  new ShaderMaterial({
    uniforms: {
      ...u,
      uTone: { value: new Tone() },
      /** where the pulse goes, and how strong it is */ uAt: { value: 0 },
      uPulse: { value: 0 },
      /** how far there is light around what is held */ uFull: { value: 0 },
      uOn: { value: 0 },
      uTide: { value: 0 },
    },
    transparent: true,
    depthWrite: false,
    blending: AdditiveBlending,
    vertexShader: `varying vec2 vP; void main(){ vP = vec2(position.x, -position.z); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`,
    fragmentShader: `precision highp float; varying vec2 vP; uniform vec3 uTone; uniform float uAt; uniform float uPulse; uniform float uFull; uniform float uOn; uniform float uTide; uniform float uTime;
      void main(){ float x = vP.x, s = vP.y, core = exp(-x * x * 90.), wide = exp(-x * x * 9.);
        float back = s - uAt, p = uPulse * (exp(-pow(back / .5, 2.)) * (wide * .8 + core) + step(back, 0.) * exp(back * .55) * core * .9) * step(0., s + .3);
        float on = uOn * wide * smoothstep(uFull + .5, uFull - .6, s) * smoothstep(-.8, .2, s) * (.5 + .16 * sin(s * 3. - uTime * 9.));
        float tide = uTide * core * pow(.5 + .5 * sin(s * .55 - uTime * 2.6), 6.) * .9;
        vec3 c = uTone * (p + on) + vec3(1., .72, .32) * tide;
        gl_FragColor = vec4(c * smoothstep(33., 18., s), 1.); }`,
  });

/** What rises from a ring while it is held */
export const plume = (u: Around) =>
  new ShaderMaterial({
    uniforms: { ...u, uTone: { value: new Tone() }, uOn: { value: 0 } },
    transparent: true,
    depthWrite: false,
    blending: AdditiveBlending,
    vertexShader: `varying vec2 vP; void main(){ vP = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`,
    fragmentShader: `precision highp float; varying vec2 vP; uniform vec3 uTone; uniform float uOn; uniform float uTime; ${NOISE}
      void main(){ float y = vP.y, x = (vP.x * 2. - 1.) * (1.05 + .5 * y);
        float n = smoke(vec2(x * 2.6, y * 2.4 - uTime * 2.3)), v = smoothstep(.95, .2, abs(x) + y * .35) * pow(1. - y, 1.7) * smoothstep(0., .08, y);
        float veil = smoothstep(.34, .8, n + .22 * (1. - y)) * v;
        gl_FragColor = vec4(mix(uTone, vec3(1., .9, .7), .25 * veil) * veil * uOn * .85, 1.); }`,
  });

/** How much of a long note is already played, around its ring */
export const dial = () =>
  new ShaderMaterial({
    uniforms: { uTone: { value: new Tone() }, uOn: { value: 0 }, uPart: { value: 0 } },
    transparent: true,
    depthWrite: false,
    blending: AdditiveBlending,
    vertexShader: `varying vec2 vP; void main(){ vP = uv * 2. - 1.; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`,
    fragmentShader: `varying vec2 vP; uniform vec3 uTone; uniform float uOn; uniform float uPart;
      void main(){ float r = length(vP), a = fract(atan(vP.x, vP.y) / 6.28318 + 1.), k = exp(-pow((r - .86) / .045, 2.)), in_ = smoothstep(.012, -.012, a - uPart);
        gl_FragColor = vec4((mix(uTone, vec3(1., .9, .68), .45) * in_ * 1.1 + uTone * .16) * k * uOn, 1.); }`,
  });
/** Lying on the road, as large as twice its scale */
export const lying = (m: ShaderMaterial, order: number) => {
  const x = new Mesh(new PlaneGeometry(2, 2).rotateX(-Math.PI / 2), m);
  x.renderOrder = order;
  return x;
};
