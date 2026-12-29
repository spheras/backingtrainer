import type { Dice } from './echo';

/**
 * Circles of rhythm: each circle is a beat, cut in slices as large as its notes are long. They come down in a queue; one is struck for four beats, and
 * then it is the turn of the next one, which has been seen coming. Pure: seconds from the first beat. The page and the sound are in screens/Slices.vue.
 */
export interface Figure {
  id: string;
  /** what each note lasts, in beats */ cuts: number[];
  colour: string;
}
const T = 1 / 3;
/** In the order in which they come in */
export const FIGURES: Figure[] = [
  { id: 'one', cuts: [1], colour: '#8c7bff' },
  { id: 'two', cuts: [0.5, 0.5], colour: '#ff8fb8' },
  { id: 'four', cuts: [0.25, 0.25, 0.25, 0.25], colour: '#f2495c' },
  { id: 'long-short-short', cuts: [0.5, 0.25, 0.25], colour: '#d99a5b' },
  { id: 'short-short-long', cuts: [0.25, 0.25, 0.5], colour: '#ff8a2a' },
  { id: 'three', cuts: [T, T, T], colour: '#ff4fa3' },
  { id: 'dotted', cuts: [0.75, 0.25], colour: '#ffd23e' },
  { id: 'short-long-short', cuts: [0.25, 0.5, 0.25], colour: '#38a9f0' },
  { id: 'dotted-last', cuts: [0.25, 0.75], colour: '#7ed957' },
];
/** beats that each circle stays */
export const TIMES = 4;
export const LIVES = 4;
/** circles in each level */ const EACH = 4;
/** beats a minute, to begin with */
export const PACES = { calm: 56, steady: 72, brisk: 92 };
export type Pace = keyof typeof PACES;
export const levelOf = (disc: number) => 1 + Math.floor(disc / EACH);
/** Each level is a little quicker, and brings a figure while there are any left */
export const speedOf = (pace: Pace, level: number) =>
  Math.min(PACES[pace] + 50, PACES[pace] + (level - 1) * 3);
export const starsFor = (level: number) => (level >= 10 ? 3 : level >= 7 ? 2 : level >= 4 ? 1 : 0);

