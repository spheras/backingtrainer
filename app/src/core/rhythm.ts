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
  /** the notes it is on, one for each that is struck, if they matter: “G4” */ on?: string[];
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
/** Where each note begins, and how much it lasts with what is tied to it, in quarters */
export function spans(r: Rhythm): [at: number, long: number][] {
  const l: [number, number][] = [];
  let q = 0,
    tied = false;
  for (const b of r.bars.flat()) {
    if (!b.rest) {
      if (tied) l[l.length - 1][1] += b.d;
      else l.push([q, b.d]);
    }
    tied = !!b.tie;
    q += b.d;
  }
  return l;
}
export const onsets = (r: Rhythm) => spans(r).map((x) => x[0]);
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
/** Further than that, a tap may still be for a note: it came too soon or too late, but it was that one. Up to half the way to the notes beside it. */
const FAR = 0.35;
export const reaches = (want: number[], near: number): [before: number, after: number][] =>
  want.map((w, i) => {
    const half = (x: number | undefined) =>
      Math.max(near, Math.min(FAR, x === undefined ? FAR : Math.abs(w - x) / 2));
    return [half(want[i - 1]), half(want[i + 1])];
  });
export interface Tapped {
  /** of those there were */ ok: number;
  of: number;
  /** taps where there was nothing */ extra: number;
  /** notes that were tapped, but too soon, and too late */ rushed: number;
  dragged: number;
  /** how late all of them came, taken off before judging: loudspeakers and fingers have their own delay */ late: number;
  /** for each note, whether it was there */ each: boolean[];
  /** and which of the taps it was, or -1 */ by: number[];
  /** the same for those that came too soon or too late */ astray: number[];
}
/** `want`, `got`: seconds. The usual delay of all the taps does not count, and that of each one does. */
export function judge(want: number[], got: number[], near: number): Tapped {
  const guess = (shift: number) => {
    const free = got.map((x) => x - shift),
      by = want.map((w) => {
        let best = -1;
        free.forEach((x, i) => {
          if (Math.abs(x - w) <= near && (best < 0 || Math.abs(x - w) < Math.abs(free[best] - w))) best = i;
        });
        if (best >= 0) free[best] = Infinity;
        return best;
      }),
      each = by.map((x) => x >= 0);
    return { each, by, ok: each.filter(Boolean).length, extra: free.filter((x) => x < Infinity).length };
  };
  let best = { ...guess(0), late: 0 };
  // From a little early to as late as a wireless loudspeaker makes one
  for (let s = -0.08; s <= 0.32; s += 0.01) {
    const x = guess(s);
    if (x.ok - x.extra > best.ok - best.extra) best = { ...x, late: s };
  }
  // Many delays may do: that of this person is in the middle of what each tap was late
  const off = best.by.flatMap((g, i) => (g < 0 ? [] : [got[g] - want[i]])).sort((a, b) => a - b);
  const late = off.length ? off[off.length >> 1] : best.late;
  // And they are judged from there: moving all of them to save one that was late is not fair with what was said while they went by
  best = { ...guess(late), late };
  const reach = reaches(want, near),
    left = new Set(got.map((_, i) => i).filter((i) => !best.by.includes(i))),
    from = (i: number, k: number) => got[i] - late - want[k];
  let rushed = 0,
    dragged = 0;
  const astray = want.map((_, k) => {
    if (best.by[k] >= 0) return -1;
    const l = [...left].filter((i) => from(i, k) >= -reach[k][0] && from(i, k) <= reach[k][1]),
      i = l.sort((a, b) => Math.abs(from(a, k)) - Math.abs(from(b, k)))[0] ?? -1;
    if (i < 0) return -1;
    left.delete(i);
    if (from(i, k) < 0) rushed++;
    else dragged++;
    return i;
  });
  return { ...best, extra: left.size, astray, rushed, dragged, late, of: want.length };
}
export const tappedWell = (x: Tapped) =>
  x.ok >= Math.ceil(x.of * 0.85) && x.extra <= Math.max(1, x.of * 0.15);

/* ── Pressing each note for as long as it lasts: only where that is what is being learnt, or for whoever wants it. A drum is struck. ── */
/** From this length on, in seconds, it is told whether a note was held */
export const LONG = 0.42;
const /** of its length, what is enough */ ENOUGH = 0.6,
  /** and how much after its end it may still sound, in seconds */ OVER = 0.32;
/** `long`: what the note lasts; `held`: what the finger stayed. In seconds. */
export const heldWell = (long: number, held: number) => held >= long * ENOUGH && held <= long + OVER;

