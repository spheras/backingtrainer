import type { PieceCard, PieceInfo } from './types';
import { rungsOf } from './figures';
import { interp } from './time';
import { signature } from './filter';

/** What a score asks for, on the scale of the levels of the app: 1 to 5. The build measures the catalogue with this (scripts/traits.ts), and the app what the family brings. */
export const SKILLS = ['high', 'low', 'keys', 'fingers', 'rhythm', 'leaps', 'stamina'] as const;
export type Skill = (typeof SKILLS)[number];
export type Asks = Record<'whole' | Skill, number>;

/** Raw measures and not marks, so that the anchors can be put right without touching the content */
export interface Traits {
  /** the highest and the lowest note, but for one in a hundred */ hi: number;
  lo: number;
  /** sharps or flats in the signature, and share of notes foreign to it */ sig: number;
  foreign: number;
  /** notes a second, in the fastest tenth */ nps: number;
  /** different figures, and share of notes held over the beat */ kinds: number;
  sync: number;
  /** share of intervals over a fifth */ leap: number;
  /** longest stretch, in seconds, without two of rest */ span: number;
  notes: number;
  /** of tools/bt/level.py */ points: number;
  /** the rungs of the training of rhythm and of reading where one can read it (core/figures.ts) */ rhythm?: number;
  reading?: number;
}

type Anchors = [measure: number, level: number][];
/** Straight lines between them, flat beyond */
const ANCHORS: Record<'whole' | Skill, Anchors> = {
  whole: [
    [0, 1],
    [2, 2],
    [4, 3],
    [6, 4],
    [9, 5],
    [12, 6],
  ],
  high: [
    [76, 1],
    [79, 2],
    [83, 3],
    [88, 4],
    [93, 5],
  ],
  low: [
    [59, 4],
    [60, 3.5],
    [62, 2],
    [65, 1],
  ],
  keys: [
    [0, 1],
    [1, 1.5],
    [2, 2.2],
    [3, 3],
    [4, 3.7],
    [5, 4.3],
    [7, 5],
  ],
  fingers: [
    [1.5, 1],
    [3, 2],
    [4.5, 3],
    [7, 4],
    [10, 5],
  ],
  rhythm: [
    [0, 1],
    [1, 2],
    [2, 3],
    [3, 4],
    [4, 5],
  ],
  leaps: [
    [0, 1],
    [0.03, 2],
    [0.08, 3],
    [0.15, 4],
    [0.25, 5],
  ],
  stamina: [
    [20, 1],
    [45, 2],
    [90, 3],
    [150, 4],
    [240, 5],
  ],
};
export function along(a: Anchors, x: number): number {
  if (x <= a[0][0]) return a[0][1];
  const i = a.findIndex((p) => p[0] >= x);
  if (i < 0) return a[a.length - 1][1];
  const [x0, y0] = a[i - 1],
    [x1, y1] = a[i];
  return y0 + ((x - x0) / (x1 - x0)) * (y1 - y0);
}
/** What it asks for at a speed: the fingers and the breath are what changes with it, and the whole a little */
export const asks = (r: Traits, rate = 1): Asks => ({
  whole: along(ANCHORS.whole, r.points - 4 * Math.max(0, 1 - rate)),
  high: along(ANCHORS.high, r.hi),
  low: along(ANCHORS.low, r.lo),
  keys: along(ANCHORS.keys, r.sig + 12 * r.foreign),
  fingers: along(ANCHORS.fingers, r.nps * rate),
  rhythm: along(ANCHORS.rhythm, 0.45 * Math.max(0, r.kinds - 2) + 8 * r.sync),
  leaps: along(ANCHORS.leaps, r.leap),
  stamina: along(ANCHORS.stamina, r.span / rate),
});

/** The rung of the training where its hardest figure is learnt (core/figures.ts), on the scale of the levels */
const FIGURE: Anchors = [
  [1, 1],
  [4, 1.8],
  [9, 3],
  [12, 3.4],
  [14, 3.9],
  [15, 4.5],
];
/** What the notes of a work weigh for being short and many: what tools/bt/level.py adds for it, on the scale of the levels that its works have */
const RUSH: Anchors = [
  [0, 1],
  [1, 2],
  [2.5, 3],
  [4.2, 4],
  [6.2, 5],
];
export const rush = (long: number[], seconds: number) => {
  const part = (x: number) => long.filter((l) => l < x).length / long.length,
    many = long.length / Math.max(1, seconds);
  return (
    1.5 * part(0.45) +
    2.5 * part(0.27) +
    3 * part(0.18) +
    (many < 1.6 ? 0 : many < 2.4 ? 0.5 : many < 3.6 ? 1 : 2)
  );
};
/** The same for people to read, in whole levels: the rhythm goes by its hardest figure, which can be named, and not by how many there are; and the
 *  fast notes, by how many there are, and not only by the fastest */
export const shown = (r: Traits, quick: number): [Skill, number][] => {
  const a = asks(r),
    own = { rhythm: r.rhythm && along(FIGURE, r.rhythm), fingers: along(RUSH, quick) } as Partial<
      Record<Skill, number>
    >;
  return SKILLS.map((s) => [s, Math.max(1, Math.min(5, Math.floor((own[s] || a[s]) + 0.15)))]);
};

