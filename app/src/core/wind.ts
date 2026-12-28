import type { Dice } from './echo';
import type { Bar, PieceCard } from './types';

/**
 * “The score in the wind” (screens/Wind.vue): a real work sounds and never stops, its page lies on the floor in pieces, and the one that is
 * sounding has to be found. Here is how a page is torn, which pieces sound the same, which ones lie on the floor, and what a touch is worth.
 * Pure: seconds are those of the recording. See docs/design/games.md.
 */
export interface Way {
  id: 'breeze' | 'wind' | 'gale' | 'storm';
  name: string;
  says: string;
  /** pieces on the floor at once */ floor: number;
  /** bars in a piece, unless they last less than `secs`: then, some more */ bars: 1 | 2;
  secs: number;
  /** the others on the floor: as different as can be from the one that sounds, whichever, or as alike */ others:
    'far' | 'any' | 'near';
  /** how many of them, at the most, are from another work */ strangers: number;
  /** how much of the next piece goes by before the wind takes this one */ grace: number;
  /** the one that is looked for ends up stirring */ helps: boolean;
}
/** With `t`. Each one adds one thing to the one before. */
export const WAYS: Way[] = [
  {
    id: 'breeze',
    name: 'Breeze',
    says: 'Three pieces on the floor, very different from each other',
    floor: 3,
    bars: 2,
    secs: 5,
    others: 'far',
    strangers: 0,
    grace: 0.8,
    helps: true,
  },
  {
    id: 'wind',
    name: 'Wind',
    says: 'Four pieces, and some of them look alike',
    floor: 4,
    bars: 2,
    secs: 4,
    others: 'any',
    strangers: 0,
    grace: 0.6,
    helps: false,
  },
  {
    id: 'gale',
    name: 'Gale',
    says: 'Five pieces, and some have blown in from another work',
    floor: 5,
    bars: 2,
    secs: 4,
    others: 'near',
    strangers: 2,
    grace: 0.5,
    helps: false,
  },
  {
    id: 'storm',
    name: 'Storm',
    says: 'The page is torn smaller, bar by bar if the music is slow',
    floor: 5,
    bars: 1,
    secs: 2.4,
    others: 'near',
    strangers: 1,
    grace: 0.6,
    helps: false,
  },
];

/** A piece of the page. `tune` is what is heard in it: when each note begins, in quarters from its first bar line, and its pitch. */
export interface Scrap {
  i: number;
  /** the first bar and the last one */ from: number;
  to: number;
  q: number;
  end: number;
  at: number;
  until: number;
  tune: [q: number, midi: number][];
  /** nothing to be recognised by: it is on the page from the beginning */ given: boolean;
}
type Solo = readonly (readonly [q: number, d: number, midi: number, v?: number])[];
/** With fewer notes than these, a piece could be any other */
const ENOUGH = 3,
  SIZES = [1, 2, 3, 4, 6, 8],
  /** a piece may last this much less than what is asked for, if that keeps a phrase whole */ SLACK = 0.9,
  /** more notes than these are too many to be read in passing */ MANY = 12;
const middle = (l: number[]) => [...l].sort((a, b) => a - b)[l.length >> 1] ?? 0;

/** The page, torn: so many bars in each piece as it takes for them to last what they should. What is left over goes with its neighbour. */
export function tear(
  bars: Pick<Bar, 'q' | 'end'>[],
  solo: Solo,
  sec: (q: number) => number,
  way: { bars: number; secs: number },
): Scrap[] {
  const lasts = (b: Pick<Bar, 'q' | 'end'>) => sec(b.end) - sec(b.q),
    bar = middle(bars.map(lasts)),
    // The notes before the first whole bar go with it
    pick = bars.length > 1 && lasts(bars[0]) < lasts(bars[1]) * 0.9 ? 1 : 0,
    heard = bars.map((b) => solo.filter((n) => n[1] > 0 && n[0] >= b.q - 1e-3 && n[0] < b.end - 1e-3).length),
    /** whether nearly every piece of so many bars has something to be recognised by, leaving out those in which nothing sounds */
    tells = (n: number) => {
      const l: number[] = [];
      for (let i = pick; i < bars.length; i += n) l.push(heard.slice(i, i + n).reduce((a, x) => a + x, 0));
      const some = l.filter(Boolean);
      return some.filter((x) => x >= ENOUGH).length >= some.length * 0.8;
    },
    enough =
      SIZES.find((n) => n >= way.bars && n * bar >= way.secs * SLACK && tells(n)) ?? SIZES[SIZES.length - 1],
    // Music goes by fours: three bars cut its phrases, and are taken only when four have too much to read
    size = enough === 3 && (solo.length / bars.length) * 4 <= MANY ? 4 : enough,
    cuts = [0];
  for (let i = pick + size; i < bars.length; i += size)
    if (sec(bars[bars.length - 1].end) - sec(bars[i].q) >= (size * bar) / 2) cuts.push(i);
  return cuts.map((from, i) => {
    const to = (cuts[i + 1] ?? bars.length) - 1,
      q = bars[from].q,
      end = bars[to].end,
      tune = solo
        .filter((n) => n[1] > 0 && n[0] >= q - 1e-3 && n[0] < end - 1e-3)
        .map((n): [number, number] => [n[0] - q, n[2]]);
    return { i, from, to, q, end, at: sec(q), until: sec(end), tune, given: tune.length < ENOUGH };
  });
}

