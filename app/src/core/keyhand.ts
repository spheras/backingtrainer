import type { Hand } from './hands';
import type { Part } from './teachers';
import sheet from '../assets/hand/key-hand.json';

/**
 * How the photographed hand (ui/KeyHand.vue) goes over some keys: it is the hand that moves, along, inwards and turned, and each finger falls where
 * it is easy on its key, side by side with the others. Pure.
 */
/** One of the pictures of the sheet: where it goes over the keys, where it is cut from, where the finger is born and where its tip is. All of a right
 *  hand on five white keys in a row, from the middle of the key of the middle finger and from the top of the keys. */
interface Piece {
  at: number[];
  cut: number[];
  born?: number[];
  tip?: number[];
}
export const PIECES = sheet.pieces as Record<string, Piece>,
  NAMES = ['thumb', 'index', 'middle', 'ring', 'little'];

export interface Laid {
  piece: string;
  /** where it is born, in the pictures and here, and where its tip goes, in the units of the pictures */ born: number[];
  from: number[];
  to: number[];
  /** degrees from straight up, in the picture and here, and how much longer it is here */ was: number;
  turn: number;
  long: number;
}
export interface OnKeys {
  /** the middle of the hand, the top of the keys, and the size of it */ x: number;
  y: number;
  size: number;
  /** degrees that all of it is turned, about the knuckle of the middle finger */ turn: number;
  /** how much wider the back is, open */ wide: number;
  /** the piece with the back of the hand; and the thumb; '': only the fingers */ back: string;
  fingers: Laid[];
  /** left, top, right, bottom, as in Hand */ box: [number, number, number, number];
}

/** How far down the lone fingers go: a little beyond the keys */
export const SHORT = 214;
/** What the whole hand turns about: the knuckle of the middle finger */
export const PIVOT = PIECES.middle.born!,
  polar = (from: number[], to: number[]) => ({
    turn: (Math.atan2(to[0] - from[0], from[1] - to[1]) * 180) / Math.PI,
    far: Math.hypot(to[0] - from[0], to[1] - from[1]),
  });

/** The knuckles of an open hand are further from each other */
const broad = ([x, y]: number[], wide: number) => [PIVOT[0] + (x - PIVOT[0]) * wide, y];
type Key = { x: number; dark: boolean } | null;
/** The easiest way for these pictures to be on those keys */
function settle(keys: Key[], pieces: string[], start: number) {
  const of = pieces.map((name) => {
    const { born, tip } = PIECES[name] as Required<Piece>;
    return { born, tip, ...polar(born, tip) };
  });
  /** All that can move: the hand, along, inwards and turned; how open it is, in degrees from one finger to the next, and how wide; and where on its
   *  key each finger falls */
  const v = [start, 0, 0, 0, 1, ...keys.flatMap(() => [0, 0])];
  const lay = () => {
    const [x, y, turn, , wide] = v,
      a = (turn * Math.PI) / 180,
      c = Math.cos(a),
      s = Math.sin(a);
    return keys.map((g, k) => {
      if (!g) return null;
      // Seen from the hand
      const dx = g.x + v[5 + 2 * k] - x - PIVOT[0],
        dy = (k ? of[k].tip[1] : PIECES['open-0'].tip![1]) + v[6 + 2 * k] - y - PIVOT[1],
        to = [PIVOT[0] + c * dx + s * dy, PIVOT[1] - s * dx + c * dy],
        now = polar(broad(of[k].born, wide), to);
      return { to, turn: now.turn, by: now.turn - of[k].turn, long: now.far / of[k].far };
    });
  };
  const q = (n: number) => n * n,
    /** How forced it is: fingers go side by side, and it is the hand that moves */ strain = () => {
      const l = lay();
      // The hand is straight; first it opens, and only when it gives no more do the fingers stretch
      let sum =
        q(v[1] / 14) +
        q(v[2] / 1.5) +
        q(v[3] / 8) +
        q((v[4] - 1) / 0.08) +
        q(Math.max(0, -v[3])) +
        q(Math.max(0, 1 - v[4], v[4] - 1.12) / 0.01);
      l.forEach((f, k) => {
        if (!f) return;
        const [dx, dy] = [v[5 + 2 * k], v[6 + 2 * k]],
          dark = keys[k]!.dark;
        sum +=
          q(dx / (dark ? 5 : 11)) +
          q(dy / 13) +
          q((f.by - v[3] * (k - 2)) / (k ? 5 : 12)) +
          q((f.long - 1) / 0.13);
        // The thumb does not turn: when it opens more, there is another picture
        if (!k) sum += (q(f.to[0] - broad(of[0].tip, v[4])[0]) + q(f.to[1] - of[0].tip[1])) / 4;
        // On its key, and not on the edge
        sum +=
          q(Math.max(0, Math.abs(dx) - (dark ? 5 : 13))) +
          q(Math.max(0, dark ? dy - 8 : -4 - dy, k ? 0 : dy - 5) / 2);
        for (let j = k + 1; k && j < 5; j++) {
          const o = l[j];
          if (!o) continue;
          sum += q(Math.max(0, 33 * (j - k) - (o.to[0] - f.to[0])) / 6);
          break;
        }
      });
      return sum;
    };
  let least = strain();
  for (let step = 8; step > 0.2; step /= 2)
    for (let round = 0; round < 12; round++) {
      const was = least;
      for (let i = 0; i < v.length; i++) {
        if (i > 4 && !keys[(i - 5) >> 1]) continue;
        const much = i === 4 ? step / 100 : step;
        for (const by of [much, -much]) {
          v[i] += by;
          const now = strain();
          if (now < least - 1e-6) {
            least = now;
            break;
          }
          v[i] -= by;
        }
      }
      if (was - least < 1e-4) break;
    }
  return { strain: least, pieces, v, of, laid: lay() };
}