export type Tune = Pick<PieceInfo, 'solo' | 'map' | 'beat' | 'keyName'> & Partial<Pick<PieceInfo, 'meter'>>;
/** The value that leaves this share of the list below it */
const cut = (l: number[], share: number) => {
  const s = [...l].sort((a, b) => a - b);
  return s[Math.min(s.length - 1, Math.floor(s.length * share))];
};
const near = (x: number, digits: number) => +x.toFixed(digits);

/** Note by note: what makes each one easy or hard */
export function anatomy({ solo, map, beat, keyName }: Tune) {
  const sec = (q: number) => interp(q, map.q, map.t),
    midi = solo.map((n) => n[2]),
    long = solo.map(([q, d]) => sec(q + d) - sec(q)),
    sig = signature(keyName) ?? 0,
    pulse = beat || 1;
  // Seven fifths in a row, from the one below the keynote, are the notes of the key; the last ones of a signature are those it alters
  const fifth = (i: number) => (((i * 7) % 12) + 12) % 12,
    own = new Set(Array.from({ length: 7 }, (_, i) => fifth(sig - 1 + i))),
    altered = new Set(Array.from({ length: Math.abs(sig) }, (_, i) => fifth(sig > 0 ? 6 + i : -2 - i)));
  const foreign = midi.map((m) => !own.has(m % 12)),
    leap = midi.map((m, i) => i > 0 && Math.abs(m - midi[i - 1]) > 7);
  const phase = (q: number) => {
      const x = (q / pulse) % 1;
      return Math.min(x, 1 - x) < 0.02 ? 0 : x;
    },
    held = solo.map(([q, d]) => phase(q) > 0 && phase(q) + d / pulse > 1.02);
  let from = solo.length ? sec(solo[0][0]) : 0,
    end = from;
  /** seconds since the last rest of two */
  const since = solo.map(([q, d]) => {
    if (sec(q) - end >= 2) from = sec(q);
    end = sec(q + d);
    return sec(q) - from;
  });
  return { midi, long, sig, foreign, altered: midi.map((m) => altered.has(m % 12)), leap, held, since };
}
/** Notes a second in the fastest tenth of them: simple notes are hard when they fly */
export const fastest = (long: number[]) =>
  near(
    cut(
      long.map((s) => 1 / s),
      0.9,
    ),
    2,
  );
export function traits(p: Tune, points: number): Traits {
  const a = anatomy(p),
    n = p.solo.length,
    share = (l: boolean[]) => l.filter(Boolean).length / n,
    figures = new Map<string, number>();
  for (const [, d] of p.solo) {
    const f = (d / (p.beat || 1)).toFixed(2);
    figures.set(f, (figures.get(f) ?? 0) + 1);
  }
  return {
    hi: cut(a.midi, 0.99),
    lo: cut(a.midi, 0.01),
    sig: Math.abs(a.sig),
    foreign: near(share(a.foreign), 3),
    nps: fastest(a.long),
    kinds: [...figures.values()].filter((v) => v / n >= 0.02).length,
    sync: near(share(a.held), 3),
    leap: near(share(a.leap), 3),
    span: Math.round(Math.max(...a.since.map((s, i) => s + a.long[i]))),
    notes: n,
    points: near(points, 1),
    ...(p.meter && rungsOf({ ...p, meter: p.meter })),
  };
}
/** When a score could not be measured: what its card says, and the usual of its level for the rest */
export function rough(c: PieceCard): Traits {
  const l = Math.min(4, Math.max(0, c.level - 1));
  return {
    hi: c.range[1],
    lo: c.range[0],
    sig: Math.abs(signature(c.keyName) ?? 0),
    foreign: 0.02,
    nps: [2, 3, 4, 5, 6.5][l],
    kinds: 4,
    sync: 0.03,
    leap: [0.01, 0.03, 0.05, 0.07, 0.1][l],
    span: Math.min(90, Math.round(c.duration * 0.7)),
    notes: Math.round(c.duration * [1.2, 1.6, 2, 2.6, 3][l]),
    points: [1.4, 3, 5, 7.5, 10][l],
  };
}

/** Which notes put each side to the test: the highest and the lowest of the work, those the key alters, the fastest tenth… */
export function tests(p: Tune): Record<Skill, (i: number) => boolean> {
  const a = anatomy(p),
    top = Math.max(cut(a.midi, 0.88), cut(a.midi, 0.5) + 1),
    bottom = Math.min(cut(a.midi, 0.12), cut(a.midi, 0.5) - 1),
    quick = cut(a.long, 0.1) * 1.02,
    late = Math.max(15, Math.max(...a.since) / 2);
  return {
    high: (i) => a.midi[i] >= top,
    low: (i) => a.midi[i] <= bottom,
    keys: (i) => a.foreign[i] || a.altered[i],
    fingers: (i) => a.long[i] <= quick,
    rhythm: () => true, // of the moment, not of the pitch: core/heard.ts
    leaps: (i) => a.leap[i],
    stamina: (i) => a.since[i] >= late,
  };
}