/** Whether nobody could tell them apart by ear: the same notes at the same moments. How long each one is held is not asked of anybody. */
export const same = (a: Scrap, b: Scrap) =>
  a === b ||
  (a.tune.length === b.tune.length &&
    a.tune.every(([q, m], i) => m === b.tune[i][1] && Math.abs(q - b.tune[i][0]) < 0.05));

/** From 0 to 1, how alike two pieces look: half of it their rhythm, and the other half where their notes are */
export function likeness(a: Scrap, b: Scrap): number {
  if (!a.tune.length || !b.tune.length) return 0;
  const both = a.tune.filter(([q]) => b.tune.some(([p]) => Math.abs(p - q) < 0.05)).length,
    rhythm = both / (a.tune.length + b.tune.length - both),
    pitch = (s: Scrap, q: number) => (s.tune.findLast((n) => n[0] <= q + 1e-3) ?? s.tune[0])[1],
    end = Math.min(a.end - a.q, b.end - b.q);
  let near = 0,
    n = 0;
  for (let q = 0; q < end; q += 0.5, n++) near += Math.exp(-Math.abs(pitch(a, q) - pitch(b, q)) / 2.5);
  return (rhythm + (n ? near / n : 0)) / 2;
}

/** A finger that goes a hair before the bar line is right */
const EARLY = 0.4,
  /** and after the last note there is this time for its piece */ LAST = 2.5;
export type Is = 'coming' | 'given' | 'glued' | 'lost';
export type Touch =
  | {
      is: 'glued';
      /** which place of the page */ at: number;
      /** while the first half of it sounded */ soon: boolean;
    }
  /** `stranger`: it is not even of this work */
  | { is: 'wrong'; stranger: boolean }
  /** the one that sounds is already in its place: there is nothing to be right or wrong about */
  | { is: 'waiting' };
/** One time through the work */
export class Round {
  readonly is: Is[];
  /** touches that were of another piece */ wrong = 0;
  private run = 0;
  /** pieces found one after another without a mistake */ longest = 0;
  /** `gaps`: only these are asked for; the others are in their place */
  constructor(
    readonly scraps: Scrap[],
    readonly way: Pick<Way, 'grace'>,
    gaps?: number[],
  ) {
    this.is = scraps.map((s) => (s.given || (gaps && !gaps.includes(s.i)) ? 'given' : 'coming'));
  }
  /** Which piece sounds; before the first one, −1 */
  sounding(at: number): number {
    let k = -1;
    while (k + 1 < this.scraps.length && this.scraps[k + 1].at <= at) k++;
    return k;
  }
  /** Until when a piece can be found */
  limit(i: number): number {
    const next = this.scraps[i + 1];
    return next ? next.at + (next.until - next.at) * this.way.grace : this.scraps[i].until + LAST;
  }
  /** The places that wait for their piece at a moment of the recording: the one before, if it still can be, goes first */
  open(at: number): number[] {
    const k = this.sounding(at);
    return [k - 1, k, k + 1].filter(
      (i) => this.is[i] === 'coming' && at >= this.scraps[i].at - EARLY && at < this.limit(i),
    );
  }
  touch(x: Scrap, at: number): Touch {
    const open = this.open(at),
      i = open.find((i) => same(x, this.scraps[i]));
    if (i !== undefined) {
      const s = this.scraps[i];
      this.is[i] = 'glued';
      this.longest = Math.max(this.longest, ++this.run);
      return { is: 'glued', at: i, soon: at < (s.at + s.until) / 2 };
    }
    if (!open.length) return { is: 'waiting' };
    this.wrong++;
    this.run = 0;
    return { is: 'wrong', stranger: this.scraps[x.i] !== x };
  }
  /** Time goes by. -> the pieces that the wind takes */
  pass(at: number): number[] {
    const l = this.scraps.filter((s) => this.is[s.i] === 'coming' && at >= this.limit(s.i)).map((s) => s.i);
    for (const i of l) this.is[i] = 'lost';
    if (l.length) this.run = 0;
    return l;
  }
  /** Puts a piece in its place, as an example */
  give(i: number) {
    this.is[i] = 'given';
  }
  get asked() {
    return this.is.filter((x) => x !== 'given').length;
  }
  get glued() {
    return this.is.filter((x) => x === 'glued').length;
  }
  get gaps() {
    return this.is.flatMap((x, i) => (x === 'lost' || x === 'coming' ? i : []));
  }
  /** What the stars are given for: touching everything until something flies is not finding it */
  get share() {
    return this.asked ? Math.max(0, this.glued - this.wrong / 3) / this.asked : 1;
  }
}

