import type { Dice } from './echo';
import { bars } from './exam';
import { ANY, COMPOUND, inBeat, reachOf, SIGNED, signedOf, THREES, tidy, TIES } from './figures';
import { signature, spell, LETTERS, midiOf, parse } from './snippet';
import type { Line } from './teachers';

/**
 * The training of reading and of rhythm (docs/design/training.md): two ladders that are climbed in months and not in an afternoon. Each rung brings
 * one new thing, and is left when enough whole pages of it have come out, on several days. What is read are whole scores: works of the
 * catalogue, and studies written here for the new thing (core/studies.ts). Pure.
 */
export type Ladder = 'rhythm' | 'reading';
export const LADDERS: Ladder[] = ['rhythm', 'reading'];
/** What goes in a beat, or in more than one, in quarters; a rest is negative */
type Cell = number[];
export interface Rung {
  /* With `t` */ title: string;
  /** the topic of the class where it is explained (academy/course.json) */ topic?: string;
}
export interface Beats extends Rung {
  /** the new patterns, and what is said on them */ cells: Cell[];
  words: string[][];
  meters?: [number, number][];
}
export interface Notes extends Rung {
  /** the lowest and the highest note */ lo: string;
  hi: string;
  /** signatures, one for each page */ keys?: number[];
  /** the ones that are new in it, to look at them before beginning */ fresh: string;
  /** some have a sign of their own */ signs?: boolean;
}
const T = 1 / 3,
  TT = 2 / 3,
  EIGHT: [number, number][] = [[6, 8]];
export const RHYTHM: Beats[] = [
  { title: 'Crotchets and minims', topic: 'bars-and-meters', cells: [[1], [2]], words: [['ta'], ['ta-a']] },
  {
    title: 'The long ones, of three beats and of four',
    topic: 'bars-of-four',
    cells: [[3], [4]],
    words: [['ta-a-a'], ['ta-a-a-a']],
  },
  { title: 'The rests', topic: 'bars-and-meters', cells: [[-1], [-2]], words: [[], []] },
  { title: 'Quavers, in pairs', topic: 'long-and-short', cells: [[0.5, 0.5]], words: [['ti', 'ti']] },
  {
    title: 'Dotted crotchet and quaver',
    topic: 'dotted-crotchet',
    cells: [[1.5, 0.5]],
    words: [['ta-a', 'ti']],
  },
  { title: 'Ties', topic: 'dot-and-tie', cells: [], words: [] },
  {
    title: 'Four semiquavers',
    topic: 'semiquavers',
    cells: [[0.25, 0.25, 0.25, 0.25]],
    words: [['ti', 'ka', 'ti', 'ka']],
  },
  {
    title: 'Quaver and two semiquavers, and the other way round',
    topic: 'semiquaver-cells',
    cells: [
      [0.5, 0.25, 0.25],
      [0.25, 0.25, 0.5],
    ],
    words: [
      ['ti', 'ti', 'ka'],
      ['ti', 'ka', 'ti'],
    ],
  },
  {
    title: 'Dotted quaver and semiquaver',
    topic: 'dotted-quavers',
    cells: [[0.75, 0.25]],
    words: [['ti-i', 'ka']],
  },
  {
    title: 'The quaver rest: off the beat',
    topic: 'syncopation',
    cells: [
      [-0.5, 0.5],
      [0.5, -0.5],
    ],
    words: [['ti'], ['ti']],
  },
  { title: 'Syncopation', topic: 'syncopation', cells: [[0.5, 1, 0.5]], words: [['ti', 'ta', 'ti']] },
  {
    title: 'Beats of three quavers: 6/8',
    topic: 'compound-time',
    cells: [[1.5], [0.5, 0.5, 0.5], [1, 0.5], [3]],
    words: [['ta-a-a'], ['ti', 'ti', 'ti'], ['ta', 'ti'], ['ta-a-a-a-a-a']],
    meters: EIGHT,
  },
  {
    title: 'Semiquavers in 6/8',
    topic: 'more-compound',
    cells: [
      [0.75, 0.25, 0.5],
      [0.5, 0.25, 0.25, 0.5],
      [0.25, 0.25, 0.25, 0.25, 0.25, 0.25],
    ],
    words: [
      ['ti-i', 'ka', 'ti'],
      ['ti', 'ti', 'ka', 'ti'],
      ['ti', 'ka', 'ti', 'ka', 'ti', 'ka'],
    ],
    meters: EIGHT,
  },
  { title: 'Triplets', topic: 'triplets', cells: [[T, T, T]], words: [['tri', 'o', 'la']] },
  {
    title: 'Everything together',
    topic: 'semiquaver-rests',
    cells: [
      [0.25, 0.5, 0.25],
      [0.25, 0.75],
      [TT, T],
      [-0.25, 0.25, 0.25, 0.25],
    ],
    words: [
      ['ti', 'ti', 'ka'],
      ['ti', 'ri-i'],
      ['ta', 'ti'],
      ['ka', 'ti', 'ka'],
    ],
  },
];
export const READING: Notes[] = [
  { title: 'Three notes: G, A and B', topic: 'the-stave', lo: 'G4', hi: 'B4', fresh: 'G4 A4 B4' },
  { title: 'Up to D', topic: 'up-to-d', lo: 'G4', hi: 'D5', fresh: 'C5 D5' },
  { title: 'Down to E', topic: 'down-to-c', lo: 'E4', hi: 'D5', fresh: 'F4 E4' },
  { title: 'The whole stave', topic: 'whole-stave', lo: 'D4', hi: 'G5', fresh: 'D4 E5 F5 G5' },
  { title: 'Ledger lines', topic: 'ledger-lines', lo: 'C4', hi: 'A5', fresh: 'C4 A5' },
  {
    title: 'Sharps and flats on the way',
    topic: 'sharps-and-flats',
    lo: 'D4',
    hi: 'G5',
    fresh: 'F4 F#4 B4 Bb4',
    signs: true,
  },
  { title: 'One sharp', topic: 'key-signature', lo: 'D4', hi: 'G5', keys: [1], fresh: 'F#4 F#5' },
  { title: 'One flat', topic: 'key-signature', lo: 'D4', hi: 'G5', keys: [-1], fresh: 'Bb4' },
  { title: 'Two signs', topic: 'signatures', lo: 'D4', hi: 'A5', keys: [2, -2], fresh: 'F#4 C#5 F#5' },
  { title: 'Up to high C', topic: 'ledger-lines', lo: 'C4', hi: 'C6', fresh: 'A5 B5 C6' },
  { title: 'Three signs', topic: 'three-signs', lo: 'C4', hi: 'B5', keys: [3, -3], fresh: 'F#4 G#4 C#5' },
  { title: 'Far above the stave', topic: 'octave-higher', lo: 'C4', hi: 'G6', fresh: 'D6 E6 F6 G6' },
  {
    title: 'Four signs or more',
    topic: 'circle-of-fifths',
    lo: 'C4',
    hi: 'F6',
    keys: [4, -4, 5, -5],
    fresh: 'D#5',
  },
];
export const rungs = (l: Ladder): Rung[] => (l === 'rhythm' ? RHYTHM : READING);

