import {
  Box3,
  Color,
  DirectionalLight,
  Group,
  Mesh,
  type MeshStandardMaterial,
  NeutralToneMapping,
  type Object3D,
  PerspectiveCamera,
  PMREMGenerator,
  Quaternion,
  Raycaster,
  Scene,
  Vector2,
  Vector3,
  WebGLRenderer,
} from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { graspOf, hands } from './hands';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

/** An instrument that can be turned (`model.glb` of the teacher). Each part is a node with its name; `turn`, in its extras, are the degrees it
 *  turns about its own x when it is pressed; `with`, the ones that take it along; `cover`, that it closes a hole, and is only seen then. `view`, in the extras of the scene: `span`, what is shown of it, when it is more than where the
 *  fingers go, `under`, the degrees it turns to be seen from behind (0: there is
 *  nothing to see), `thick`, its height on the board, when it is more than a tube, and `mine`, where the eye is and what it looks at, as whoever plays. It lies along x with the mouth at the left, y goes up on the board and
 *  z towards whoever looks at it, and it is 1000 long. It is only drawn when something changes. */
export type Side = 'front' | 'mine' | 'under';
export interface Held {
  on: (id: string) => boolean;
  half: (id: string) => boolean;
  lit: (id: string) => boolean;
  no: (id: string) => boolean;
  right: (id: string) => boolean;
}
interface Key {
  node: Group;
  rest: Quaternion;
  turn: number;
  with: string[];
  cover: boolean;
  skin: MeshStandardMaterial[];
  plain: Color[];
  metal: number[];
  at: number;
  to: number;
  lit?: boolean;
}
const LEFT = new Color('#ffa51f'),
  RIGHT = new Color('#ff5f3a'),
  GREY = new Color('#5c6b70'),
  X = new Vector3(1, 0, 0);