/** Which pieces lie on the floor. Those of the next two places are always among them; the others are there to look at. */
export class Floor {
  readonly on = new Set<Scrap>();
  constructor(
    readonly round: Round,
    readonly way: Pick<Way, 'floor' | 'others' | 'strangers'>,
    /** pieces of another work */ readonly strangers: Scrap[] = [],
    private dice: Dice = Math.random,
  ) {}
  private get next() {
    return this.round.scraps.filter((s) => this.round.is[s.i] === 'coming');
  }
  private foreign = (s: Scrap) => this.round.scraps[s.i] !== s;
  /** -> those that come, and those that leave to make room for them */
  fill(): { come: Scrap[]; go: Scrap[] } {
    const coming = this.next,
      two = coming.slice(0, 2),
      come: Scrap[] = [],
      go: Scrap[] = [];
    if (!two.length) {
      go.push(...this.on);
      this.on.clear();
      return { come, go };
    }
    const put = (s: Scrap) => {
      this.on.add(s);
      come.push(s);
    };
    for (const s of two)
      if (!this.on.has(s)) {
        if (this.on.size >= this.way.floor) {
          const spare = [...this.on].filter((x) => !two.includes(x)),
            x = spare.find(this.foreign) ?? spare[spare.length - 1];
          this.on.delete(x);
          go.push(x);
        }
        put(s);
      }
    while (this.on.size < this.way.floor) {
      const here = [...this.on],
        fits = (s: Scrap) => !this.on.has(s) && !go.includes(s) && !here.some((x) => same(x, s)),
        own = coming.slice(2).filter(fits),
        // One from outside now and then, and in every way when there are no more of our own: the last piece would be found without listening
        foreign =
          !own.length || here.filter(this.foreign).length < this.way.strangers
            ? this.strangers.filter(fits)
            : [],
        from = foreign.length && (!own.length || this.dice() < 0.4) ? foreign : own;
      if (!from.length) break;
      put(this.pick(from, two[0], here));
    }
    return { come, go };
  }
  take(s: Scrap) {
    this.on.delete(s);
  }
  /** `like`: the one that is going to be asked for; `here`: all of those that are on the floor */
  private pick(l: Scrap[], like: Scrap, here: Scrap[]): Scrap {
    const way = this.way.others;
    if (way === 'any') return l[Math.min(l.length - 1, Math.floor(this.dice() * l.length))];
    const by = l
      .map((s) => ({
        s,
        v: way === 'far' ? Math.max(...here.map((x) => likeness(s, x))) : -likeness(s, like),
      }))
      .sort((a, b) => a.v - b.v);
    return by[Math.floor(this.dice() * Math.min(3, by.length))].s;
  }
}

/** How far another work could pass for this one: its key, its beat and how hard it is */
export const akin = (a: PieceCard, b: PieceCard) =>
  (a.keyName === b.keyName ? 2 : 0) +
  (a.beat === b.beat ? 2 : 0) -
  Math.abs(a.level - b.level) / 2 -
  Math.abs(a.range[1] - b.range[1]) / 6;

/** Of the pieces of another work, those that could be of this one, and none that sounds like one of it */
export function passing(others: Scrap[], own: Scrap[], most = 10): Scrap[] {
  const long = middle(own.map((s) => s.end - s.q));
  return (
    others
      // One twice as long would be seen to be a stranger without reading a note
      .filter((s) => {
        const r = (s.end - s.q) / long;
        return !s.given && r > 0.7 && r < 1.4 && !own.some((x) => same(x, s));
      })
      .map((s) => ({ s, v: Math.max(...own.map((x) => likeness(s, x))) }))
      .sort((a, b) => b.v - a.v)
      .slice(0, most)
      .map((x) => x.s)
  );
}

/** The stretches that are played to try the gaps again: each row of them, with the piece before, to get into the music, and the one after, to finish looking */
export function stretches(gaps: number[], many: number): [from: number, to: number][] {
  const out: [number, number][] = [];
  for (const g of gaps) {
    const last = out[out.length - 1],
      to = Math.min(many - 1, g + 1);
    if (last && g - 1 <= last[1] + 1) last[1] = to;
    else out.push([Math.max(0, g - 1), to]);
  }
  return out;
}