/* ── What a page asks for ── */
const near = (a: number, b: number) => Math.abs(a - b) < 1e-6;
/** The rung where all of its rhythm is known */
export function rhythmOf(l: Line): number {
  const [n, u] = l.meter ?? [4, 4],
    three = u === 8 && n % 3 === 0;
  if (!three && u !== 4) return ANY;
  const beat = three ? 1.5 : 1;
  let most = three ? COMPOUND : 1;
  for (const b of bars(l.music)) {
    const groups = new Map<number, { from: number; l: number[] }>();
    let at = 0;
    for (const x of b) {
      const k = Math.floor(at / beat + 1e-6),
        g = groups.get(k) ?? { from: at - k * beat, l: [] };
      g.l.push(x.n === null ? -x.d : x.d);
      groups.set(k, g);
      if (x.tie) most = Math.max(most, TIES);
      if (x.trip) most = Math.max(most, THREES);
      at += x.d;
    }
    if (b.some((x) => x.trip)) {
      if ([...groups.values()].some((g) => g.l.some((d) => [0.375, 0.125].some((y) => near(Math.abs(d), y)))))
        return ANY;
      continue;
    }
    for (const g of groups.values()) most = Math.max(most, inBeat(g.from, g.l, three));
  }
  return most;
}
/** The rung where all of its notes are known, with the signature that it needs; null, if it is out of reach */
export function readingOf(l: Line): { rung: number; key: number } | null {
  const names = bars(l.music)
      .flat()
      .flatMap((x) => (typeof x.n === 'string' ? [parse(x.n)] : [])),
    key = l.key ?? 0,
    midi = names.map(midiOf),
    [lo, hi] = [Math.min(...midi), Math.max(...midi)],
    reach = reachOf(lo, hi);
  if (!reach || names.some((x) => Math.abs(x.alter) > 1)) return null;
  // A signature that changes none of its notes is not there yet for whoever has not learnt what it is
  const used = names.some((x) => signature(key, x.step)),
    foreign = names.some((x) => x.alter !== signature(key, x.step)),
    of = used ? signedOf(key) : 0;
  return { rung: Math.max(reach, foreign ? SIGNED : 0, of), key: used ? key : 0 };
}

