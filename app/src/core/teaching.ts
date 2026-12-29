import type { States } from './lesson';
import { midiOf, parse, signature } from './snippet';
import type { Unit } from './teachers';
import { filledIn, keyOf, WANTED, type Has, type Wanted } from './workshop';

/**
 * How a teacher teaches, with the mechanisms of the academy: which strands a class is made of (the breath, the sound, the fingers, reading…), which
 * of them each class of the week has, and with which exercises each unit works on them. Some are fixed, a scale or a page, and others are made on
 * the day, out of the notes that have just been learnt or of the bar that resists (core/workshop.ts). It is all data of the teacher: what the
 * strands are called, how many there are and what is in them is theirs; how it is shared out, chosen and remembered is here. Pure.
 * See docs/design/teaching.md.
 */
export interface Strand {
  id: string;
  title: string;
  /** what it is for, in a sentence: it is said before beginning */ why: string;
  /** how much of the class it takes, as `share` in the rules; a scale is 1.4 */ share?: number;
  /** from how many minutes on there is room for it */ room?: number;
}
export interface Plan {
  /** in the order in which they come in a class, before the study and the work */ strands: Strand[];
  /** the strands of the first class of the week, of the second…; without it, all of them in every class */ week?: string[][];
}
/** What a unit says of it */
export type Practice = Record<string, string[]>;

/** The strands of a class: `nth` of the week, from 1. A unit may have a week of its own. */
export function strandsOn(plan: Plan, unit: Pick<Unit, 'week'>, nth: number): Strand[] {
  const w = unit.week ?? plan.week,
    ids = w?.length ? w[(Math.max(1, nth) - 1) % w.length] : null;
  return plan.strands.filter((s) => !ids || ids.includes(s.id));
}
/** With what a strand is worked on in this unit; if it says nothing, as in the last one that did: what is worked on every day is not said every time */
export function drawer(course: Unit[], unit: Unit, strand: string): string[] {
  for (let i = course.indexOf(unit); i >= 0; i--) {
    const l = course[i].practice?.[strand];
    if (l) return l;
  }
  return [];
}
/** How a black key is usually written */
const NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B'];
export const written = (midi: number) => NAMES[midi % 12] + (Math.floor(midi / 12) - 1);
const high = (n: string) => midiOf(parse(n));
/** For a tune no more notes than these */
const ENOUGH = 8;
/** What there is to make exercises with in a unit. `taught`: the notes of each unit up to this one, as they are written; `hard`: those of the place that
 *  resists, one after another. `day`: one day round what is new, and the next one in the middle of all that is known; otherwise whoever is learning
 *  the highest notes would read and hold nothing else for months. */
export function hasIn(taught: number[][], hard: string[] = [], day = 0): Has {
  const all = [...new Set(taught.flat())].sort((a, b) => a - b).map(written),
    last = [...taught].reverse().find((l) => l.length) ?? [],
    fresh = [...new Set(last)].sort((a, b) => a - b).map(written);
  // One note alone, or two far apart: with those beside it
  const news = fresh.length > 1 ? fresh : fresh.flatMap((n) => [n, ...beside(all, n)]);
  // Round what is new, and without the notes that are strange to the key
  const key = keyOf(all),
    plain = all.filter((n) => fresh.includes(n) || inKey(n, key)),
    round = (l: string[]) => {
      const mid = l.length ? (high(l[0]) + high(l[l.length - 1])) / 2 : 0;
      return homeFirst(
        [...plain]
          .sort((a, b) => Math.abs(high(a) - mid) - Math.abs(high(b) - mid) || high(a) - high(b))
          .slice(0, ENOUGH)
          .sort((a, b) => high(a) - high(b)),
      );
    },
    two = [round(fresh.length ? fresh : plain), round(plain)];
  if (day % 2) two.reverse();
  return { new: news, known: two[0], other: two[1], hard };
}
const beside = (all: string[], n: string) => {
  const i = all.indexOf(n);
  return [all[i - 1], all[i + 1]].filter((x): x is string => !!x);
};
const inKey = (n: string, key: number) => signature(key, parse(n).step) === parse(n).alter;
/** The note that a tune comes home to: the tonic of its key, if it is there, and of two of them the one in the middle, or the high one: to begin and
 *  end on the lowest note of all is the hardest thing for whoever blows. If not, its fifth, or the lowest one */
function homeFirst(l: string[]): string[] {
  if (!l.length) return l;
  const key = keyOf(l),
    tonic = (((key * 7) % 12) + 12) % 12,
    pc = (n: string) => high(n) % 12,
    mid = (high(l[0]) + high(l[l.length - 1])) / 2,
    off = (n: string) => Math.abs(high(n) - mid),
    one = (p: number) => l.filter((n) => pc(n) === p).sort((a, b) => off(a) - off(b) || high(b) - high(a))[0],
    home = one(tonic) ?? one((tonic + 7) % 12) ?? l[0];
  return [home, ...l.filter((n) => n !== home)];
}

/** An exercise of the unit, and what to look for to know whether it has been done: the same one with other notes of the day is the same one */
export interface Made {
  id: string;
  mark: string;
  /** what it is called on the other days */ other?: string;
}
/** The exercises of a drawer, for this day: those that cannot be made today are left out */
export const made = (l: string[], has: Has, seed: number): Made[] =>
  l.flatMap((id) => {
    const to = filledIn(id, has, seed);
    if (!to) return [];
    const [, , what] = id.split('.'),
      // Made on the day: without its number, which is another one tomorrow
      name = (x: string) => (WANTED.includes(what as Wanted) ? x.split('.').slice(0, 4).join('.') : x),
      other = has.other && filledIn(id, { ...has, known: has.other }, seed);
    return { id: to, mark: name(to), ...(other && name(other) !== name(to) && { other: name(other) }) };
  });
/** Times that it was played to the end, and when the last one was */
export function told(m: Made, states: States): { times: number; last: number } {
  let times = 0,
    last = 0;
  for (const [id, s] of Object.entries(states))
    if (s && [m.mark, m.other].some((x) => x && (id === x || id.startsWith(x + '.')))) {
      times += s.completed;
      last = Math.max(last, s.last);
    }
  return { times, last };
}
/** The one of the day: played least, and of those the one left alone the longest */
export const ofTheDay = (l: Made[], states: States): string | undefined =>
  [...l].map((m) => ({ m, ...told(m, states) })).sort((a, b) => a.times - b.times || a.last - b.last)[0]?.m
    .id;
