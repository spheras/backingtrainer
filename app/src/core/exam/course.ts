import type { Dice } from '../echo';
import { READING, RHYTHM, type Ladder } from '../ladder';
import type { Beat, Rhythm } from '../rhythm';
import { parse, signature, spell, type Name } from '../snippet';
import type { Line } from '../teachers';
import { Luck, type Grade } from './question';

/**
 * The exam of a whole course of reading and theory, for whoever knows it already and does not need its lessons (docs/design/theory.md). It is long,
 * and one has to do things and not only choose among answers: a whole score is read, another one is tapped, music is written on the stave, and what
 * is heard is written down. Each part is kept when it is passed, and may be taken on another day. Here is what is written by hand; the scores are
 * read at the stand, and the questions are those of any exam. Pure.
 */
export const PARTS = [
  'theory',
  'writing',
  'dictation',
  'reading.1',
  'reading.2',
  'rhythm.1',
  'rhythm.2',
] as const;
export type Part = (typeof PARTS)[number];
export const partId = (g: Grade, p: Part) => `course.${g}.${p}`;
/** “course.3.reading.1”, or “course.3” */
export function partIn(id: string): { grade: Grade; part?: Part } | null {
  const m = /^course\.([1-5])(?:\.(.+))?$/.exec(id),
    part = PARTS.find((p) => p === m?.[2]);
  return m && (!m[2] || part) ? { grade: +m[1] as Grade, part } : null;
}
/** The highest rung of each ladder whose matter belongs to a course, or to one before */
export function rungFor(l: Ladder, g: Grade, courseOf: (topic: string) => number | undefined): number {
  // A page of a rung has everything of those before it in it: as far as there is nothing of a later course
  const late = (l === 'rhythm' ? RHYTHM : READING).findIndex(
    (r) => (r.topic ? (courseOf(r.topic) ?? 9) : 4) > g,
  );
  return late < 0 ? (l === 'rhythm' ? RHYTHM : READING).length : Math.max(1, late);
}

/** Something that is written by hand */
export type Task =
  /** these notes, given by their names, on the stave */
  | { is: 'names'; key: number; notes: string[] }
  /** the notes that are heard; the first one is there already */
  | { is: 'heard'; key: number; notes: string[] }
  /** which notes does the signature change? They are touched */
  | { is: 'signed'; line: Line }
  /** the rhythm that is heard, with these figures */
  | { is: 'beat'; rhythm: Rhythm; cells: Beat[][] };
/** What the student has written: notes, or null where there is nothing yet; the notes touched; the cells, one after another */
export type Done = (string | null)[] | number[] | Beat[][];

const KEYS: Record<Grade, number[]> = {
    1: [0],
    2: [0, 1, -1, 2, -2],
    3: [1, -1, 2, -2, 3, -3],
    4: [2, -2, 3, -3, 4, -4],
    5: [3, -3, 4, -4, 5, -5],
  },
  /** how many notes in a dictation, and the widest leap, in steps */ EAR: Record<Grade, [number, number]> = {
    1: [4, 1],
    2: [5, 2],
    3: [6, 4],
    4: [7, 4],
    5: [8, 5],
  };
/** From C4, with its little line, to A5 */
export const LOW = 28,
  HIGH = 40;
export const placeOf = (x: Name) => x.octave * 7 + x.step;
export const nameAt = (place: number, alter: number): Name => ({
  step: place % 7,
  octave: Math.floor(place / 7),
  alter,
});