/* ── Written here ── */
const pick = <X>(l: X[], dice: Dice) => l[Math.min(l.length - 1, Math.floor(dice() * l.length))],
  size = (c: Cell) => c.reduce((a, b) => a + Math.abs(b), 0),
  /** a third part is written as what it looks like: “0.5t” */ long = (d: number) => {
    const x = Math.abs(d);
    return near((x * 8) % 1, 0) || near((x * 8) % 1, 1) ? (x === 1 ? '' : `:${x}`) : `:${tidy(x * 1.5)}t`;
  };
/** A page with the new pattern in at least one beat of every two bars, among those that are known */
function beats(rung: number, dice: Dice, many = 8): Line {
  const r = RHYTHM[rung - 1],
    three = !!r.meters,
    meter = pick(
      r.meters ??
        ((rung === 2
          ? [
              [3, 4],
              [4, 4],
            ]
          : [
              [2, 4],
              [3, 4],
              [4, 4],
            ]) as [number, number][]),
      dice,
    ),
    all = (meter[0] * 4) / meter[1],
    beat = three ? 1.5 : 1,
    old = RHYTHM.slice(0, rung - 1)
      .filter((x) => !!x.meters === three)
      .flatMap((x) => x.cells),
    // In a page of semiquavers, long notes are where one breathes, and no more
    known = old.filter((c) => size(c) <= 2 || rung < 4),
    out: Cell[][] = [];
  const fits = (l: Cell[], at: number) =>
    l.filter((c) => {
      const s = size(c);
      // Two beats of silence in a bar of three are two rests
      if (meter[0] === 3 && c.length === 1 && c[0] === -2) return false;
      return (
        at + s <= all + 1e-6 &&
        (s <= beat || (meter[0] === 3 ? at === 0 || s <= 2 : near((at / beat) % 2, 0)))
      );
    });
  const rest = (c?: Cell) => !!c && c.every((d) => d < 0),
    /** old things, less of what stops the music: silences and long notes */ usual = (
      l: Cell[],
      before?: Cell,
    ) => {
      const some = l.filter(
        (c) =>
          !(rest(c) && (rest(before) || size(c) > beat || dice() < 0.6)) &&
          !(size(c) > beat && rung > 4 && dice() < 0.6) &&
          !(c.length === 1 && c[0] === beat && rung > 3 && dice() < 0.3),
      );
      return some.length ? some : [[beat]];
    };
  let tries = 0;
  for (let b = 0; b < many;) {
    const bar: Cell[] = [];
    let at = 0,
      news = false;
    while (at < all - 1e-6) {
      const must = b % 2 === 0 && !news,
        // A silence comes after something
        fresh = fits(r.cells, at).filter((c) => !rest(c) || (at > 0 && !rest(bar[bar.length - 1]))),
        l = fresh.length && (must || dice() < 0.4) ? fresh : usual(fits(known, at), bar[bar.length - 1]),
        c = pick(l, dice);
      if (fresh.includes(c)) news = true;
      bar.push(c);
      at += size(c);
    }
    // Never three bars alike, nor two if there is anything else to say
    const same = (x?: Cell[]) => !!x && String(x) === String(bar);
    if (same(out[b - 1]) && (same(out[b - 2]) || dice() < 0.8) && rung !== 2 && tries++ < 60) continue;
    out.push(bar);
    b++;
  }
  // It ends as music does
  out[many - 1] = three ? [[3]] : [all === 3 ? [3] : all === 2 ? [2] : [4]];
  if (rung === 1) out[many - 1] = all === 3 ? [[2], [1]] : all === 2 ? [[2]] : [[2], [2]];
  const text = out.map((b) => b.flat().map((d) => (d < 0 ? 'r' : 'B4') + long(d)));
  if (rung === 6)
    text.forEach((b, i) => {
      const next = text[i + 1]?.[0],
        last = b[b.length - 1];
      if (i % 2 === 0 && next?.startsWith('B4') && last.startsWith('B4'))
        b[b.length - 1] = `${last}${last.includes(':') ? '' : ':1'}~`;
    });
  return { music: text.map((b) => b.join(' ')).join(' | '), meter };
}
/** A melody that walks and leaps where it can, and goes often by what is new */
function notes(rung: number, dice: Dice, many = 8): Line {
  const r = READING[rung - 1],
    row = (n: string) => {
      const x = parse(n);
      return x.octave * 7 + x.step;
    },
    [lo, hi] = [row(r.lo), row(r.hi)],
    key = r.keys ? pick(r.keys, dice) : 0,
    fresh = r.fresh.split(' ').map(row),
    out: string[] = [];
  let k = Math.round((lo + hi) / 2);
  for (let i = 0; i < many * 4 - 1; i++) {
    const before = k;
    if (i % 5 === 3) k = pick(fresh, dice);
    else {
      const d =
        (dice() < 0.55 ? 1 : 2 + Math.floor(dice() * Math.min(3, hi - lo - 1))) * (dice() < 0.5 ? 1 : -1);
      k = k + d > hi || k + d < lo ? k - d : k + d;
      k = Math.max(lo, Math.min(hi, k));
    }
    if (k === before) k += k < hi ? 1 : -1;
    const step = ((k % 7) + 7) % 7,
      octave = Math.floor(k / 7),
      sign =
        r.signs && dice() < 0.3
          ? 'FCG'.includes(LETTERS[step])
            ? 1
            : 'BEA'.includes(LETTERS[step])
              ? -1
              : 0
          : 0;
    out.push(spell({ step, octave, alter: signature(key, step) || sign }));
  }
  const text: string[] = [];
  for (let b = 0; b < many; b++) {
    // Every four bars one breathes
    const l = out.slice(b * 4, b * 4 + (b % 4 === 3 ? 3 : 4));
    if (l.length < 4) l[2] += ':2';
    text.push(l.join(' '));
  }
  return { music: text.join(' | '), meter: [4, 4], key };
}
/** `many`: bars */
export const written = (l: Ladder, rung: number, dice: Dice = Math.random, many = 8): Line =>
  l === 'rhythm' ? beats(rung, dice, many) : notes(rung, dice, many);
