import type { Memory } from './memory';
import type { Skill } from './skills';
import type { Unit } from './teachers';
import { dayNo } from './tutor';
import { WANTED, type Wanted } from './workshop';

/**
 * What goes on beside the course: the sound, the scales, the vibrato, which are never finished. Each one is a thread of the teacher, with steps of
 * its own, and the student is on one of them wherever the course is. Here is which step, when it is time to ask whether it is over, and which one
 * or two threads are worth looking after these weeks. The past goes in and it comes out: no clock, no storage. See docs/design/growth.md.
 */
export interface Rung {
  id: string;
  title: string;
  /** what one will be able to do */ aim: string;
  /** how one knows that it is there, in words that can be checked alone */ sign: string;
  /** the unit of the course from which it can be done: the one that teaches its notes */ from: string;
  practice: string[];
}
export interface Thread {
  id: string;
  /** the strand of the class it hangs from (core/teaching.ts) */ strand: string;
  title: string;
  why: string;
  /** what it makes better, of what the app can measure */ sides?: Skill[];
  steps: Rung[];
}
/** What is kept of each thread: the step one is on, and since which day (see dayNo) */
export interface Spot {
  step: string;
  since: number;
  /** the last step is over too */ over?: true;
  /** asked, and not yet: not again until this day */ later?: number;
}
export interface Goal {
  thread: string;
  since: number;
}
export interface Growth {
  at: Record<string, Spot>;
  goals: Goal[];
  /** false: no goals, and the class is only that of the course */ on?: boolean;
  /** false: no look back each month */ looks?: boolean;
  /** the day of the last one (core/look.ts) */ looked?: number;
  /** threads that are not wanted as a goal for a while, and until which day */ no?: Record<string, number>;
}
export const NONE: Growth = { at: {}, goals: [] };
export const G = {
  /** different days on a step before asking whether it is over */ days: 5,
  /** the last days that must not have gone wrong */ well: 2,
  /** days that a goal lasts */ weeks: 28,
  /** after “not yet”, or “another one” */ wait: 7,
  /** goals at once */ goals: 2,
  /** what a day has to be worth not to have gone wrong */ right: 0.8,
  /** how much longer than usual a goal gets in the class */ share: 1.4,
  /** minutes on a day without a class */ short: 10,
};

const at = (course: Pick<Unit, 'id'>[], id: string) => course.findIndex((u) => u.id === id);
/** Whether a step can be done already: its notes have been taught */
export const open = (r: Rung, course: Pick<Unit, 'id'>[], unit: string) => {
  const i = at(course, r.from);
  return i >= 0 && i <= at(course, unit);
};
/** Where a thread begins for somebody who is in this unit: the last step that was open a unit ago, and if there is none, the first */
export function begins(t: Thread, course: Pick<Unit, 'id'>[], unit: string): Rung | null {
  const i = at(course, unit),
    past = i > 0 ? t.steps.filter((r) => open(r, course, course[i - 1].id)) : [];
  return past.at(-1) ?? (open(t.steps[0], course, unit) ? t.steps[0] : null);
}
/** The step one is on, if there is something to do on it */
export function stepOf(t: Thread, g: Growth, course: Pick<Unit, 'id'>[], unit: string): Rung | null {
  const s = g.at[t.id],
    mine = s && t.steps.find((r) => r.id === s.step);
  // Steps that are no longer there: as at the beginning
  if (!mine) return begins(t, course, unit);
  return s.over || !open(mine, course, unit) ? null : mine;
}
/** Whether a piece is this exercise of a step. What is made on the day is the same one with the notes of any other day. */
export function same(id: string, piece: string): boolean {
  const [x, tool, what, ...how] = id.split('.');
  if (x !== 'x' || !WANTED.includes(what as Wanted)) return piece === id;
  const p = piece.split('.');
  return p[0] === 'x' && p[1] === tool && how.every((h, i) => p[3 + i] === h);
}
/** The next one, or the one before */
export const beside = (t: Thread, r: Rung, by: 1 | -1): Rung | null =>
  t.steps[t.steps.findIndex((x) => x.id === r.id) + by] ?? null;

