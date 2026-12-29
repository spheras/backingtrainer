import type { Dice } from './echo';
import { RHYTHM } from './ladder';
import { bars } from './music';
import type { Phrase, Planned } from './patterns';
import type { Beat } from './rhythm';
import { midiOf, parse } from './snippet';
import { keyOf } from './workshop';

/**
 * Exercises made on the spot, that do not end: “with the dotted crotchet”, “with G, A and B, and look for the B”. Whoever teaches says what is new and
 * what is known, and phrases of two bars come out, one after another, for as long as somebody needs them. They are not bars by chance: each one is
 * made of a pattern that is repeated, and that is changed a little, as in core/patterns.ts. Pure. See docs/design/teaching.md.
 */
export interface Order {
  /** what is new in this step of the training of rhythm (core/ladder.ts), among what was learnt before it */ step?: number;
  /** or these figures: what goes in a beat or in two, in quarters; a rest, if negative */ figures?: number[][];
  /** what is known already, to go with them */ known?: number[][];
  /** the notes there are, as they are written, home first: “G4” */ notes?: string[];
  /** the ones that have to come often */ fresh?: string[];
  /** or this music, by pairs of bars, instead of making it */ music?: string;
  meter?: [number, number];
  key?: number;
  /** beats a minute */ bpm?: number;
}
/** What gives a ribbon its phrases (core/ribbon.ts) */
export interface Source {
  level(n: number): Planned[];
}
type Cell = Beat[];
const near = (a: number, b: number) => Math.abs(a - b) < 1e-6,
  pick = <X>(l: readonly X[], dice: Dice) => l[Math.min(l.length - 1, Math.floor(dice() * l.length))],
  sum = (c: Cell) => c.reduce((a, b) => a + b.d, 0),
  odd = (d: number) => !near(d * 8, Math.round(d * 8)),
  /** 0.3333, as it is written, is a third part */ exact = (d: number) =>
    odd(d) && Math.abs(d * 3 - Math.round(d * 3)) < 2e-3 ? Math.round(d * 3) / 3 : d,
  cell = (l: number[]): Cell =>
    l
      .map(exact)
      .map((d) => ({ d: Math.abs(d), ...(d < 0 && { rest: true }), ...(odd(d) && { trip: true }) })),
  silent = (c: Cell) => c.every((b) => b.rest);
/** The step of the ties has no figures of its own: a crotchet joined to a quaver is one that has a dot */
const TIE = 6,
  TIED: Cell = [{ d: 1, tie: true }, { d: 0.5 }, { d: 0.5 }];
export const METERS = ['2/4', '3/4', '4/4', '6/8', '9/8', '12/8'];

/**
 * How a bar is put together, by the beats it has and by those of what is new: `n` is what is new; `p`, something known; `q`, a note of a beat; `L`, one of
 * two. The first ones begin a phrase, and the second ones end it.
 */
const BARS: Record<number, Record<number, [begin: string[], end: string[]]>> = {
  1: {
    2: [
      ['nq', 'np', 'pn', 'nn'],
      ['L', 'nq'],
    ],
    3: [
      ['nqq', 'npq', 'pnq', 'nnq', 'qnp'],
      ['nL', 'qnq', 'nnq'],
    ],
    4: [
      ['nqnq', 'npnq', 'nnpq', 'pnpn', 'qnqn', 'ppnq'],
      ['nnL', 'npL', 'pnL', 'npqq'],
    ],
  },
  2: {
    2: [['n'], ['L', 'pq']],
    3: [
      ['nq', 'np', 'qn'],
      ['nq', 'qL'],
    ],
    4: [
      ['nn', 'npq', 'pqn', 'nqq'],
      ['nL', 'qpL', 'npq'],
    ],
  },
  3: {
    3: [['n'], ['ppq', 'qL', 'pqq']],
    4: [
      ['nq', 'np'],
      ['ppqq', 'pqL', 'qqL'],
    ],
  },
  4: { 4: [['n'], ['ppqq', 'qqL', 'ppL']] },
};
/** `A` comes twice, and again after its cousin; what goes wrong comes back too (core/ribbon.ts) */
const FORM = 'AABAC',
  /** Where notes are read, nobody reads twice what is already in the ear */ READ = 'ABAC';

