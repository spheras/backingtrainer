import type { Dice } from './echo';
import type { Source } from './maker';
import { Book, type Phrase, type Planned } from './patterns';
import { spans, type Rhythm } from './rhythm';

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
  /** the rhythm of its level; none, if it is a mixture */ name: string | null;
  /** beats a minute */ speed: number;
  /** the phrase it belongs to, of one or two bars */ phrase: Phrase;
  /** how many times its phrase comes, if it begins the first of them; 0 in the others */ run: number;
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
export const PACES = { calm: 0.85, steady: 1, brisk: 1.25 };
export type Pace = keyof typeof PACES;
/** What a touch may be away, by grade; and further than that it is told that it came too soon or too late, but it was for that note */
const NEAR = [0, 0.15, 0.14, 0.12, 0.11, 0.1],
  FAR = 0.3;
export const starsFor = (bars: number) => (bars >= 80 ? 3 : bars >= 36 ? 2 : bars >= 12 ? 1 : 0);

export interface Ways {
  /** what gives it its phrases; without it, the rhythms that everybody has heard */ from?: Source;
  /** it is practice, and not a game: no life is lost, what got away comes back at once until it comes out, and it goes slower for whoever needs it */
  calm?: boolean;
}
export class Ribbon {
  readonly bars: Bar[] = [];
  lives = LIVES;
  /** bars that came out, and how many in a row without a slip */ done = 0;
  row = 0;
  /** notes in a row */ streak = 0;
  best = 0;
  /** how late the touches come on this device */ shift = 0;
  private again: Phrase[] = [];
  private plan: Planned[] = [];
  private level: number;
  private readonly book: Source;
  /** how fast, against what its phrases say */ private pace = 1;
  constructor(
    dice: Dice = Math.random,
    pace: Pace = 'steady',
    /** the level it begins with */ readonly first = 1,
    private readonly ways: Ways = {},
  ) {
    this.level = first - 1;
    this.book = ways.from ?? new Book(dice, PACES[pace]);
  }
  bar(n: number): Bar {
    while (this.bars.length <= n) {
      const last = this.bars[this.bars.length - 1];
      if (!this.plan.length) this.fill(last);
      const { of: phrase, level, name, speed: usual, back } = this.plan.shift()!,
        speed = Math.round(usual * this.pace),
        beat = 60 / speed,
        more = this.plan.findIndex((y) => y.of !== phrase),
        first = last?.phrase !== phrase || last.level !== level || last.back !== !!back;
      phrase.forEach((of, i) => {
        const quarter = beat / of.beat,
          before = this.bars[this.bars.length - 1],
          from = before ? before.from + before.long : 0;
        this.bars.push({
          n: this.bars.length,
          level,
          name,
          speed,
          phrase,
          run: i || !first ? 0 : 1 + (more < 0 ? this.plan.length : more),
          of,
          from,
          quarter,
          beat,
          long: ((of.meter[0] * 4) / of.meter[1]) * quarter,
          notes: spans(of).map(([q, d]) => ({ at: from + q * quarter, long: d * quarter, how: '' })),
          extra: 0,
          back: !!back,
        });
      });
    }
    return this.bars[n];
  }
  /** What got away in a level comes again before the next one, to end up knowing it */
  private fill(last?: Bar) {
    if (last && this.again.length)
      this.plan = this.again.map((of) => {
        const { level, name, speed } = this.bars.find((b) => b.phrase === of)!;
        return { of, level, name, speed, back: true };
      });
    else this.plan = this.book.level(++this.level);
    this.again = [];
  }
  /** The next phrase that is not that of this bar, as far as it is known; null, if what comes is another level */
  after(n: number): Phrase | null {
    const { phrase } = this.bar(n);
    return (
      this.bars.slice(n + 1).find((x) => x.phrase !== phrase)?.phrase ??
      this.plan.find((x) => x.of !== phrase)?.of ??
      null
    );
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
      near = Math.min(b.n ? NEAR[Math.min(5, Math.ceil(b.level / 4))] : 0.22, gap * 0.46);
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
      this.settle(b);
      over.push(b);
    }
    return { missed, over };
  }
  /** What a bar has come to */
  settle(b: Bar) {
    const slips = b.notes.filter((n) => n.how === 'no' || n.how === 'off').length + b.extra;
    // Of one long note alone, that slip is all there was
    b.won = !slips ? 'all' : slips === 1 && b.notes.some((n) => n.how && n.how !== 'no') ? 'nearly' : 'no';
    if (this.ways.calm) return this.practised(b);
    if (b.won === 'no') {
      this.lives--;
      this.row = 0;
      if (!b.back && !this.again.includes(b.phrase)) this.again.push(b.phrase);
    } else {
      this.done++;
      this.row = b.won === 'all' ? this.row + 1 : 0;
      // Eight without a slip give a life back
      if (this.row && this.row % 8 === 0 && this.lives < LIVES) this.lives++;
    }
  }
  private practised(b: Bar) {
    const { phrase, level, name } = b;
    if (b.won === 'no') {
      this.row = 0;
      this.pace = Math.max(0.6, this.pace - 0.08);
      // After what comes now, unless it is there already
      if (!this.plan.some((x) => x.of === phrase && x.back))
        this.plan.splice(Math.min(1, this.plan.length), 0, {
          of: phrase,
          level,
          name,
          speed: this.plan[0]?.speed ?? Math.round(b.speed / this.pace),
          back: true,
        });
      return;
    }
    this.done++;
    this.row = b.won === 'all' ? this.row + 1 : 0;
    if (this.row && this.row % 3 === 0) this.pace = Math.min(1, this.pace + 0.08);
  }
  /** After a rest, the bar that was there begins again */
  restart(n: number) {
    for (const b of this.bars.slice(n)) {
      for (const x of b.notes) x.how = '';
      b.extra = 0;
      b.won = undefined;
    }
    this.streak = 0;
  }
}