function names(g: Grade, r: Luck): Task {
  const key = g > 2 ? r.one(KEYS[g]) : 0,
    notes: string[] = [],
    room = Array.from({ length: g === 1 ? 10 : 13 }, (_, i) => (g === 1 ? 29 : LOW) + i);
  for (const place of r.mix(room).slice(0, 5)) {
    const own = signature(key, place % 7),
      // Now and then, the one that the signature does not say
      strange = g > 1 && r.dice() < 0.45,
      alter = !strange ? own : own ? 0 : r.one('FCG'.includes('CDEFGAB'[place % 7]) ? [1] : [1, -1]);
    notes.push(spell(nameAt(place, 'BE'.includes('CDEFGAB'[place % 7]) && alter > 0 ? own || -1 : alter)));
  }
  return { is: 'names', key, notes };
}
function heard(g: Grade, r: Luck): Task {
  const key = r.one(KEYS[g]),
    [many, leap] = EAR[g],
    /** the first degree of that key, near the middle of the stave */ home =
      29 + ((((key * 4) % 7) + 7 + 6) % 7),
    lo = Math.max(LOW, home - 2),
    hi = Math.min(HIGH, home + (g < 3 ? 5 : 7)),
    out = [home];
  while (out.length < many - 1) {
    const from = out[out.length - 1],
      far = r.dice() < 0.55 ? 1 : r.int(1, leap),
      to = from + (r.dice() < 0.5 ? far : -far);
    if (to >= lo && to <= hi && to !== out[out.length - 2]) out.push(to);
  }
  // It comes home, or to the fifth above it
  const last = out[out.length - 1];
  out.push(last === home ? home + (g < 3 ? 1 : 4) : home);
  return { is: 'heard', key, notes: out.map((p) => spell(nameAt(p, signature(key, p % 7)))) };
}
function signed(g: Grade, r: Luck): Task {
  const key = r.one(KEYS[g].filter((k) => k)),
    row: string[] = [];
  let p = r.int(31, 36);
  for (let i = 0; i < 12; i++) {
    row.push(spell(nameAt(p, signature(key, p % 7))));
    const d = r.int(1, 3) * (r.dice() < 0.5 ? 1 : -1);
    p = p + d > HIGH || p + d < LOW + 1 ? p - d : p + d;
  }
  const many = row.filter((n) => parse(n).alter).length;
  if (many < 3 || many > 8) return signed(g, r);
  return {
    is: 'signed',
    line: { music: [0, 4, 8].map((i) => row.slice(i, i + 4).join(' ')).join(' | '), key, meter: [4, 4] },
  };
}
const size = (c: Beat[]) => c.reduce((a, b) => a + b.d, 0),
  beats = (c: number[]): Beat[] =>
    c.map((d) => ({
      d: Math.abs(d),
      ...(d < 0 && { rest: true }),
      ...(Math.abs(((Math.abs(d) * 8) % 1) - 0.5) < 0.4 && { trip: true }),
    }));
export const same = (a: Beat[], b: Beat[]) =>
  a.length === b.length && a.every((x, i) => Math.abs(x.d - b[i].d) < 1e-6 && !x.rest === !b[i].rest);
const PALETTE = 8;
function beat(top: number, g: Grade, r: Luck): Task {
  const three = top >= 12 && r.dice() < 0.4,
    known = RHYTHM.slice(0, top).flatMap((x, i) =>
      !!x.meters === three ? x.cells.map((c) => ({ c: beats(c), late: i })) : [],
    ),
    step = three ? 1.5 : 1,
    meter: [number, number] = three
      ? [6, 8]
      : r.one([
          [2, 4],
          [3, 4],
          [4, 4],
        ]),
    all = (meter[0] * 4) / meter[1],
    /** the newer ones, more often */ fresh = known.filter((x) => x.late >= top - 5),
    bars: Beat[][] = [],
    used: Beat[][] = [];
  const note = (c: Beat[]) => c.some((x) => !x.rest);
  for (let b = 0; b < (g === 1 || meter[0] === 4 ? 2 : 3); b++) {
    const bar: Beat[] = [];
    let at = 0;
    while (at < all - 1e-6) {
      const l = (r.dice() < 0.6 ? fresh : known).filter(
          ({ c }) =>
            size(c) <= all - at + 1e-6 && (at || b || note(c)) && (size(c) <= step || size(c) <= 2 || !at),
        ),
        c = l.length ? r.one(l).c : beats([step]);
      if (!used.some((x) => same(x, c))) used.push(c);
      bar.push(...c);
      at += size(c);
    }
    bars.push(bar);
  }
  if (used.length < 2 || used.length > PALETTE) return beat(top, g, r);
  const cells = [...used];
  for (const x of r.mix(known))
    if (cells.length < PALETTE && !cells.some((y) => same(x.c, y))) cells.push(x.c);
  return {
    is: 'beat',
    rhythm: { meter, beat: step, bars },
    // From the longest to the shortest, so that nothing is told by their order
    cells: cells.sort((a, b) => size(b) - size(a) || a.length - b.length || a[0].d - b[0].d),
  };
}
/** What is asked in a part that is written by hand. `top`: the highest rung of rhythm of the course */
export function tasks(
  part: 'writing' | 'dictation',
  g: Grade,
  top: number,
  dice: Dice = Math.random,
): Task[] {
  const r = new Luck(dice);
  return part === 'writing'
    ? g === 1
      ? [names(g, r), names(g, r), names(g, r)]
      : [names(g, r), signed(g, r), names(g, r), signed(g, r)]
    : [heard(g, r), beat(top, g, r), heard(g, r), beat(top, g, r), heard(g, r), beat(top, g, r)];
}

