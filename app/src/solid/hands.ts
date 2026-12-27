import {
  Color,
  Euler,
  Group,
  type Mesh,
  type MeshStandardMaterial,
  type Object3D,
  Quaternion,
  SkinnedMesh,
} from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import file from './hand.glb?url';

/**
 * Two hands that hold the instrument. There is only one, that of the app (tools/blender/hand.py), and the left one is its reflection. What each finger
 * does on each part comes with the model (`hands`, in the extras of its scene), and it is only the angles of its joints: tools/blender/grip.py.
 */
export interface Grasp {
  /** units of the instrument for each one of the hand */ size: number;
  left?: Hold;
  right?: Hold;
}
interface Hold {
  at: number[];
  turn: number[];
  /** finger -> part, or `up` when it waits -> angles, in degrees */ fingers: Record<
    string,
    Record<string, number[]>
  >;
}
type Axis = 'x' | 'y' | 'z';
/** What each angle turns: which joint, and about what. As in grip.py */
const FINGER: [number, Axis][] = [
    [0, 'z'],
    [0, 'x'],
    [1, 'x'],
    [2, 'x'],
  ],
  THUMB: [number, Axis][] = [
    [0, 'z'],
    [0, 'y'],
    [0, 'x'],
    [1, 'x'],
    [2, 'x'],
    [3, 'x'],
  ];
const NAMES = ['thumb', 'index', 'middle', 'ring', 'little'];

/** What comes with a model is checked: it is from somebody else */
export function graspOf(x: unknown): Grasp | null {
  const g = x as Grasp,
    list = (l: unknown, n: number) =>
      Array.isArray(l) && l.length === n && l.every((v) => Number.isFinite(v)),
    hold = (h?: Hold) =>
      !h ||
      (list(h.at, 3) &&
        list(h.turn, 4) &&
        Object.entries(h.fingers ?? {}).every(
          ([f, poses]) =>
            NAMES.includes(f) &&
            Object.values(poses).every((p) => list(p, f === 'thumb' ? THUMB.length : FINGER.length)),
        ));
  return g && Number.isFinite(g.size) && (g.left ?? g.right) && hold(g.left) && hold(g.right) ? g : null;
}

interface Finger {
  joints: { node: Object3D; rest: Quaternion; from: Quaternion; to: Quaternion }[];
  poses: Record<string, Quaternion[]>;
  now: string;
  glow: number[];
  lit: number;
  want: number;
  warm: Color;
}

export async function hands(g: Grasp, tints: Record<'left' | 'right', Color>) {
  const { scene } = await new GLTFLoader().loadAsync(file),
    group = new Group(),
    all: Finger[] = [];
  for (const side of ['left', 'right'] as const) {
    const h = g[side];
    if (!h) continue;
    const it = clone(scene),
      place = new Group(),
      mirror = new Group();
    place.add(it);
    place.position.fromArray(h.at);
    place.quaternion.fromArray(h.turn);
    place.scale.setScalar(g.size);
    mirror.add(place);
    if (side === 'left') mirror.scale.x = -1;
    group.add(mirror);
    // The tips that press take the colour of their key, that is under them
    const glow = { value: new Array<number>(24).fill(0) },
      warm = { value: tints[side] };
    let bones: Object3D[] = [];
    it.traverse((o) => {
      if (!(o instanceof SkinnedMesh)) return;
      const mesh = o as SkinnedMesh & Mesh;
      bones = mesh.skeleton.bones;
      mesh.frustumCulled = false;
      const m = (mesh.material as MeshStandardMaterial).clone();
      m.onBeforeCompile = (s) => {
        s.uniforms.glow = glow;
        s.uniforms.warm = warm;
        s.vertexShader = s.vertexShader
          .replace('#include <common>', '#include <common>\nuniform float glow[24];\nvarying float vGlow;')
          .replace(
            '#include <skinning_vertex>',
            '#include <skinning_vertex>\nvGlow = 0.0;\nfor (int i = 0; i < 4; i++) vGlow += skinWeight[i] * glow[int(skinIndex[i])];',
          );
        s.fragmentShader = s.fragmentShader
          .replace('#include <common>', '#include <common>\nuniform vec3 warm;\nvarying float vGlow;')
          .replace(
            '#include <color_fragment>',
            '#include <color_fragment>\ndiffuseColor.rgb = mix(diffuseColor.rgb, warm, 0.8 * smoothstep(0.35, 1.0, vGlow));',
          );
      };
      mesh.material = m;
    });
    for (const [name, poses] of Object.entries(h.fingers)) {
      const plan = name === 'thumb' ? THUMB : FINGER,
        nodes = Array.from({ length: name === 'thumb' ? 4 : 3 }, (_, i) => it.getObjectByName(name + i)!),
        rest = nodes.map((n) => n.quaternion.clone());
      const turned: Record<string, Quaternion[]> = {};
      for (const [part, angles] of Object.entries(poses)) {
        turned[part] = rest.map((r) => r.clone());
        plan.forEach(([j, axis], k) => {
          const a = (angles[k] * Math.PI) / 180;
          turned[part][j].multiply(
            new Quaternion().setFromEuler(
              new Euler(+(axis === 'x') * a, +(axis === 'y') * a, +(axis === 'z') * a),
            ),
          );
        });
      }
      const now = 'up' in turned ? 'up' : Object.keys(turned)[0],
        i = bones.indexOf(nodes[nodes.length - 1]);
      nodes.forEach((n, j) => n.quaternion.copy(turned[now][j]));
      all.push({
        joints: nodes.map((node, j) => ({
          node,
          rest: rest[j],
          from: node.quaternion.clone(),
          to: turned[now][j],
        })),
        poses: turned,
        now,
        glow: glow.value,
        lit: i,
        want: 0,
        warm: tints[side],
      });
    }
  }
  return {
    group,
    /** Each finger goes to what it presses, or waits over its place. `lit`: what is to be touched now, which only shines */
    hold(on: (part: string) => boolean, lit: (part: string) => boolean) {
      for (const f of all) {
        const parts = Object.keys(f.poses).filter((p) => p !== 'up'),
          to = parts.find(on) ?? parts.find(lit) ?? (parts.includes('hold') ? 'hold' : 'up');
        f.want = parts.some(on) ? 1 : parts.some(lit) ? 0.75 : 0;
        if (to === f.now) continue;
        f.now = to;
        f.joints.forEach((j, k) => (j.to = f.poses[to][k]));
      }
    },
    /** -> whether there is still something moving. `k`: how much of the way, from 0 to 1 */
    step(k: number) {
      let more = false;
      for (const f of all) {
        for (const j of f.joints) {
          if (j.node.quaternion.angleTo(j.to) > 0.004) {
            j.node.quaternion.slerp(j.to, k);
            more = true;
          } else j.node.quaternion.copy(j.to);
        }
        const d = f.want - f.glow[f.lit];
        if (Math.abs(d) > 0.01) {
          f.glow[f.lit] += d * k;
          more = true;
        } else f.glow[f.lit] = f.want;
      }
      return more;
    },
  };
}
