import { signature as signs } from './filter';
import type { PieceInfo } from './types';

/**
 * On which rung of the training (core/ladder.ts) each figure and each note is learnt, and so where one has to be to read a score. The same tables
 * serve for the pages of the training and for whole works: whoever has learnt one sharp is shown those that have one. Pure.
 */
const near = (a: number, b: number) => Math.abs(a - b) < 0.02;
export const tidy = (x: number) => String(Math.round(x * 1000) / 1000);
/** What begins in a beat, and how far from it; a rest is negative */
export const SIMPLE: Record<string, number> = {
    '': 1,
    '1': 1,
    '2': 1,
    '3': 2,
    '4': 2,
    '-1': 3,
    '-2': 3,
    '-3': 3,
    '-4': 3,
    '0.5,0.5': 4,
    '1.5': 5,
    '@0.5:0.5': 5,
    '0.25,0.25,0.25,0.25': 7,
    '0.5,0.25,0.25': 8,
    '0.25,0.25,0.5': 8,
    '@0.5:0.25,0.25': 8,
    '0.75,0.25': 9,
    '-0.5,0.5': 10,
    '0.5,-0.5': 10,
    '@0.5:-0.5': 10,
    '0.5,1': 11,
    '0.5,1.5': 11,
    '0.5,2': 11,
    '-0.5,1': 11,
    '-0.5,1.5': 11,
    '@0.5:1': 11,
    '@0.5:1.5': 11,
  },
  /** where everything that is not in the tables is */ ANY = 15,
  TIES = 6,
  COMPOUND = 12,
  QUICK = 13,
  THREES = 14,
  /** with sharps or flats that the signature does not say */ SIGNED = 6;
/** The rung of a beat: what sounds in it, from where it begins */
export const inBeat = (from: number, l: number[], three: boolean) =>
  three
    ? l.every((d) => [0.5, 1, 1.5, 3].some((y) => near(Math.abs(d), y)))
      ? COMPOUND
      : QUICK
    : (SIMPLE[(near(from, 0) ? '' : `@${tidy(from)}:`) + l.map(tidy).join(',')] ?? ANY);
const REACH: [lo: number, hi: number, rung: number][] = [
  [67, 71, 1],
  [67, 74, 2],
  [64, 74, 3],
  [62, 79, 4],
  [60, 81, 5],
  [60, 84, 10],
  [59, 91, 12],
];
/** The rung where one can read from this note to that one; null, if it is out of reach */
export const reachOf = (lo: number, hi: number): number | null =>
  REACH.find(([a, z]) => lo >= a && hi <= z)?.[2] ?? null;
export const signedOf = (key: number) =>
  !key ? 0 : key === 1 ? 7 : key === -1 ? 8 : Math.abs(key) === 2 ? 9 : Math.abs(key) === 3 ? 11 : 13;

export interface Rungs {
  rhythm: number;
  reading: number;
}
/** What a whole work asks for. What comes in it once or twice is learnt there, and does not count. */
export function rungsOf({
  solo,
  meter,
  beat,
  keyName,
  /** a figure that is not in the tables only because its last note is held over is read as a tie, and not as anything at all */ held = false,
}: Pick<PieceInfo, 'solo' | 'meter' | 'beat' | 'keyName'> & { held?: boolean }): Rungs {
  const three = near(beat, 1.5),
    lame = !three && !near(beat % 1, 0) && meter[1] === 8 && meter[0] !== 3,
    pulse = three ? 1.5 : 1,
    bar = (meter[0] * 4) / meter[1],
    seen = new Map<number, number>(),
    see = (rung: number) => seen.set(rung, (seen.get(rung) ?? 0) + 1),
    beats = new Map<number, { from: number; l: number[] }>();
  let end = solo[0]?.[0] ?? 0;
  for (const [q, d] of solo) {
    // A gap that can be written is a rest; the rest are breaths
    const gap = q - end >= 0.24 ? q - end : 0;
    for (const [at, long] of gap
      ? [
          [end, -gap],
          [q, d],
        ]
      : [[q, d]]) {
      const k = Math.floor(at / pulse + 0.01),
        g = beats.get(k) ?? { from: at - k * pulse, l: [] };
      g.l.push(long);
      beats.set(k, g);
    }
    end = q + d;
    const into = ((q % bar) + bar) % bar;
    if (into + d > bar + 0.02) see(TIES);
  }
  for (const g of beats.values()) {
    const inside = [
      g.from,
      ...g.l.map((_, i) => g.from + g.l.slice(0, i + 1).reduce((a, x) => a + Math.abs(x), 0)),
    ];
    if (!three && inside.some((x) => [1 / 3, 2 / 3].some((y) => near(x % 1, y)))) see(THREES);
    else if (lame) see(ANY);
    else {
      // A rest may be as long as it likes: it is read all the same
      const l = g.l.map((x) => (x < -4 ? -4 : x));
      let rung =
        near(g.from, 0) && l.length === 1 && l[0] < 0 && near(l[0] % 1, 0) ? 3 : inBeat(g.from, l, three);
      if (held && rung >= (three ? QUICK : ANY)) {
        const over = inside[inside.length - 1] - pulse,
          last = l[l.length - 1];
        if (over > 0.02 && last - over > 0.02)
          rung = Math.min(rung, Math.max(TIES, inBeat(g.from, [...l.slice(0, -1), last - over], three)));
      }
      see(rung);
    }
  }
  const few = Math.max(2, beats.size * 0.03),
    rhythm = Math.max(three ? COMPOUND : 1, ...[...seen].filter(([, n]) => n > few).map(([r]) => r));
  const midi = solo.map((n) => n[2]).sort((a, b) => a - b),
    at = (s: number) => midi[Math.min(midi.length - 1, Math.floor(midi.length * s))],
    key = signs(keyName) ?? 0,
    own = new Set(Array.from({ length: 7 }, (_, i) => ((((key - 1 + i) * 7) % 12) + 12) % 12)),
    foreign = midi.filter((m) => !own.has(m % 12)).length / midi.length;
  return {
    rhythm,
    reading: Math.max(reachOf(at(0.01), at(0.99)) ?? 13, foreign > 0.02 ? SIGNED : 0, signedOf(key)),
  };
}