/** How many there is room for in the bars of a rhythm, in quarters, after these cells */
export function roomIn(x: Rhythm, l: Beat[][]): number {
  const bar = (x.meter[0] * 4) / x.meter[1],
    at = l.reduce((a, c) => a + size(c), 0);
  return at > bar * x.bars.length - 1e-6 ? 0 : bar - ((at + 1e-6) % bar);
}
export const fits = (x: Rhythm, l: Beat[][], c: Beat[]) => size(c) <= roomIn(x, l) + 1e-5;
/** What has been written, in its bars */
export function written(x: Rhythm, l: Beat[][]): Rhythm {
  const bar = (x.meter[0] * 4) / x.meter[1],
    bars: Beat[][] = [[]];
  let at = 0;
  for (const c of l.flat()) {
    if (at > bar - 1e-6) {
      bars.push([]);
      at = 0;
    }
    bars[bars.length - 1].push(c);
    at += c.d;
  }
  return { ...x, bars };
}
/** Whether everything has something written */
export const full = (x: Task, l: Done): boolean =>
  x.is === 'beat'
    ? !roomIn(x.rhythm, l as Beat[][])
    : x.is === 'signed'
      ? l.length > 0
      : l.length >= x.notes.length && l.every((n) => n !== null);

export interface Mark {
  ok: number;
  of: number;
  /** each thing that was asked: in a rhythm, each figure; in a line, each of its notes */ each: boolean[];
}
export function mark(x: Task, l: Done): Mark {
  if (x.is === 'signed') {
    const got = new Set(l as number[]),
      each = x.line.music
        .replace(/\|/g, ' ')
        .split(/\s+/)
        .map((n, i) => !!parse(n).alter === got.has(i)),
      want = each.filter((_, i) => parse(x.line.music.replace(/\|/g, ' ').split(/\s+/)[i]).alter).length,
      wrong = each.filter((y) => !y).length;
    return { ok: Math.max(0, want - wrong), of: want, each };
  }
  if (x.is === 'beat') {
    const put = new Map<string, true>();
    let at = 0;
    const key = (q: number, b: Beat) => `${q.toFixed(3)} ${b.d.toFixed(3)} ${!!b.rest}`;
    for (const b of (l as Beat[][]).flat()) {
      put.set(key(at, b), true);
      at += b.d;
    }
    at = 0;
    const each = x.rhythm.bars.flat().map((b) => {
      const is = put.has(key(at, b));
      at += b.d;
      return is;
    });
    return { ok: each.filter(Boolean).length, of: each.length, each };
  }
  const each = x.notes.map((n, i) => {
    const y = l[i] as string | null | undefined;
    if (!y) return false;
    const [a, b] = [parse(n), parse(y)];
    // By its name, any of its places is right
    return a.step === b.step && a.alter === b.alter && (x.is === 'names' || a.octave === b.octave);
  });
  // The first note of a dictation was given
  const asked = x.is === 'heard' ? each.slice(1) : each;
  return { ok: asked.filter(Boolean).length, of: asked.length, each };
}