/* ── How one climbs ── */
export interface Climb {
  /** the rung, from 1 */ at: number;
  /** whole pages of it that came out */ clean: number;
  /** on how many days, and the last of them */ days: number;
  won?: number;
  /** the last day (dayNo), and the pages of that day, right or not */ last?: number;
  today?: number;
  /** beats a minute, on the drum */ pulse?: number;
  /** the most notes read in a minute */ pace?: number;
}
export const NEED = { clean: 8, days: 3 },
  FIRST: Climb = { at: 1, clean: 0, days: 0 },
  PULSE = 60,
  /** notes a minute, below which a page has been spelt and not read */ PACE = 25;
/** How a page went */
export interface Outcome {
  ok: number;
  of: number;
  /** taps where there was nothing */ extra?: number;
  /** notes that were tapped, but too soon, and too late */ rushed?: number;
  dragged?: number;
  /** notes a minute */ pace?: number;
}
export const right = (o: Outcome, share = 0.9) => o.ok / o.of >= share && (o.extra ?? 0) <= o.of * 0.1;
export const cleanly = (l: Ladder, o: Outcome) => right(o) && (l === 'rhythm' || (o.pace ?? PACE) >= PACE);
/** After a page. `leap`: it was the test to go up at once, for whoever knows it already */
export function after(l: Ladder, c: Climb, o: Outcome, day: number, leap = false): Climb & { up?: boolean } {
  const good = cleanly(l, o),
    top = c.at >= rungs(l).length,
    fresh = c.last !== day,
    out: Climb = {
      ...c,
      last: day,
      today: (fresh ? 0 : (c.today ?? 0)) + 1,
      ...(l === 'rhythm'
        ? { pulse: Math.max(48, Math.min(96, (c.pulse ?? PULSE) + (good ? 3 : -4))) }
        : good && o.pace && { pace: Math.max(c.pace ?? 0, Math.round(o.pace)) }),
    };
  if (!good || (leap && !right(o, 0.95))) return out;
  out.clean++;
  // A day counts when something came out in it
  if (c.won !== day) out.days++;
  out.won = day;
  if (!top && (leap || (out.clean >= NEED.clean && out.days >= NEED.days)))
    return {
      ...out,
      at: c.at + 1,
      clean: 0,
      days: 0,
      won: undefined,
      // Something new begins slower
      ...(l === 'rhythm' && { pulse: Math.max(48, out.pulse! - 12) }),
      up: true,
    };
  return out;
}
/** Two copies of the same student: the one that is higher */
export const higher = (a?: Climb, b?: Climb): Climb | undefined =>
  !a || !b ? (a ?? b) : b.at > a.at || (b.at === a.at && b.clean > a.clean) ? b : a;
