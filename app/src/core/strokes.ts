import type { Mark } from './types';

/** Pencil strokes: a hand that trembles a little, always the same way for the same seed */
export const wob = (seed: number) => {
  let s = (seed * 9301 + 49297) % 233280;
  return (k: number) => {
    s = (s * 9301 + 49297) % 233280;
    return (s / 233280 - 0.5) * k;
  };
};
export const fix = (x: number) => x.toFixed(1);
/** A soft line through some points. A point given twice is a corner. */
export function curve(p: number[][]) {
  let d = `M${fix(p[0][0])} ${fix(p[0][1])}`;
  for (let i = 0; i < p.length - 1; i++) {
    const a = p[Math.max(0, i - 1)],
      b = p[i],
      c = p[i + 1],
      e = p[Math.min(p.length - 1, i + 2)];
    d += `C${fix(b[0] + (c[0] - a[0]) / 6)} ${fix(b[1] + (c[1] - a[1]) / 6)} ${fix(c[0] - (e[0] - b[0]) / 6)} ${fix(c[1] - (e[1] - b[1]) / 6)} ${fix(c[0])} ${fix(c[1])}`;
  }
  return d;
}
/** A circle that does not quite close */
export function circle(cx: number, cy: number, rx: number, ry: number, seed: number) {
  const r = wob(seed),
    a0 = -2.2 + r(0.8),
    n = 15;
  return curve(
    Array.from({ length: n + 1 }, (_, i) => {
      const a = a0 + (i / n) * 6.9,
        k = 1 + (i / n - 0.5) * 0.16 + r(0.05);
      return [cx + Math.cos(a) * rx * k, cy + Math.sin(a) * ry * k];
    }),
  );
}

/**
 * The handwriting. Each letter is one or more strokes separated by “/”, and each point is two characters: x, and y in hexadecimal
 * (0 is as low as a g goes, 3 the line, 7 the height of an a and A that of an l).
 */