export async function stage(
  canvas: HTMLCanvasElement,
  data: ArrayBuffer,
  touched: string[],
  calm: boolean,
  lost: () => void,
  drawn: () => void,
) {
  const gl = new WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'low-power' });
  gl.toneMapping = NeutralToneMapping;
  gl.setPixelRatio(Math.min(2, devicePixelRatio));
  const { scene: model } = await new GLTFLoader().parseAsync(data, ''),
    scene = new Scene(),
    cam = new PerspectiveCamera(24, 1, 5, 9000),
    body = new Group(), // turns with the finger
    room = new PMREMGenerator(gl),
    env = room.fromScene(new RoomEnvironment(), 0.03);
  scene.environment = env.texture;
  scene.environmentIntensity = 0.75;
  const sun = new DirectionalLight('#fff3df', 1.6);
  sun.position.set(-300, 500, 900);
  scene.add(sun, body);
  body.add(model);
  room.dispose();

  const keys = new Map<string, Key>();
  for (const node of model.children) {
    const more = node.userData as { turn?: number; with?: string[]; cover?: boolean },
      skin: MeshStandardMaterial[] = [];
    node.traverse((o) => {
      if (o instanceof Mesh) {
        o.material = (o.material as MeshStandardMaterial).clone();
        skin.push(o.material as MeshStandardMaterial);
      }
    });
    keys.set(node.name, {
      node: node as Group,
      rest: node.quaternion.clone(),
      turn: ((more.turn ?? 0) * Math.PI) / 180,
      with: more.with ?? [],
      cover: !!more.cover,
      skin,
      plain: skin.map((m) => m.color.clone()),
      metal: skin.map((m) => m.metalness),
      at: 0,
      to: 0,
    });
  }
  const middle = new Map(
      touched.flatMap((id) => {
        const k = keys.get(id);
        return k ? [[id, new Box3().setFromObject(k.node).getCenter(new Vector3())] as const] : [];
      }),
    ),
    v3 = new Vector3(),
    // A little inside of its lower end, on its face; and the same at its side
    feet = new Map(
      touched.flatMap((id) => {
        const k = keys.get(id);
        if (!k) return [];
        const { min, max } = new Box3().setFromObject(k.node),
          y = min.y + (max.x - min.x) * 0.62;
        return [[id, [new Vector3((min.x + max.x) / 2, y, max.z), new Vector3(max.x, y, max.z)]] as const];
      }),
    ),
    span = [...middle.values()].map((v) => v.x),
    // Where the fingers go, and what is shown of it: that, unless the model says otherwise
    [first, end] = [Math.min(...span) - 26, Math.max(...span) + 26],
    view = (model.userData.view ?? {}) as {
      span?: [number, number];
      under?: number;
      thick?: number;
      mine?: [[number, number, number], [number, number, number]];
    },
    level = [...middle.values()].reduce((a, v) => a + v.y, 0) / middle.size || 0,
    [from, to] = view.span ?? [first, end],
    under = (-(view.under ?? 100) * Math.PI) / 180;

  const grasp = graspOf(model.userData.hands);
  let two: Awaited<ReturnType<typeof hands>> | null = null,
    coming = false,
    shown = false,
    was: Held | null = null;
  let wide = 1,
    high = 1,
    side: Side = 'front',
    /** about its own length, and about the upright */ roll = 0,
    yaw = 0,
    want = { roll: 0, yaw: 0 },
    frame = 0,
    last = 0,
    gone = false,
    zoom = 1,
    /** where it is looked at, along it */ focus = (from + to) / 2,
    aim = focus;
  /** In a place that is not wide, it goes from corner to corner: it is longer that way */
  function place() {
    const ratio = wide / high,
      half = (24 * Math.PI) / 360,
      long = to - from,
      thick = view.thick ?? (shown ? Math.max(112, grasp!.size * 480) : 112);
    let lean = 0,
      far = 0;
    if (side === 'mine') {
      // From the mouth, looking along the tube: what whoever plays sees when they look down
      cam.fov = ratio > 1.6 ? 34 : view.mine ? 62 : 50;
      const [eye, to] = view.mine ?? [
        [first - 90, -130, 210],
        [first + 130, 0, 0],
      ];
      cam.position.set(...eye);
      if (shown && !view.mine) cam.position.set(first - 210, -230, 330);
      cam.up.set(view.mine ? 0 : 0.5, 1, 0);
      cam.lookAt(...to);
      cam.updateProjectionMatrix();
      return;
    }
    cam.fov = 24;
    lean = ratio > 3 || view.thick ? 0 : Math.min(0.85, Math.atan2(1, ratio) * 0.9);
    const across = long * Math.cos(lean) + thick * Math.sin(lean),
      up = long * Math.sin(lean) + thick * Math.cos(lean);
    far = (Math.max(across / 2 / (Math.tan(half) * ratio), up / 2 / Math.tan(half)) * 1.05 + 40) / zoom;
    const y = zoom > 1 && view.thick ? level : 0;
    cam.position.set(focus, y, far);
    cam.up.set(Math.sin(lean), Math.cos(lean), 0);
    cam.lookAt(focus, y, 0);
    cam.updateProjectionMatrix();
  }
  function draw(now: number) {
    frame = 0;
    if (gone) return;
    const dt = calm ? 1 : Math.min(1, (last ? now - last : 16) / 90);
    last = now;
    let more = false;
    const near = (a: number, b: number) => {
      const d = b - a;
      if (Math.abs(d) < 0.002) return b;
      more = true;
      return a + d * dt;
    };
    roll = near(roll, want.roll);
    yaw = near(yaw, want.yaw);
    if (Math.abs(aim - focus) > 0.5) {
      focus += (aim - focus) * dt;
      more = true;
      place();
    }
    for (const k of keys.values()) {
      k.at = near(k.at, k.to);
      if (k.turn) k.node.quaternion.copy(k.rest).multiply(q.setFromAxisAngle(X, k.turn * k.at));
    }
    if (shown && two?.step(calm ? 1 : Math.min(1, dt * 1.5))) more = true;
    body.rotation.set(0, 0, 0);
    body.rotateY(yaw);
    body.rotateX(roll);
    gl.render(scene, cam);
    drawn();
    if (more) ask();
    else last = 0;
  }
  const ray = new Raycaster(),
    q = new Quaternion();
  const ask = () => {
    if (!frame && !gone) frame = requestAnimationFrame(draw);
  };
  const gave = (e: Event) => {
    e.preventDefault();
    lost();
  };
  canvas.addEventListener('webglcontextlost', gave);

  return {
    /** from where it is worth seeing */ sides: (['front', 'mine', 'under'] as Side[]).filter(
      (s) => s !== 'under' || view.under !== 0,
    ),
    size(w: number, h: number) {
      if (!w || !h) return;
      [wide, high] = [w, h];
      gl.setSize(w, h, false);
      cam.aspect = w / h;
      place();
      ask();
    },
    /** From where it is seen */
    see(s: Side) {
      side = s;
      want = { roll: s === 'under' ? under : 0, yaw: 0 };
      // By the shortest way
      roll =
        ((((roll - want.roll + Math.PI) % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI)) -
        Math.PI +
        want.roll;
      place();
      ask();
    },
    /** The finger drags it, in pixels */
    drag(dx: number, dy: number) {
      const { x, y } = cam.up,
        l = Math.hypot(x, y) || 1,
        along = (dx * y - -dy * x) / l,
        over = (dx * x + -dy * y) / l;
      want.roll -= over * 0.011;
      // From near, it slides along the instrument; from far, it turns
      if (zoom > 1 && side !== 'mine') {
        aim = focus = Math.max(
          from,
          Math.min(to, focus - (along * (to - from)) / zoom / Math.max(wide, high)),
        );
        place();
      } else want.yaw = Math.max(-1.1, Math.min(1.1, want.yaw + along * 0.006));
      ask();
    },
    /** Nearer (2.4 times) to what is pressed, or as a whole */
    near(yes: boolean) {
      zoom = yes ? 2.4 : 1;
      const l = [...middle].flatMap(([id, v]) => (keys.get(id)!.to || keys.get(id)!.lit ? [v.x] : [])),
        room = (to - from) / zoom / 2;
      aim = yes
        ? Math.max(from + room, Math.min(to - room, l.length ? Math.min(...l) + room * 0.8 : from + room))
        : (from + to) / 2;
      if (yes) want.yaw = 0;
      place();
      ask();
    },
    /** whether there are hands to hold it */ held: !!grasp,
    /** Brings the hands, or takes them away */
    async grasp(is: boolean) {
      shown = is && !!grasp;
      if (shown && !two && !coming) {
        coming = true;
        try {
          two = await hands(grasp!, { left: LEFT, right: RIGHT });
          if (gone) return;
          body.add(two.group);
          if (was) two.hold((x) => was!.on(x) || was!.half(x), was.lit);
        } finally {
          coming = false;
        }
      }
      if (two) two.group.visible = shown;
      place();
      ask();
    },
    hold(h: Held) {
      was = h;
      two?.hold((x) => h.on(x) || h.half(x), h.lit);
      for (const [id, k] of keys) {
        const is = h.on(id) || h.half(id);
        k.to = is || k.with.some((x) => h.on(x)) ? 1 : 0;
        k.lit = h.lit(id);
        const tint = is || h.lit(id) ? (h.right(id) ? RIGHT : LEFT) : h.no(id) ? GREY : null,
          much = h.on(id) ? 1 : 0.55;
        if (k.cover) k.node.visible = !!tint;
        k.skin.forEach((m, i) => {
          m.color.copy(k.plain[i]);
          m.metalness = k.metal[i];
          m.emissive.setRGB(0, 0, 0);
          if (!tint) return;
          m.color.lerp(tint, much);
          m.metalness *= 0.45;
          m.emissive.copy(tint).multiplyScalar(0.22 * much);
        });
      }
      ask();
    },
    /** Where the end of a key that is nearest to whoever plays is on the canvas, in pixels, and how wide the key is there; null if it is seen from behind */
    foot(id: string): [x: number, y: number, wide: number] | null {
      const f = feet.get(id);
      if (!f) return null;
      const [a, b] = f.map((v) => v.clone().applyMatrix4(body.matrixWorld)),
        out = v3.set(0, 0, 1).applyQuaternion(body.quaternion).dot(cam.position) > 0;
      a.project(cam);
      b.project(cam);
      return out
        ? [((a.x + 1) / 2) * wide, ((1 - a.y) / 2) * high, Math.hypot((b.x - a.x) * wide, (b.y - a.y) * high)]
        : null;
    },
    /** The part that is at a point of the canvas, in pixels; or else the nearest one, among those that are not behind the tube */
    at(x: number, y: number, most = 30): string | null {
      ray.setFromCamera(new Vector2((2 * x) / wide - 1, 1 - (2 * y) / high), cam);
      for (let o: Object3D | null = ray.intersectObject(model)[0]?.object ?? null; o; o = o.parent)
        if (middle.has(o.name)) return o.name;
      let best: string | null = null,
        d = most;
      const v = new Vector3(),
        c = new Vector3();
      for (const [id, m] of middle) {
        v.copy(m).applyMatrix4(body.matrixWorld);
        // Which side of the tube it is on, seen from here
        c.set(m.x, 0, 0).applyMatrix4(body.matrixWorld);
        if (v.clone().sub(c).dot(cam.position.clone().sub(c)) < 0) continue;
        v.project(cam);
        const w = Math.hypot(((v.x + 1) / 2) * wide - x, ((1 - v.y) / 2) * high - y);
        if (w < d) [best, d] = [id, w];
      }
      return best;
    },
    end() {
      gone = true;
      cancelAnimationFrame(frame);
      canvas.removeEventListener('webglcontextlost', gave);
      scene.traverse((o) => {
        if (o instanceof Mesh) {
          o.geometry.dispose();
          (o.material as MeshStandardMaterial).dispose();
        }
      });
      env.dispose();
      gl.dispose();
      gl.forceContextLoss();
    },
  };
}