/** Only the fingers: straight, thin, and each one on its key, so that none is over another */
function loose(keys: Key[], size: number, top: number, way: number): OnKeys {
  const x = keys.find((g) => !!g)!.x,
    fingers = keys.map((g, k): Laid => {
      // On the half of a white key that is further from its neighbour on a black one
      const near = g && !g.dark ? keys.find((o) => o?.dark && Math.abs(o.x - g.x) < sheet.key * 0.7) : null,
        to = g ? [g.x - x + (near ? Math.sign(g.x - near.x) * 7 : 0), g.dark ? 76 : k ? 124 : 142] : [0, 0];
      return { piece: '', born: to, from: [to[0], SHORT], to, was: 0, turn: 0, long: 1 };
    }),
    on = fingers.filter((_, k) => keys[k]),
    ends = on.flatMap((f) => [f.to[0] - 16, f.to[0] + 16]).map((n) => way * (n + x) * size);
  return {
    x: way * x * size,
    y: top,
    size,
    turn: 0,
    wide: 1,
    back: '',
    fingers,
    box: [
      Math.min(...ends),
      top + Math.min(...on.map((f) => f.to[1] - 18)) * size,
      Math.max(...ends),
      top + SHORT * size,
    ],
  };
}
/** More than this, in degrees, and a finger looks twisted */
const MOST = 20;

/** How the photographed hand goes over those keys; null, if it has none of them. Where no hand would go without being twisted, only its fingers do:
 *  each one on its key, straight, and `back` is ''. */
export function onKeys(hand: Hand, parts: Part[]): OnKeys | null {
  const white = parts.filter((p) => p.look === 'white');
  if (!white.length) return null;
  const size = Math.min(...white.map((p) => p.at[2])) / sheet.key,
    top = Math.min(...white.map((p) => p.at[1])),
    way = hand.side === 'left' ? -1 : 1,
    /** the middle of each key: along, and whether it is a black one */ keys = hand.fingers.map((f) => {
      const p = parts.find((q) => q.id === f.part);
      return p ? { x: (way * (p.at[0] + p.at[2] / 2)) / size, dark: p.look === 'black' } : null;
    }),
    off = keys.map((g, k) => (g ? g.x - (k - 2) * sheet.key : null)),
    rest = off.slice(1).filter((v) => v !== null),
    middle = (l: number[]) => (Math.min(...l) + Math.max(...l)) / 2;
  if (!rest.length && off[0] === null) return null;
  // The thumb goes under the others, or they over it, when its key is beyond that of the index finger. From above that would be a tangle.
  if (rest.length && off[0] !== null && off[0] - middle(rest) > sheet.key * 1.2)
    return loose(keys, size, top, way);
  // The thumb goes under the others when its key is beyond that of the index finger
  const start = middle(off[0] === null ? rest : [off[0], ...rest]),
    pieces = (thumb: string) => keys.map((g, k) => (!k ? thumb : g?.dark ? `${NAMES[k]}-in` : NAMES[k])),
    best = (off[0] === null ? ['open-0'] : ['open-0', 'open-1', 'open-2'])
      .map((thumb) => settle(keys, pieces(thumb), start))
      .reduce((a, b) => (b.strain < a.strain ? b : a)),
    [x, y, turn, fan, wide] = best.v,
    { of, laid } = best,
    back = best.pieces[0];
  const fingers = laid.map((f, k): Laid => {
    const { turn: was, far } = of[k],
      born = broad(of[k].born, wide);
    if (f)
      return {
        piece: best.pieces[k],
        born: of[k].born,
        from: born,
        to: f.to,
        was,
        turn: f.turn,
        long: f.long,
      };
    // One that has no key opens as the others do
    const by = k ? fan * (k - 2) : 0,
      a = ((was + by) * Math.PI) / 180;
    return {
      piece: best.pieces[k],
      born: of[k].born,
      from: born,
      to: [born[0] + Math.sin(a) * far, born[1] - Math.cos(a) * far],
      was,
      turn: was + by,
      long: 1,
    };
  });
  // Better no hand than one that is twisted
  if (fingers.some((f) => Math.abs(f.turn - f.was) > MOST || f.long < 0.7 || f.long > 1.35))
    return loose(keys, size, top, way);
  const at = PIECES[back].at,
    ends = [
      at[0],
      at[0] + at[2],
      ...fingers.flatMap((f) => [f.to[0] - 22, f.to[0] + 22]),
      PIECES['open-0'].at[0],
    ].map((n) => way * (n + x) * size);
  return {
    x: way * x * size,
    y: top + y * size,
    size,
    turn,
    wide,
    back,
    fingers,
    box: [
      Math.min(...ends),
      top + (y + Math.min(...fingers.map((f) => f.to[1] - 18))) * size,
      Math.max(...ends),
      top + (y + sheet.low - 6) * size,
    ],
  };
}
