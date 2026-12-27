import type { Hands, Part } from './teachers';

/**
 * Where a drawn hand goes: five fingers that rest on the parts of an instrument, or in the air when it has none for them. Pure; it is drawn by
 * ui/HandShape.vue, over ui/Board.vue or on its own. See docs/design/lessons.md.
 */
export type Side = 'left' | 'right';
export const FINGERS = ['thumb', 'index', 'middle', 'ring', 'little'] as const;
export interface Finger {
  /** from the knuckle, and how long it is up to the middle of its tip */ x: number;
  y: number;
  long: number;
  /** degrees from straight up */ turn: number;
  wide: number;
  /** it presses something */ on: boolean;
  /** the part it rests on */ part?: string;
  /** behind the instrument */ under: boolean;
  text: string;
}
export interface Hand {
  side: Side;
  fingers: Finger[];
  /** the outline of the palm, and of the sleeve */ palm: string;
  sleeve: string;
  /** between two fingers, in the units of the drawing */ unit: number;
  /** what it takes: left, top, right, bottom */ box: [number, number, number, number];
}
type Spot = [along: number, up: number];

/** How far each one reaches with the hand open, and where its knuckle is, in units */
const REACH = [0, 2.35, 2.6, 2.4, 1.9],
  KNUCKLE = [0, 0, 0.16, 0.06, -0.24],
  WIDE = [0.76, 0.68, 0.7, 0.68, 0.6],
  /** knuckles are nearer to each other than the tips */ CLOSE = 0.86,
  LONG = 2.45;

/** The two directions of a hand in the drawing: towards its fingertips, and from the index finger to the little one */
interface Frame {
  up: [number, number];
  along: [number, number];
}
const dot = (a: number[], b: number[]) => a[0] * b[0] + a[1] * b[1];

/** A hand in its own frame, from where its tips go */
function shape(
  side: Side,
  f: Frame,
  tips: (Spot | null)[],
  unit: number,
  on: boolean[],
  parts: (string | undefined)[],
  texts: string[],
  /** the thumb goes behind, and where it holds if it has nothing to press */ behind: boolean,
): Hand {
  const at = ([a, u]: Spot): [number, number] => [a * f.along[0] + u * f.up[0], a * f.along[1] + u * f.up[1]],
    known = tips.flatMap((x, k) => (k && x ? [[k, x] as const] : [])),
    // Those that touch nothing wait beside their neighbours
    air = (k: number): Spot => {
      if (!known.length) return [(k - 2.5) * unit, REACH[k] * unit];
      const [j, x] = known.reduce((m, y) => (Math.abs(y[0] - k) < Math.abs(m[0] - k) ? y : m));
      return [x[0] + (k - j) * unit * 0.95, x[1] - (k === 4 ? 0.5 : 0.25) * unit];
    },
    all = [0, 1, 2, 3, 4].map((k): Spot => (k ? (tips[k] ?? air(k)) : [0, 0])),
    long = all.slice(1),
    middle = long.reduce((s, x) => s + x[0], 0) / 4,
    base = known.length ? Math.min(...known.map(([k, x]) => x[1] - KNUCKLE[k] * unit)) - LONG * unit : 0,
    knuckle = (k: number): Spot => [middle + (k - 2.5) * unit * CLOSE, base + KNUCKLE[k] * unit],
    first = knuckle(1),
    root: Spot = [first[0] + (behind ? 0.3 : -0.12) * unit, base - 1.3 * unit];
  all[0] =
    tips[0] ?? (behind ? [all[1][0] - 0.1 * unit, all[1][1]] : [first[0] - 1.55 * unit, base + 0.35 * unit]);
  const fingers = all.map((tip, k): Finger => {
    const [x, y] = at(k ? knuckle(k) : root),
      [tx, ty] = at(tip);
    return {
      x,
      y,
      long: Math.hypot(tx - x, ty - y),
      turn: (Math.atan2(tx - x, y - ty) * 180) / Math.PI,
      wide: WIDE[k] * unit,
      on: on[k],
      part: parts[k],
      under: !k && behind,
      text: texts[k] ?? '',
    };
  });
  const a = first[0] - 0.44 * unit,
    b = knuckle(4)[0] + 0.42 * unit,
    c = (a + b) / 2,
    to = (x: number, u: number) =>
      at([x, base + u * unit])
        .map((n) => n.toFixed(1))
        .join(' '),
    palm = `M${to(a, 0.05)}C${to(a, 0.4)} ${to(b, 0.45)} ${to(b, -0.2)}C${to(b + 0.12 * unit, -1.1)} ${to(c + 1.1 * unit, -1.6)} ${to(c + 0.98 * unit, -2.25)}L${to(c - 0.98 * unit, -2.25)}C${to(c - 1.1 * unit, -1.8)} ${to(a - 0.2 * unit, -1.5)} ${to(a - 0.05 * unit, -1)}Z`,
    sleeve = `M${to(c - 1.2 * unit, -2.05)}L${to(c + 1.2 * unit, -2.05)}L${to(c + 1.3 * unit, -2.8)}L${to(c - 1.3 * unit, -2.8)}Z`,
    corners = [
      ...all.map((x) => at([x[0], x[1] + 0.5 * unit])),
      at([a - 0.3 * unit, base - 2.6 * unit]),
      at([b + 0.3 * unit, base - 2.6 * unit]),
      at([Math.min(all[0][0], a) - 0.4 * unit, base]),
    ],
    xs = corners.map((p) => p[0]),
    ys = corners.map((p) => p[1]);
  return {
    side,
    fingers,
    palm,
    sleeve,
    unit,
    box: [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)],
  };
}