/** A day on a step: how it went at its best, if somebody said it */
export interface Day {
  day: number;
  right: number | null;
}
/** Of what was played, the days on this step. `is`: whether a piece is one of its exercises; `right`: how a time through came out */
export function daysOn<S extends { piece: string; at: number; completed: boolean }>(
  sessions: S[],
  is: (piece: string) => boolean,
  right: (s: S) => number | null,
  since: number,
): Day[] {
  const out = new Map<number, number | null>();
  for (const s of sessions) {
    const day = dayNo(s.at);
    if (day < since || !s.completed || !is(s.piece)) continue;
    const now = right(s),
      was = out.get(day) ?? null;
    out.set(day, now === null ? was : Math.max(was ?? 0, now));
  }
  return [...out].map(([day, right]) => ({ day, right })).sort((a, b) => a.day - b.day);
}
/** Time to ask whether it is over: enough days, and the last ones did not go wrong. Nobody but the student can say it. */
export const ripe = (days: Day[], today: number, s?: Spot) =>
  days.length >= G.days &&
  !(s?.later && s.later > today) &&
  days.slice(-G.well).every((d) => d.right === null || d.right >= G.right);

export type Because =
  | /** a side of it that goes worse than the rest */ { is: 'side'; side: Skill }
    /** its next step has been waiting while the course went on */
  | { is: 'behind'; units: number }
  /** nobody has touched it for days */
  | { is: 'alone'; days: number }
  | { is: 'turn' };
export interface Proposed {
  thread: Thread;
  step: Rung;
  because: Because;
}
export interface Known {
  course: Pick<Unit, 'id'>[];
  unit: string;
  today: number;
  topics: Memory['topics'];
  /** the last day that each thread was worked on */ last: Record<string, number | undefined>;
}
/** The threads worth looking after, the first ones first: what resists, what was left behind by the course, and what has been left alone */
export function propose(threads: Thread[], g: Growth, k: Known): Proposed[] {
  const stuck = k.topics.filter((x) => x.how === 'stuck').map((x) => x.id),
    here = at(k.course, k.unit);
  return threads
    .flatMap((thread, n) => {
      const step = stepOf(thread, g, k.course, k.unit);
      if (!step || (g.no?.[thread.id] ?? 0) > k.today) return [];
      const side = stuck.find((x) => thread.sides?.includes(x)),
        next = beside(thread, step, 1),
        // How long ago one could have been on the next one
        units = next ? here - at(k.course, next.from) : 0,
        last = k.last[thread.id],
        days = last === undefined ? 0 : k.today - last;
      const because: Because = side
        ? { is: 'side', side }
        : units > 1
          ? { is: 'behind', units }
          : days > 10
            ? { is: 'alone', days }
            : { is: 'turn' };
      const weight =
        (side ? 100 - stuck.indexOf(side) : 0) +
        (units > 1 ? 10 + units : 0) +
        Math.min(9, days / 7) -
        n / 100;
      return [{ thread, step, because, weight }];
    })
    .sort((a, b) => b.weight - a.weight)
    .map(({ weight: _, ...x }) => x);
}
/** The first of them that go well together: one of each strand */
export function pick(l: Proposed[], had: Thread[] = [], many = G.goals): Proposed[] {
  const out: Proposed[] = [],
    taken = new Set(had.map((x) => x.strand));
  for (const x of l) {
    if (out.length + had.length >= many) break;
    if (taken.has(x.thread.strand) || had.some((y) => y.id === x.thread.id)) continue;
    taken.add(x.thread.strand);
    out.push(x);
  }
  return out;
}
/** The goals that go on: those of a thread that is still there and has something to do, and that have not had their weeks */
export const going = (g: Growth, today: number, has: (thread: string) => boolean): Goal[] =>
  g.on === false ? [] : g.goals.filter((x) => today - x.since < G.weeks && has(x.thread));

/* ── What is written down ────────────────────────────── */
export const aimAt = (g: Growth, thread: string, today: number): Growth => ({
  ...g,
  goals: [...g.goals.filter((x) => x.thread !== thread), { thread, since: today }].slice(-G.goals),
});
/** Not this one: it is not proposed again for a while */
export const drop = (g: Growth, thread: string, today: number): Growth => ({
  ...g,
  goals: g.goals.filter((x) => x.thread !== thread),
  no: { ...g.no, [thread]: today + G.wait },
});
/** To another step of its thread; past the last one, it is over. Its goal ends with the step. */
export function move(g: Growth, t: Thread, r: Rung, by: 1 | -1, today: number): Growth {
  const to = beside(t, r, by);
  if (!to && by < 0) return g;
  return {
    ...g,
    at: { ...g.at, [t.id]: to ? { step: to.id, since: today } : { step: r.id, since: today, over: true } },
    goals: by > 0 ? g.goals.filter((x) => x.thread !== t.id) : g.goals,
  };
}
export const notYet = (g: Growth, t: Thread, r: Rung, today: number): Growth => ({
  ...g,
  at: { ...g.at, [t.id]: { ...(g.at[t.id] ?? { step: r.id, since: today }), later: today + G.wait } },
});