const HAND: Record<string, string> = {
  a: '37 17 05 04 13 23 36/37 34 43',
  b: '0A 03/05 17 27 36 34 23 13 04',
  c: '36 27 17 05 04 13 23 34',
  d: '36 27 17 05 04 13 23 35/3A 34 43',
  e: '05 35 36 27 17 05 04 13 23 34',
  f: '3A 2A 19 13/07 27',
  g: '37 17 06 05 14 24 36/37 31 20 10 01',
  h: '0A 03/05 17 27 36 33',
  i: '07 04 13/09 09',
  j: '17 11 00/19 19',
  k: '0A 03/36 05 05 33',
  l: '0A 04 13',
  m: '07 03/05 17 26 23/25 37 46 43',
  n: '07 03/05 17 27 36 33',
  o: '17 05 04 13 23 35 36 27 17',
  p: '07 00/05 17 27 36 34 23 13 04',
  q: '36 27 17 05 04 13 23 35/37 30',
  r: '07 03/05 17 27',
  s: '36 27 17 06 25 34 23 13 04',
  t: '19 14 23 33/07 27',
  u: '07 04 13 23 35/37 33',
  v: '07 13 13 27',
  w: '07 13 13 26 26 33 33 47',
  x: '07 33/37 03',
  y: '07 05 14 24 36/37 31 20 10',
  z: '07 37 37 03 03 33',
  A: '03 2A 2A 43/16 36',
  B: '0A 03/0A 2A 38 27 07/27 36 34 23 03',
  C: '39 2A 1A 08 05 13 23 34',
  D: '0A 03/0A 1A 38 35 13 03',
  E: '3A 0A 0A 03 03 33/07 27',
  F: '3A 0A 0A 03/07 27',
  G: '39 2A 1A 08 05 13 23 34 36 26',
  H: '0A 03/3A 33/07 37',
  I: '0A 03',
  J: '2A 24 13 04',
  K: '0A 03/3A 06 06 33',
  L: '0A 03 03 33',
  M: '03 0A 0A 26 26 4A 4A 43',
  N: '03 0A 0A 33 33 3A',
  O: '2A 08 05 23 45 48 2A',
  P: '0A 03/0A 2A 38 27 06',
  Q: '2A 08 05 23 45 48 2A/25 43',
  R: '0A 03/0A 2A 38 27 06/16 33',
  S: '39 2A 1A 08 27 35 23 13 04',
  T: '0A 4A/2A 23',
  U: '0A 05 13 23 35 3A',
  V: '0A 23 23 4A',
  W: '0A 13 13 28 28 33 33 4A',
  X: '0A 33/3A 03',
  Y: '0A 26/4A 26 23',
  Z: '0A 3A 3A 03 03 33',
  0: '1A 08 05 13 23 35 38 2A 1A',
  1: '08 1A 1A 13',
  2: '08 1A 2A 38 26 03 03 33',
  3: '09 1A 2A 38 27 17/27 36 34 23 13 04',
  4: '2A 05 05 35/28 23',
  5: '3A 0A 0A 07 27 35 34 23 13 04',
  6: '2A 07 04 13 23 35 26 16 05',
  7: '0A 3A 3A 13',
  8: '2A 18 27 35 23 13 05 17 38 2A',
  9: '38 27 17 08 1A 2A 38 36 23',
  '.': '03 03',
  ',': '03 03 02 00',
  ':': '06 06/03 03',
  ';': '06 06/03 03 01',
  '!': '0A 05/03 03',
  '¡': '08 08/06 01',
  '?': '09 1A 2A 38 16 15/13 13',
  '¿': '28 28/26 25 03 01 10 20 31',
  "'": '0A 08',
  '’': '0A 08',
  '"': '0A 08/1A 18',
  '-': '05 25',
  '–': '05 35',
  '+': '16 46/38 34',
  '=': '04 34/06 36',
  '/': '02 3A',
  '(': '1B 08 05 12',
  ')': '0B 18 15 02',
  '<': '37 05 05 33',
  '>': '07 35 35 03',
  '*': '05 38/08 35/29 24',
  '♯': '11 1B/31 3B/04 45/07 48',
  '♭': '0B 03/06 17 27 26 14 03',
  '♮': '0B 04 04 25/07 28 28 20',
  /* the loud one of the dynamics, with its tail */ ƒ: '4A 3B 29 25 12 00/17 37',
};
/** What goes over a letter */
const OVER: Record<string, string> = {
  '\u0300': '0B 18',
  '\u0301': '08 1B',
  '\u0302': '08 1A 1A 28',
  '\u0303': '08 19 28 39',
  '\u0308': '09 09/29 29',
  '\u030a': '19 08 19',
};
const y = (c: string) => parseInt(c, 16) - 3;
/** Something written: strokes that stand on y = 0 with their middle at x = 0, and how much room they take. Null if there is a letter this hand does not know. */
export interface Drawing {
  d: string;
  w: number;
  h: number;
}
export function write(text: string, unit: number, seed: number, lean = 0.16): Drawing | null {
  const r = wob(seed),
    out: number[][][] = [];
  let x = 0,
    last = 0;
  for (const c of text.normalize('NFD')) {
    if (c === ' ') {
      x += 2.6;
      continue;
    }
    const over = OVER[c],
      l = over ?? HAND[c];
    if (!l) return null;
    const strokes = l.split('/').map((s) => s.split(' ').map((p) => [+p[0] * 0.92, y(p[1])]));
    if (over) {
      const tall = last > 5 ? 3 : 0;
      out.push(...strokes.map((s) => s.map(([a, b]) => [x - 3.9 + a + r(0.2), b + tall])));
      continue;
    }
    last = Math.max(...strokes.flat().map((p) => p[1]));
    const up = r(0.35);
    out.push(...strokes.map((s) => s.map(([a, b]) => [x + a + r(0.28), b + up + r(0.28)])));
    x += Math.max(...strokes.flat().map((p) => p[0])) + 1.5;
  }
  if (!out.length) return null;
  const all = out.flat().map(([a, b]) => [a + b * lean, b]),
    x0 = Math.min(...all.map((p) => p[0])),
    x1 = Math.max(...all.map((p) => p[0])),
    low = Math.min(0, ...all.map((p) => p[1])),
    mid = (x0 + x1) / 2;
  return {
    d: out.map((s) => curve(s.map(([a, b]) => [(a + b * lean - mid) * unit, (low - b) * unit]))).join(''),
    w: (x1 - x0) * unit,
    h: (Math.max(...all.map((p) => p[1])) - low) * unit,
  };
}

