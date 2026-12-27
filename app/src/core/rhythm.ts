import type { Dice } from './echo';
import type { Sign, Snippet } from './snippet';

/**
 * Rhythms for the exams: written by the app for each grade, told from others that are nearly the same, and tapped by the student. Pure: what sounds
 * is in ui/play.ts, and the page, in screens/Exam.vue.
 */
export interface Beat {
  /** quarters */ d: number;
  rest?: boolean;
  trip?: boolean;
  tie?: boolean;
}
export interface Rhythm {
  meter: [number, number];
  /** quarters between two ticks of the metronome */ beat: number;
  bars: Beat[][];
  groups?: number[];
}
type Cell = number[];
/** Of one beat or more. A negative number is a rest; what is not a multiple of a sixteenth, three in the time of two. */
const T = 1 / 3,
  TT = 2 / 3,
  SIMPLE: Record<number, Cell[]> = {
    1: [[1], [1], [0.5, 0.5], [0.5, 0.5], [2], [-1]],
    2: [[1], [0.5, 0.5], [2], [1.5, 0.5], [1.5, 0.5], [3], [-1], [-0.5, 0.5]],
    3: [
      [1],
      [0.5, 0.5],
      [1.5, 0.5],
      [0.25, 0.25, 0.25, 0.25],
      [0.5, 0.25, 0.25],
      [0.25, 0.25, 0.5],
      [0.75, 0.25],
      [T, T, T],
      [0.5, 1, 0.5],
      [-1],
    ],
    4: [
      [0.5, 0.5],
      [0.75, 0.25],
      [0.25, 0.5, 0.25],
      [0.25, 0.75],
      [-0.25, 0.25, 0.5],
      [0.5, -0.25, 0.25],
      [T, T, T],
      [0.5, 1, 0.5],
      [-0.5, 1, 0.5],
      [0.25, 0.25, 0.25, 0.25],
    ],
    5: [
      [0.25, 0.5, 0.25],
      [-0.25, 0.25, 0.25, 0.25],
      [0.25, 0.25, -0.25, 0.25],
      [TT, TT, TT],
      [T, T, T],
      [TT, T],
      [T, TT],
      [0.75, 0.25],
      [0.5, 1, 0.5],
      [0.25, 0.25, 0.5],
    ],
  },
  COMPOUND: Record<number, Cell[]> = {
    3: [[1.5], [0.5, 0.5, 0.5], [0.5, 0.5, 0.5], [1, 0.5], [1, 0.5], [3]],
    4: [
      [1.5],
      [0.5, 0.5, 0.5],
      [1, 0.5],
      [0.5, 1],
      [0.75, 0.25, 0.5],
      [0.5, 0.25, 0.25, 0.5],
      [-0.5, 0.5, 0.5],
      [0.25, 0.25, 0.25, 0.25, 0.25, 0.25],
    ],
    5: [
      [0.75, 0.25, 0.5],
      [0.5, 1],
      [0.25, 0.25, 0.5, 0.5],
      [0.5, -0.5, 0.5],
      [0.25, 0.25, 0.25, 0.25, 0.25, 0.25],
      [-0.5, 0.5, 0.5],
      [0.75, 0.75],
    ],
  },
  /** what fits in two and in three quavers of a lame bar */ LAME: Record<string, Cell[]> = {
    1: [[1], [0.5, 0.5], [0.5, 0.5], [0.25, 0.25, 0.5], [0.5, 0.25, 0.25]],
    1.5: [[1.5], [0.5, 0.5, 0.5], [1, 0.5], [0.5, 1]],
  };
const METERS: Record<number, [number, number][]> = {
    1: [
      [4, 4],
      [3, 4],
      [2, 4],
    ],
    2: [
      [4, 4],
      [3, 4],
      [2, 4],
    ],
    3: [
      [4, 4],
      [3, 4],
      [6, 8],
    ],
    4: [
      [4, 4],
      [6, 8],
      [9, 8],
      [3, 4],
    ],
    5: [
      [4, 4],
      [5, 8],
      [7, 8],
      [6, 8],
    ],
  },
  GROUPS: Record<string, number[][]> = {
    5: [
      [1.5, 1],
      [1, 1.5],
    ],
    7: [
      [1, 1, 1.5],
      [1.5, 1, 1],
    ],
  };
const pick = <X>(l: X[], dice: Dice) => l[Math.min(l.length - 1, Math.floor(dice() * l.length))],
  sum = (l: number[]) => l.reduce((a, b) => a + b, 0),
  size = (c: Cell) => sum(c.map(Math.abs)),
  odd = (d: number) => Math.abs(d * 8 - Math.round(d * 8)) > 1e-6;
const beats = (c: Cell): Beat[] =>
  c.map((d) => ({ d: Math.abs(d), ...(d < 0 ? { rest: true } : {}), ...(odd(d) ? { trip: true } : {}) }));

