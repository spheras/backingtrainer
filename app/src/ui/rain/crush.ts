import {
  type Color,
  Color as Tone,
  ConeGeometry,
  InstancedMesh,
  Matrix4,
  Mesh,
  MeshStandardMaterial,
  PlaneGeometry,
  Quaternion,
  ShaderMaterial,
  type Texture,
  Vector3,
} from 'three';
/** What is done to a note when it is hit (hall.ts): it breaks, and the hole swallows the pieces. */

/** A hole in the road, with its depth, painted on a disc: the ray of each point is followed down to the wall or to the bottom. Its middle is the one of the ring. */
export function hole(letter: Texture, rx: number, rz: number) {
  const m = new ShaderMaterial({
    uniforms: {
      uMap: { value: letter },
      uTone: { value: new Tone() },
      uOn: { value: 0 },
      uTime: { value: 0 },
      uSize: { value: [rx, rz] },
    },
    transparent: true,
    vertexShader: `varying vec2 vP; varying vec3 vD; void main(){ vP = position.xz; vec4 w = modelMatrix * vec4(position, 1.); vD = w.xyz - cameraPosition; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `precision highp float; varying vec2 vP; varying vec3 vD; uniform sampler2D uMap; uniform vec3 uTone; uniform float uOn; uniform vec2 uSize;
      const float DEEP = .95;
      void main(){ float r = length(vP); if (r > 1.) discard;
        vec3 d = normalize(vD); vec2 q = d.xz / uSize; float k = -d.y;
        float a = dot(q, q), b = dot(vP, q), c = dot(vP, vP) - 1.;
        float wall = (-b + sqrt(max(0., b * b - a * c))) / a, floor_ = DEEP / k, t = min(wall, floor_), y = t * k;
        vec2 at = vP + q * t; vec3 col;
        if (floor_ < wall) {
          float o = length(at); vec4 l = texture2D(uMap, vec2(at.x, -at.y) * .62 + .5);
          col = vec3(.006, .004, .003) + uTone * uOn * 1.5 * exp(-o * o * 1.6) + vec3(.95, .72, .36) * l.a * (.5 + uOn);
        } else {
          // Turned brass, with its rings, that gets dark as it goes down
          float g = atan(at.x, at.y), turn = .5 + .5 * sin(y * 46.), lit = .35 + .65 * pow(.5 + .5 * cos(g + .7), 2.);
          col = vec3(.5, .27, .085) * (.18 + .82 * turn * turn) * lit * exp(-y * 4.2) * .75 + uTone * uOn * (.25 + 1.1 * smoothstep(0., DEEP, y));
        }
        gl_FragColor = vec4(col * smoothstep(1., .93, r), 1.);
        #include <colorspace_fragment>
      }`,
  });
  const x = new Mesh(new PlaneGeometry(2, 2).rotateX(-Math.PI / 2), m);
  x.scale.set(rx, 1, rz);
  x.position.y = 0.012;
  x.renderOrder = 2;
  return x;
}

interface Bit {
  p: Vector3;
  v: Vector3;
  turn: Vector3;
  a: number;
  size: number;
  age: number;
  /** the hole it goes back to */ to: Vector3;
  gold: boolean;
  tone: Color;
}
/** The pieces of the enamel. They jump, and then their hole draws them in, so that the road is clear again in half a second. */
export class Shards {
  readonly is: InstancedMesh;
  private l: Bit[] = [];
  constructor(private many: number) {
    // A splinter with three edges
    const g = new ConeGeometry(1, 0.7, 3, 1).toNonIndexed();
    g.computeVertexNormals();
    const m = new MeshStandardMaterial({ roughness: 0.14, metalness: 0.2, envMapIntensity: 1.8 });
    // They have the light of the note that they were
    m.onBeforeCompile = (s) =>
      (s.fragmentShader = s.fragmentShader.replace(
        '#include <emissivemap_fragment>',
        '#include <emissivemap_fragment>\ntotalEmissiveRadiance += vColor.rgb * .62;',
      ));
    this.is = new InstancedMesh(g, m, many);
    this.is.frustumCulled = false;
    this.is.count = 0;
    this.is.setColorAt(0, new Tone('#fff'));
  }
  break(at: Vector3, tone: Color, r: number, n: number, strength: number) {
    for (let i = 0; i < n; i++) {
      const a = ((i + Math.random() * 0.8) / n) * Math.PI * 2,
        far = r * (0.3 + 0.55 * Math.random()),
        out = (1.1 + Math.random() * 1.5) * strength;
      this.l.push({
        p: new Vector3(at.x + Math.cos(a) * far, 0.12, at.z + Math.sin(a) * far * 0.8),
        v: new Vector3(Math.cos(a) * out, (2.6 + Math.random() * 2.6) * strength, Math.sin(a) * out * 0.8),
        turn: new Vector3(Math.random() - 0.5, Math.random() - 0.5, Math.random() - 0.5).normalize(),
        a: Math.random() * 6,
        size: r * (0.13 + 0.2 * Math.random()),
        age: 0,
        to: at,
        gold: Math.random() < 0.28,
        tone,
      });
    }
    if (this.l.length > this.many) this.l.splice(0, this.l.length - this.many);
  }
  move(dt: number) {
    const m = new Matrix4(),
      q = new Quaternion(),
      s = new Vector3();
    this.l = this.l.filter((b) => (b.age += dt) < 0.62 && b.p.y > -0.3);
    this.l.forEach((b, i) => {
      const pull = Math.max(0, (b.age - 0.17) / 0.4);
      b.v.y -= 15 * dt;
      b.p.addScaledVector(b.v, dt * (1 - Math.min(1, pull)));
      const k = 1 - Math.exp(-dt * 34 * pull * pull);
      b.p.x += (b.to.x - b.p.x) * k;
      b.p.z += (b.to.z - b.p.z) * k;
      b.p.y += (0.05 - b.p.y) * k;
      if (b.p.y < 0.04) {
        b.p.y = 0.04;
        b.v.y = Math.abs(b.v.y) * 0.35;
      }
      b.a += dt * 13;
      s.setScalar(b.size * Math.min(1, (0.62 - b.age) / 0.16));
      m.compose(b.p, q.setFromAxisAngle(b.turn, b.a), s);
      this.is.setMatrixAt(i, m);
      this.is.setColorAt(i, b.gold ? GOLD : b.tone);
    });
    this.is.count = this.l.length;
    this.is.instanceMatrix.needsUpdate = true;
    if (this.is.instanceColor) this.is.instanceColor.needsUpdate = true;
  }
}
const GOLD = new Tone('#f0c169');