/** Two round lenses with their bridge */
function glasses(k: number, seed: number): Drawing {
  const r = wob(seed);
  return {
    d:
      circle(-1.05 * k, -0.8 * k, 0.78 * k, 0.72 * k, seed) +
      circle(1.05 * k, -0.8 * k, 0.78 * k, 0.72 * k, seed + 5) +
      curve([
        [-0.32 * k, -0.95 * k],
        [0, (-1.2 + r(0.1)) * k],
        [0.32 * k, -0.95 * k],
      ]) +
      `M${fix(-1.8 * k)} ${fix(-1 * k)}L${fix(-2.15 * k)} ${fix(-1.45 * k)}M${fix(1.8 * k)} ${fix(-1 * k)}L${fix(2.15 * k)} ${fix(-1.45 * k)}`,
    w: 4.3 * k,
    h: 1.65 * k,
  };
}
/** Five points, to be filled in */
function star(k: number, seed: number): Drawing {
  const r = wob(seed),
    p = Array.from({ length: 10 }, (_, i) => {
      const a = -Math.PI / 2 + (i * Math.PI) / 5,
        far = i % 2 ? 0.62 : 1.35;
      return [(Math.cos(a) * far + r(0.12)) * k, (Math.sin(a) * far - 1.15 + r(0.12)) * k];
    });
  return { d: 'M' + p.map((q) => q.map(fix).join(' ')).join('L') + 'Z', w: 2.6 * k, h: 2.5 * k };
}
/** The comma of a breath, thick at the head and thin at the tail */
function comma(k: number, seed: number, x = 0) {
  const r = wob(seed);
  return curve([
    [x + 0.12 * k, -1.32 * k],
    [x - 0.1 * k, -1.36 * k],
    [x - 0.02 * k, -1.58 * k],
    [x + 0.22 * k, -1.5 * k],
    [x + 0.3 * k, (-1.1 + r(0.1)) * k],
    [x + 0.1 * k, (-0.5 + r(0.1)) * k],
    [x - 0.28 * k, 0],
  ]);
}

export const seedOf = (id: string) => [...id].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 99991, 7);
/** How a mark is drawn, in the size of `k`: the distance between two lines of the staff. `fat`: how thick, in the same measure. The ring is not here: it goes around its note. */
export function stamp(
  m: Pick<Mark, 'kind'>,
  text: string,
  k: number,
  seed: number,
): (Drawing & { fat: number }) | null {
  switch (m.kind) {
    case 'breath':
      if (text === 'N.B.') break;
      return text.startsWith('(')
        ? {
            d:
              comma(k * 0.85, seed) +
              curve([
                [-0.75 * k, -1.7 * k],
                [-1.15 * k, -0.85 * k],
                [-0.75 * k, 0.05 * k],
              ]) +
              curve([
                [0.8 * k, -1.7 * k],
                [1.15 * k, -0.85 * k],
                [0.75 * k, 0.05 * k],
              ]),
            w: 2.4 * k,
            h: 1.7 * k,
            fat: 0.2,
          }
        : { d: comma(k * 1.15, seed), w: 0.9 * k, h: 1.9 * k, fat: 0.34 };
    case 'look':
      return { ...glasses(k * 0.95, seed), fat: 0.18 };
    case 'star':
      return { ...star(k, seed), fat: 0.16 };
    case 'sign': {
      const s = write(text, k * 0.27, seed, 0);
      return s && { ...s, fat: 0.19 };
    }
    case 'dynamic': {
      const s = write(/^[pmf]+$/.test(text) ? text.replace(/f/g, 'ƒ') : text, k * 0.25, seed, 0.3);
      return s && { ...s, fat: /^[pmf]+$/.test(text) ? 0.22 : 0.17 };
    }
  }
  const s = write(text, k * 0.215, seed);
  return s && { ...s, fat: 0.17 };
}