/** `off`: too soon or too late */
export type How = 'exact' | 'good' | 'off' | 'no' | '';
/** What is said while it is being tapped. It does not decide anything: that is for `judge`, which hears all of it before it speaks. */
export class Live {
  /** for each note */ readonly how: How[];
  /** notes in a row, without a mistake between them */ streak = 0;
  private open: { i: number; at: number } | null = null;
  private reach: [before: number, after: number][];
  constructor(
    /** seconds */ readonly want: [at: number, long: number][],
    readonly near: number,
    /** how late the taps of this person come, on this device */ public shift = 0,
  ) {
    this.how = want.map(() => '');
    this.reach = reaches(
      want.map((w) => w[0]),
      near,
    );
  }
  /** Which note it was, and how early (−) or late (+); null if there was none to be tapped */
  down(at: number): { i: number; off: number; exact: boolean; far: boolean; long: number } | null {
    const x = at - this.shift;
    let i = -1;
    this.want.forEach(([w], k) => {
      if (
        // One that was touched too soon may still be touched in its place
        (!this.how[k] || (this.how[k] === 'off' && Math.abs(x - w) <= this.near)) &&
        x - w >= -this.reach[k][0] &&
        x - w <= this.reach[k][1] &&
        (i < 0 || Math.abs(x - w) < Math.abs(x - this.want[i][0]))
      )
        i = k;
    });
    this.open = null;
    if (i < 0) {
      this.streak = 0;
      return null;
    }
    const off = x - this.want[i][0],
      exact = Math.abs(off) <= Math.min(0.056, this.near * 0.4),
      far = Math.abs(off) > this.near;
    this.how[i] = exact ? 'exact' : far ? 'off' : 'good';
    if (!far) this.streak++;
    this.open = { i, at };
    this.shift = Math.max(-0.08, Math.min(0.32, this.shift + off * 0.25));
    return { i, off, exact, far, long: this.want[i][1] };
  }
  /** The finger goes up: whether the note had its length; null if it is too short for that */
  up(at: number): { i: number; well: boolean; short: boolean } | null {
    const o = this.open;
    this.open = null;
    if (!o || this.want[o.i][1] < LONG) return null;
    const long = this.want[o.i][1],
      held = at - o.at,
      well = heldWell(long, held);
    return { i: o.i, well, short: held < long };
  }
  /** Notes that have gone by without anybody */
  pass(at: number): number[] {
    const out: number[] = [];
    this.want.forEach(([w], k) => {
      if (!this.how[k] && at - this.shift > w + this.reach[k][1]) {
        this.how[k] = 'no';
        this.streak = 0;
        out.push(k);
      }
    });
    return out;
  }
}

/** What was written and what was done, one over the other: seconds from the first beat, without the usual delay */
export interface Trace {
  want: [at: number, long: number][];
  got: {
    at: number;
    long: number;
    how: How;
    /** it had its length; undefined if it is too short to tell */ kept?: boolean;
  }[];
  /** of the notes long enough, how many there were and how many were held */ long: number;
  kept: number;
  /** all of it, and in its place */ exact: boolean;
}
export function trace(
  want: Trace['want'],
  got: [down: number, up: number][],
  x: Tapped,
  near: number,
  /** without it only where each note begins is told, and there is no length in what is drawn */ holds = true,
): Trace {
  const of = new Map(x.by.map((g, i) => [g, i])),
    astray = new Set(x.astray),
    l = got.map(([a, b], g): Trace['got'][number] => {
      const i = of.get(g) ?? -1,
        at = a - x.late,
        stayed = holds ? b - a : 0;
      if (i < 0) return { at, long: stayed, how: astray.has(g) ? 'off' : 'no' };
      const [w, long] = want[i];
      return {
        at,
        long: stayed,
        how: Math.abs(at - w) <= near * 0.45 ? 'exact' : 'good',
        ...(holds && long >= LONG && { kept: heldWell(long, b - a) }),
      };
    }),
    long = holds ? want.filter((w) => w[1] >= LONG).length : 0,
    kept = l.filter((y) => y.kept).length;
  return {
    want,
    got: l,
    long,
    kept,
    exact:
      x.ok === x.of && !x.extra && kept === long && l.filter((y) => y.how === 'exact').length >= x.of * 0.7,
  };
}
/** Most of what is long was held: what the machine of rhythms asks for, besides the taps */
export const keptWell = (x: Trace) => x.kept >= Math.floor(x.long * 0.6);