/** `bars`: how many; the last one of a rhythm ends on a note, never on a rest */
export function rhythm(grade: number, long = 2, dice: Dice = Math.random, meter?: [number, number]): Rhythm {
  const [n, u] = meter ?? pick(METERS[grade], dice),
    lame = GROUPS[n],
    beat = lame && u === 8 ? 0.5 : u === 8 ? 1.5 : 1,
    all = (n * 4) / u,
    groups = lame && u === 8 ? pick(lame, dice) : undefined;
  const bar = (): Cell[] => {
    if (groups) return groups.map((g) => pick(LAME[g], dice));
    const from = beat === 1.5 ? (COMPOUND[grade] ?? COMPOUND[3]) : SIMPLE[grade],
      l: Cell[] = [];
    let at = 0;
    while (at < all - 1e-6) {
      const fits = from.filter((c) => {
        const s = size(c);
        // What lasts two beats begins on a strong one, or the bar could not be read
        return (
          at + s <= all + 1e-6 && (s <= beat + 1e-6 || (n !== 3 ? (at / beat) % 2 === 0 : at === 0 || s <= 2))
        );
      });
      const c = pick(fits, dice);
      l.push(c);
      at += size(c);
    }
    return l;
  };
  for (;;) {
    const l = Array.from({ length: long }, bar),
      flat = l.flat(2),
      last = flat[flat.length - 1];
    // Something happens in it, and it comes to an end
    if (last < 0 || flat.filter((d) => d > 0).length < 2 + long || new Set(flat).size < 2) continue;
    if (flat.filter((d) => d < 0).length > long) continue;
    return { meter: [n, u], beat, bars: l.map((b) => beats(b.flat())), ...(groups ? { groups } : {}) };
  }
}
/** Where each note begins, in quarters */
export function onsets(r: Rhythm): number[] {
  const l: number[] = [];
  let q = 0,
    tied = false;
  for (const b of r.bars.flat()) {
    if (!b.rest && !tied) l.push(q);
    tied = !!b.tie;
    q += b.d;
  }
  return l;
}
export const length = (r: Rhythm) => sum(r.bars.flat().map((b) => b.d));
const same = (a: Rhythm, b: Rhythm) =>
  JSON.stringify(onsets(a).map((x) => Math.round(x * 24))) ===
  JSON.stringify(onsets(b).map((x) => Math.round(x * 24)));
/** Others of the same kind that do not sound like it, nor like each other: only one bar changes, whenever that can be */
export function decoys(r: Rhythm, grade: number, many = 2, dice: Dice = Math.random): Rhythm[] {
  const out: Rhythm[] = [];
  for (let k = 0; out.length < many && k < 200; k++) {
    const x = rhythm(grade, r.bars.length, dice, r.meter);
    if (r.groups && String(x.groups) !== String(r.groups)) continue;
    const at = Math.floor(dice() * r.bars.length),
      y = k < 120 ? { ...r, bars: r.bars.map((b, i) => (i === at ? x.bars[i] : b)) } : x;
    if (![r, ...out].some((z) => same(z, y)) && !y.bars.at(-1)!.at(-1)!.rest) out.push(y);
  }
  return out;
}
export const drawn = (r: Rhythm, on = 'E4'): Snippet => ({
  meter: r.meter,
  groups: r.groups ?? [r.beat === 0.5 ? 1 : r.beat],
  rhythm: true,
  bars: r.bars.map((b) => b.map((x): Sign => ({ n: x.rest ? null : on, d: x.d, trip: x.trip, tie: x.tie }))),
});

/** What a tap may be away from its note, in seconds, by grade */
export const NEAR = [0, 0.15, 0.14, 0.12, 0.11, 0.1];
export interface Tapped {
  /** of those there were */ ok: number;
  of: number;
  extra: number;
  /** how late all of them came, taken off before judging: loudspeakers and fingers have their own delay */ late: number;
  /** for each note, whether it was there */ each: boolean[];
}
/** `want`, `got`: seconds. The usual delay of all the taps does not count, and that of each one does. */
export function judge(want: number[], got: number[], near: number): Tapped {
  const guess = (shift: number) => {
    const free = got.map((x) => x - shift),
      each = want.map((w) => {
        let best = -1;
        free.forEach((x, i) => {
          if (Math.abs(x - w) <= near && (best < 0 || Math.abs(x - w) < Math.abs(free[best] - w))) best = i;
        });
        if (best >= 0) free[best] = Infinity;
        return best >= 0;
      });
    return { each, ok: each.filter(Boolean).length, extra: free.filter((x) => x < Infinity).length };
  };
  let best = { ...guess(0), late: 0 };
  // From a little early to as late as a wireless loudspeaker makes one
  for (let s = -0.08; s <= 0.32; s += 0.01) {
    const x = guess(s);
    if (x.ok - x.extra > best.ok - best.extra) best = { ...x, late: s };
  }
  return { ...best, of: want.length };
}
export const tappedWell = (x: Tapped) =>
  x.ok >= Math.ceil(x.of * 0.85) && x.extra <= Math.max(1, x.of * 0.15);