const NUMBERS = ['1', '2', '3', '4', '5'];
export const numberOf = (side: Side, k: number, numbers?: Hands) => (numbers?.[side] ?? NUMBERS)[k] ?? '';

/** An open hand on the table, seen from above, in a square of `SIZE` */
export const SIZE = 100;
export function open(side: Side, numbers?: Hands): Hand {
  const unit = 15,
    x = side === 'right' ? 1 : -1,
    h = shape(
      side,
      { up: [0, -1], along: [x, 0] },
      [
        [-3.55 * unit, -0.1 * unit],
        [-1.95 * unit, 2.35 * unit],
        [-0.55 * unit, 2.85 * unit],
        [0.95 * unit, 2.6 * unit],
        [2.4 * unit, 1.75 * unit],
      ],
      unit,
      [false, false, false, false, false],
      [],
      [0, 1, 2, 3, 4].map((k) => numberOf(side, k, numbers)),
      false,
    );
  return h;
}

/** Where a finger touches a part, from its corner: the keys of a keyboard, near their end; the rest, in the middle */
function spot(p: Part, thumb: boolean): [number, number] {
  const [l, t, w, h] = p.at;
  return [l + w / 2, t + h * (p.look === 'white' ? (thumb ? 0.8 : 0.66) : p.look === 'black' ? 0.76 : 0.5)];
}
/** One finger of its own for each hole or key, or a keyboard, where the hand goes from one place to another */
export const isKeyboard = (parts: Part[]) => parts.some((p) => p.look === 'white');

/**
 * The hands on an instrument. `rest`: where each finger waits, if the drawing does not say it (a keyboard); `press`: what is pressed.
 * On a keyboard both come from below. On what is held lying down, the left one comes over it from the far side and the right one from this side;
 * on what is held upright, as it is seen from the front, the left hand is at the right.
 */
export function hands(
  size: [number, number],
  parts: Part[],
  rest: Hands | undefined,
  press: string[],
  numbers?: Hands,
): Hand[] {
  const keys = isKeyboard(parts),
    tall = size[1] > size[0];
  return (['left', 'right'] as const).flatMap((side) => {
    const given = rest?.[side],
      mine = parts.filter((p) => p.hand === side && p.finger);
    if (given ? !given.some(Boolean) : keys || !mine.length) return [];
    const of = FINGERS.map((name, k) => {
        const l = given ? parts.filter((p) => p.id === given[k]) : mine.filter((p) => p.finger === name);
        return l.find((p) => press.includes(p.id)) ?? l[0];
      }),
      up: [number, number] = keys
        ? [0, -1]
        : tall
          ? [side === 'left' ? -1 : 1, 0]
          : [0, side === 'left' ? 1 : -1],
      way: [number, number] = tall && !keys ? [0, 1] : [1, 0],
      spots = of.map((p, k) => p && spot(p, !k)),
      line = spots.flatMap((p, k) => (p && k ? [[k, dot(p, way)] as const] : [])),
      span = line.length > 1 ? line[line.length - 1][1] - line[0][1] : side === 'left' && keys ? -1 : 1,
      along: [number, number] = span < 0 ? [-way[0], -way[1]] : way,
      steps = line.length > 1 ? line[line.length - 1][0] - line[0][0] : 1,
      wide = Math.min(...parts.filter((p) => p.look !== 'body').map((p) => Math.max(p.at[2], p.at[3]))),
      // One finger alone does not say how wide the hand is: a key does
      unit =
        line.length > 1
          ? Math.min(Math.abs(span) / steps, 78)
          : keys
            ? Math.min(...parts.filter((p) => p.look === 'white').map((p) => p.at[2]))
            : wide;
    return shape(
      side,
      { up, along },
      spots.map((p) => (p ? [dot(p, along), dot(p, up)] : null)),
      unit,
      of.map((p) => !!p && press.includes(p.id)),
      of.map((p) => p?.id),
      FINGERS.map((_, k) => numberOf(side, k, numbers)),
      !keys,
    );
  });
}