export type Went = '' | 'exact' | 'good' | 'no';
export interface Note {
  at: number;
  /** seconds before and after its moment in which it is still that one */ near: number;
  time: number;
  slice: number;
  how: Went;
}
export interface Disc {
  n: number;
  level: number;
  of: Figure;
  from: number;
  /** seconds */ beat: number;
  notes: Note[];
  /** how each of its times went, when it is over */ times: Went[];
  /** a touch where there was nothing */ spoilt: boolean[];
  over: boolean;
}
export class Slices {
  readonly discs: Disc[] = [];
  lives = LIVES;
  score = 0;
  /** circles in a row that were right */ streak = 0;
  best = 0;
  right = 0;
  /** how late the touches come, on this device */ shift = 0;
  constructor(
    readonly pace: Pace,
    private readonly dice: Dice = Math.random,
  ) {}
  private figure(n: number): Figure {
    const known = Math.min(FIGURES.length, 1 + levelOf(n)),
      was = this.discs[n - 1]?.of,
      before = this.discs[n - 2]?.of;
    if (!n) return FIGURES[0];
    // What is new comes at once, and again before its level is over
    if (n % EACH === (n < EACH ? 1 : 0) && known > Math.min(FIGURES.length, levelOf(n)))
      return FIGURES[known - 1];
    const l = FIGURES.slice(0, known).filter((f) => f !== was && (known < 4 || f !== before));
    // The last ones that were learnt come more often than a plain beat
    const weights = l.map((f) => 1 + FIGURES.indexOf(f) / 3),
      all = weights.reduce((a, b) => a + b, 0);
    let x = this.dice() * all;
    return l[weights.findIndex((w) => (x -= w) < 0)] ?? l[l.length - 1];
  }
  /** The circle of that number, with all of those before */
  disc(n: number): Disc {
    while (this.discs.length <= n) {
      const i = this.discs.length,
        level = levelOf(i),
        beat = 60 / speedOf(this.pace, level),
        of = this.figure(i),
        last = this.discs[i - 1],
        from = last ? last.from + last.beat * TIMES : 0,
        gap = Math.min(...of.cuts) * beat,
        notes: Note[] = [];
      for (let time = 0; time < TIMES; time++) {
        let at = from + time * beat;
        of.cuts.forEach((d, slice) => {
          // Nobody knows yet how late the touches come: the first ones have more room
          notes.push({ at, near: Math.min(i ? 0.15 : 0.26, gap * 0.46), time, slice, how: '' });
          at += d * beat;
        });
      }
      this.discs.push({
        n: i,
        level,
        of,
        from,
        beat,
        notes,
        times: [],
        spoilt: Array(TIMES).fill(false),
        over: false,
      });
    }
    return this.discs[n];
  }
  /** Which one it is at that moment */
  now(at: number): number {
    let n = 0;
    while (this.disc(n + 1).from <= at) n++;
    return n;
  }
  /** What was touched; null, if there was nothing there */
  down(at: number): { disc: Disc; note: Note; off: number } | null {
    const x = at - this.shift,
      n = this.now(Math.max(0, x));
    let found: { disc: Disc; note: Note; off: number } | null = null;
    for (const k of [n - 1, n, n + 1]) {
      if (k < 0) continue;
      const disc = this.disc(k);
      for (const note of disc.notes) {
        const off = x - note.at;
        if (
          !note.how &&
          !disc.over &&
          Math.abs(off) <= note.near &&
          (!found || Math.abs(off) < Math.abs(found.off))
        )
          found = { disc, note, off };
      }
    }
    if (!found) {
      const d = this.disc(n),
        time = Math.floor((x - d.from) / d.beat);
      if (x > -0.05 && time >= 0 && time < TIMES) d.spoilt[time] = true;
      return null;
    }
    found.note.how = Math.abs(found.off) <= Math.min(0.055, found.note.near * 0.6) ? 'exact' : 'good';
    this.shift = Math.max(-0.08, Math.min(0.3, this.shift + found.off * 0.18));
    return found;
  }
  /** What has gone by: the times that are over, and the circles, with what they were worth */
  pass(at: number): { disc: Disc; won: 'all' | 'most' | 'no'; points: number }[] {
    const out: ReturnType<Slices['pass']> = [],
      x = at - this.shift;
    for (const d of this.discs) {
      if (d.over || d.from > x) continue;
      for (const n of d.notes) if (!n.how && x > n.at + n.near) n.how = 'no';
      for (let t = d.times.length; t < TIMES; t++) {
        const l = d.notes.filter((n) => n.time === t);
        // The last one may still be touched
        if (l.some((n) => !n.how) || x < d.from + (t + 1) * d.beat - l[l.length - 1].near) break;
        d.times.push(
          d.spoilt[t] || l.some((n) => n.how === 'no')
            ? 'no'
            : l.every((n) => n.how === 'exact')
              ? 'exact'
              : 'good',
        );
      }
      if (d.times.length < TIMES) continue;
      d.over = true;
      const well = d.times.filter((w) => w !== 'no').length,
        // The first time one is still finding it: it is forgiven
        won = well === TIMES ? 'all' : well >= TIMES - 1 ? 'most' : 'no';
      let points = 0;
      if (won === 'no') {
        this.lives--;
        this.streak = 0;
      } else {
        this.right++;
        this.streak++;
        this.best = Math.max(this.best, this.streak);
        points =
          (won === 'all' ? 100 : 50) +
          10 * d.times.filter((w) => w === 'exact').length +
          10 * Math.min(10, this.streak - 1);
        this.score += points;
        // Eight in a row give a life back
        if (this.streak % 8 === 0 && this.lives < LIVES) this.lives++;
      }
      out.push({ disc: d, won, points });
    }
    return out;
  }
  /** After a rest, the circle that was there begins again, at this moment */
  again(n: number, from: number) {
    this.discs.length = Math.min(this.discs.length, n + 5);
    let at = from;
    for (const d of this.discs.slice(n)) {
      const by = at - d.from;
      d.from = at;
      for (const x of d.notes) {
        x.at += by;
        x.how = '';
      }
      d.times = [];
      d.spoilt.fill(false);
      d.over = false;
      at += d.beat * TIMES;
    }
  }
}
