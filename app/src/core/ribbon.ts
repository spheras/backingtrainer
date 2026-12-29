import type { Dice } from './echo';
import { rhythm, spans, type Rhythm } from './rhythm';

/**
 * The machine of rhythms: a ribbon of paper that never stops, bar after bar, and each note is struck when it gets to the mark. Pure: seconds from the
 * first beat. The page is screens/Beats.vue, and the ribbon is drawn by ui/ribbon.
 */
export type Went = '' | 'exact' | 'good' | 'off' | 'no';
export interface Mark {
  at: number;
  long: number;
  how: Went;
}
export interface Bar {
  n: number;
  level: number;
  /** one bar */ of: Rhythm;
  from: number;
  /** seconds of a quarter, of a beat, and of all of it */ quarter: number;
  beat: number;
  long: number;
  notes: Mark[];
  /** touches where there was nothing */ extra: number;
  /** it got away before, and comes again */ back: boolean;
  won?: 'all' | 'nearly' | 'no';
}
export const LIVES = 4;
/** bars in each level */ const EACH = 6;
const METERS: [number, number][] = [
  [4, 4],
  [3, 4],
  [4, 4],
  [6, 8],
];
/** What a touch may be away, by grade; and further than that it is told that it came too soon or too late, but it was for that note */
const NEAR = [0, 0.15, 0.14, 0.12, 0.11, 0.1],
  FAR = 0.3;
export const levelOf = (bar: number) => 1 + Math.floor(bar / EACH);
export const meterOf = (level: number) => METERS[(level - 1) % METERS.length];
/** Beats a minute: each level is quicker than the one before, except when it brings harder figures */
export const speedOf = (level: number) => (level <= 5 ? 60 + 3 * level : Math.min(120, 75 + 5 * (level - 5)));
export const starsFor = (bars: number) => (bars >= 36 ? 3 : bars >= 20 ? 2 : bars >= 8 ? 1 : 0);

export class Ribbon {
  readonly bars: Bar[] = [];
  lives = LIVES;
  /** bars that came out, and how many in a row without a slip */ done = 0;
  row = 0;
  /** notes in a row */ streak = 0;
  best = 0;
  /** how late the touches come on this device */ shift = 0;
  private again: Rhythm[] = [];
  constructor(private readonly dice: Dice = Math.random) {}
  bar(n: number): Bar {
    while (this.bars.length <= n) {
      const i = this.bars.length,
        level = levelOf(i),
        meter = meterOf(level),
        last = this.bars[i - 1],
        // What got away comes again, if it is still written in the same time
        k = this.again.findIndex((r) => String(r.meter) === String(meter)),
        back = k >= 0 && !last?.back,
        of = back ? this.again.splice(k, 1)[0] : this.fresh(Math.min(5, level), meter),
        beat = 60 / speedOf(level),
        quarter = beat / of.beat,
        from = last ? last.from + last.long : 0;
      this.bars.push({
        n: i,
        level,
        of,
        from,
        quarter,
        beat,
        long: ((meter[0] * 4) / meter[1]) * quarter,
        notes: spans(of).map(([q, d]) => ({ at: from + q * quarter, long: d * quarter, how: '' })),
        extra: 0,
        back,
      });
    }
    return this.bars[n];
  }
  private fresh(grade: number, meter: [number, number]): Rhythm {
    const was = JSON.stringify(this.bars[this.bars.length - 1]?.of.bars);
    for (let k = 0; ; k++) {
      const r = rhythm(grade, 1, this.dice, meter);
      if (k > 9 || JSON.stringify(r.bars) !== was) return r;
    }
  }
  now(at: number): number {
    let n = 0;
    while (this.bar(n + 1).from <= at) n++;
    return n;
  }
  private near(b: Bar, i: number): [near: number, far: number] {
    const x = b.notes[i],
      before = b.notes[i - 1] ?? this.bars[b.n - 1]?.notes.at(-1),
      after = b.notes[i + 1] ?? this.bar(b.n + 1).notes[0],
      gap = Math.min(before ? x.at - before.at : 1, after.at - x.at),
      // Nobody knows yet how late the touches come
      near = Math.min(b.n ? NEAR[Math.min(5, b.level)] : 0.22, gap * 0.46);
    return [near, Math.max(near, Math.min(FAR, gap * 0.5))];
  }
  /** What was touched; null, if there was nothing there */
  down(at: number): { bar: Bar; note: Mark; off: number; exact: boolean; far: boolean; long: number } | null {
    const x = at - this.shift,
      n = this.now(Math.max(0, x));
    let found: { bar: Bar; note: Mark; off: number; near: number } | null = null;
    for (const k of [n - 1, n, n + 1]) {
      if (k < 0) continue;
      const bar = this.bar(k);
      if (bar.won) continue;
      bar.notes.forEach((note, i) => {
        const off = x - note.at,
          [near, far] = this.near(bar, i);
        if (note.how || Math.abs(off) > far) return;
        if (!found || Math.abs(off) < Math.abs(found.off)) found = { bar, note, off, near };
      });
    }
    // Only assigned inside the loop, which the compiler does not see
    const f = found as { bar: Bar; note: Mark; off: number; near: number } | null;
    if (!f) {
      if (x > -0.05) this.bar(n).extra++;
      this.streak = 0;
      return null;
    }
    const far = Math.abs(f.off) > f.near,
      exact = Math.abs(f.off) <= Math.min(0.055, f.near * 0.6);
    f.note.how = exact ? 'exact' : far ? 'off' : 'good';
    this.streak = far ? 0 : this.streak + 1;
    this.best = Math.max(this.best, this.streak);
    this.shift = Math.max(-0.08, Math.min(0.3, this.shift + f.off * 0.18));
    return { bar: f.bar, note: f.note, off: f.off, exact, far, long: f.note.long };
  }
  /** Notes that nobody touched, and the bars that are over */
  pass(at: number): { missed: boolean; over: Bar[] } {
    const x = at - this.shift,
      over: Bar[] = [];
    let missed = false;
    for (let k = 0; k < this.bars.length; k++) {
      const b = this.bars[k];
      if (b.won) continue;
      if (b.from > x) break;
      b.notes.forEach((n, i) => {
        if (n.how || x <= n.at + this.near(b, i)[1]) return;
        n.how = 'no';
        this.streak = 0;
        missed = true;
      });
      if (b.notes.some((n) => !n.how) || x < b.from + b.long - 0.12) continue;
      const slips = b.notes.filter((n) => n.how === 'no' || n.how === 'off').length + b.extra;
      b.won = slips ? (slips === 1 ? 'nearly' : 'no') : 'all';
      if (b.won === 'no') {
        this.lives--;
        this.row = 0;
        this.again.push(b.of);
      } else {
        this.done++;
        this.row = b.won === 'all' ? this.row + 1 : 0;
        // Eight without a slip give a life back
        if (this.row && this.row % 8 === 0 && this.lives < LIVES) this.lives++;
      }
      over.push(b);
    }
    return { missed, over };
  }
  /** After a rest, the bar that was there begins again */
  restart(n: number) {
    this.bars.length = Math.min(this.bars.length, n + 1);
    const b = this.bar(n);
    for (const x of b.notes) x.how = '';
    b.extra = 0;
    b.won = undefined;
    this.streak = 0;
  }
}