export class Maker implements Source {
  readonly meter: [number, number];
  readonly key: number;
  readonly bpm: number;
  private readonly beat: number;
  private readonly beats: number;
  private readonly news: Cell[];
  private readonly known: Cell[];
  private readonly given: Phrase[];
  private last = -1;
  constructor(
    readonly order: Order,
    private readonly dice: Dice = Math.random,
  ) {
    const o = order,
      step = o.step ? RHYTHM[o.step - 1] : undefined,
      l = o.figures ?? step?.cells ?? RHYTHM[0].cells,
      long = (c: number[]) => c.reduce((a, d) => a + Math.abs(d), 0),
      three = !!step?.meters || (!!o.figures && l.every((c) => near(long(c) % 1.5, 0)));
    this.meter =
      (o.meter && METERS.includes(o.meter.join('/')) ? o.meter : undefined) ?? (three ? [6, 8] : [4, 4]);
    this.beat = this.meter[1] === 8 ? 1.5 : 1;
    this.beats = Math.round((this.meter[0] * 4) / this.meter[1] / this.beat);
    this.key = o.key ?? (o.notes ? keyOf(o.notes) : 0);
    this.bpm = o.bpm ?? (this.beat === 1.5 ? 46 : 60);
    const size = (c: Cell) => Math.round(sum(c) / this.beat),
      whole = (c: Cell) => near(sum(c) / this.beat, size(c)) && size(c) <= this.beats;
    this.news = (!o.figures && o.step === TIE ? [TIED] : l.map(cell)).filter(
      (c) => whole(c) && !(silent(c) && size(c) > this.beats - 1) && !!BARS[size(c)]?.[this.beats],
    );
    if (!this.news.length && !o.music) this.news = [[{ d: this.beat }]];
    const before =
      o.known ??
      (o.step
        ? RHYTHM.slice(0, o.step - 1)
            .filter((x) => !!x.meters === (this.beat === 1.5))
            .flatMap((x) => x.cells)
        : []);
    // Of what is known, what fills a beat: the newest, which are those that need it
    this.known = before
      .map(cell)
      .filter((c) => size(c) === 1 && whole(c) && !silent(c) && c.length > 1)
      .slice(-4);
    if (!this.known.length && !(o.step && o.step < 4) && !(o.notes && !o.step && !o.figures))
      this.known = [cell(this.beat === 1.5 ? [0.5, 0.5, 0.5] : [0.5, 0.5])];
    this.given = o.music ? this.told(o.music) : [];
  }
  /** Written by whoever teaches: two bars, and two more */
  private told(music: string): Phrase[] {
    const l = bars(music).map((b) => ({
      meter: this.meter,
      beat: this.beat,
      bars: [
        b.map((x): Beat => ({
          d: x.d,
          ...(x.n === null && { rest: true }),
          ...(x.trip && { trip: true }),
          ...(x.tie && { tie: true }),
        })),
      ],
      on: b.flatMap((x, i) => (typeof x.n === 'string' && !b[i - 1]?.tie ? [x.n] : [])),
    }));
    return Array.from({ length: Math.ceil(l.length / 2) }, (_, i) => l.slice(i * 2, i * 2 + 2));
  }
  private bar(shape: string, n: Cell, p: Cell): Phrase[number] {
    const b = this.beat,
      of: Record<string, Cell> = { n, p, q: [{ d: b }], L: [{ d: 2 * b }] };
    return { meter: this.meter, beat: b, bars: [[...shape].flatMap((x) => of[x])] };
  }
  /** Phrases that belong together: they have the same new thing, and the same company */
  private sentence(): Phrase[] {
    const { dice, news } = this;
    // The new things take turns
    this.last =
      news.length > 1 ? (this.last < 0 ? Math.floor(dice() * news.length) : this.last + 1) % news.length : 0;
    const n = news[this.last],
      p = this.known.length ? pick(this.known, dice) : [{ d: this.beat }],
      quiet = silent(n),
      fits = (x: string) => !quiet || (!x.startsWith('n') && !x.includes('nn')),
      [begin, end] = BARS[Math.round(sum(n) / this.beat)][this.beats].map((l) => l.filter(fits)),
      plain = 'q'.repeat(this.beats),
      one = pick(begin.length ? begin : [plain], dice),
      close = pick(end.length ? end : [plain], dice),
      others = begin.filter((x) => x !== one),
      long = { ...this.bar('q', n, p), bars: [[{ d: this.beat * this.beats }]] };
    return [
      [this.bar(one, n, p), this.bar(close, n, p)],
      // If there is no other way to put it, it is the answer that changes places
      others.length
        ? [this.bar(pick(others, dice), n, p), this.bar(close, n, p)]
        : [this.bar(close, n, p), this.bar(one, n, p)],
      [this.bar(one, n, p), long],
    ];
  }
  /** Notes for a phrase: it walks among those there are, goes often by the new ones, and comes home if it is asked to */
  private sung(x: Phrase, home: boolean): Phrase {
    const { notes } = this.order;
    if (!notes) return x;
    const pool = [...new Set(notes)].sort((a, b) => midiOf(parse(a)) - midiOf(parse(b))),
      fresh = (this.order.fresh ?? []).map((n) => pool.indexOf(n)).filter((k) => k >= 0);
    let k = pool.indexOf(notes[0]),
      since = 0;
    return x.map((r, b) => {
      let tied = false;
      const on: string[] = [];
      const count = r.bars[0].filter((s, i, l) => !s.rest && !l[i - 1]?.tie).length;
      for (const s of r.bars[0]) {
        if (!s.rest && !tied) {
          const last = home && b === x.length - 1 && on.length === count - 1,
            was = k;
          if (last) k = pool.indexOf(notes[0]);
          else if (fresh.length && (since >= 2 || this.dice() < 0.3)) k = pick(fresh, this.dice);
          else {
            const by = (this.dice() < 0.7 ? 1 : 2) * (this.dice() < 0.5 ? -1 : 1);
            k = k + by < 0 || k + by >= pool.length ? k - by : k + by;
            k = Math.max(0, Math.min(pool.length - 1, k));
          }
          // Two alike, seldom
          if (k === was && !last && pool.length > 1 && this.dice() < 0.8) k += k + 1 < pool.length ? 1 : -1;
          since = fresh.includes(k) ? 0 : since + 1;
          on.push(pool[k]);
        }
        tied = !!s.tie;
      }
      return { ...r, on };
    });
  }
  level(level: number): Planned[] {
    const plan = (of: Phrase): Planned => ({ of, level, name: null, speed: this.bpm });
    if (this.given.length)
      return this.given.flatMap((x) => (this.order.notes ? [plan(x)] : [plan(x), plan(x)]));
    const l = this.sentence().map((x, i) => this.sung(x, i === 2));
    return [...(this.order.notes ? READ : FORM)].map((x) => plan(l['ABC'.indexOf(x)]));
  }
}

/** Until it comes out: so many bars right, and each one that does not come out takes one away. There is no end, nor lives. */
export class Sure {
  got = 0;
  constructor(readonly goal: number) {}
  tell(won: 'all' | 'nearly' | 'no') {
    if (!this.done)
      this.got = Math.max(0, Math.min(this.goal, this.got + { all: 1, nearly: 0.5, no: -1 }[won]));
  }
  get done() {
    return this.got >= this.goal;
  }
}
