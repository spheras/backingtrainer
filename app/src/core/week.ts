/**
 * The week of a class: on which days there is one, what happens to the one that could not be, and which part of the work each one is for. What
 * is known goes in and the plan comes out: no clock, no storage. See docs/design/class.md.
 */
/** Days are counted as in dayNo (core/tutor.ts); a week goes from Monday (0) to Sunday (6) */
export interface Week {
  /** its Monday */ from: number;
  /** what was before nobody owes: the first week does not always begin on a Monday */ since: number;
  /** the days on which there was a class */ held: number[];
  /** one more, that was asked for */ more?: number[];
}
export interface Day {
  day: number;
  is: 'held' | 'class' | 'rest';
  /** it is here because another day could not be */ moved?: boolean;
}
/** Four a week, with a day in between: more is not better if it cannot be kept up */
export const DAYS = [0, 2, 4, 6];
export const monday = (day: number) => day - ((((day + 3) % 7) + 7) % 7);

/** The seven days. A class that could not be goes to another day of the same week, if there is one left; if there was one more than was planned,
 *  the next one is free. Nobody is told off, and nothing is carried over to the week after. `off`: a day that was asked for. */
export function calendar(today: number, want: number[], w: Week, off?: number): Day[] {
  const all = [0, 1, 2, 3, 4, 5, 6].map((i) => w.from + i),
    held = new Set(w.held),
    wanted = all.filter((d) => want.includes(d - w.from) && d >= w.since),
    plan = new Set(wanted.filter((d) => d >= today && d !== off && !held.has(d))),
    moved = new Set<number>();
  for (const d of w.more ?? []) if (d >= today && !held.has(d)) plan.add(d);
  let owed = wanted.length - held.size - plan.size;
  // Somebody who came of their own accord does not have to come the next day, but the last class is kept: it is what the week is for. Counted from
  // that day, and not from today: what was free yesterday is free today.
  const extra = Math.max(...[...held, ...(w.more ?? [])].filter((d) => !wanted.includes(d)), -1),
    since = extra < 0 ? today : extra;
  while (owed < 0) {
    const next = [...plan].sort((a, b) => a - b).find((d) => d > since);
    if (next === undefined || plan.size < 2 || w.more?.includes(next)) break;
    plan.delete(next);
    owed++;
  }
  while (owed > 0) {
    const busy = [...plan, ...held],
      room = all.filter((d) => d >= today && d !== off && !plan.has(d) && !held.has(d)),
      far = (d: number) => Math.min(9, ...busy.map((x) => Math.abs(x - d)));
    // Today, if it can be; or else as far as possible from the others
    const to = room.includes(today) ? today : room.sort((a, b) => far(b) - far(a) || a - b)[0];
    if (to === undefined) break;
    plan.add(to);
    moved.add(to);
    owed--;
  }
  return all.map((day) => ({
    day,
    is: held.has(day) ? 'held' : plan.has(day) ? 'class' : 'rest',
    ...(moved.has(day) && { moved: true }),
  }));
}

/** Bars, from the first to the last, counted from 0 */
export type Bars = [number, number];
const ROOM = 40;
/** A work in the pieces in which it is read: two halves, or more of them if it is long, and each one begins where a phrase usually does */
export function pieces(bars: number): Bars[] {
  if (bars < 16) return [[0, bars - 1]];
  const n = Math.max(2, Math.ceil(bars / ROOM)),
    cut = Array.from({ length: n + 1 }, (_, i) => (i === n ? bars : Math.round((bars * i) / n / 4) * 4));
  return cut.slice(1).map((z, i) => [cut[i], z - 1]);
}
/** What a class does with the work: it reads a piece of it, plays all of it, or plays it for the teacher */
export type Stage = { do: 'part'; bars: Bars; n: number; of: number } | { do: 'whole' } | { do: 'listen' };
/** `nth` of the `of` classes of the week; `read`, whether some bars have been played already */
export function stage(
  nth: number,
  of: number,
  bars: number | undefined,
  whole: boolean,
  read: (b: Bars) => boolean,
): Stage {
  const l = bars ? pieces(bars) : [],
    n = whole ? -1 : l.findIndex((b) => !read(b));
  if (l.length > 1 && n >= 0 && (nth < of || l.length - n > 1))
    return { do: 'part', bars: l[n], n: n + 1, of: l.length };
  return nth === of && of > 1 ? { do: 'listen' } : { do: 'whole' };
}
/** What the week is for: the whole work, or as far as one can get, with a piece in each class and the last one for all of it */
export function goal(left: number, bars: number | undefined, whole: boolean, read: (b: Bars) => boolean) {
  if (!bars || whole) return null;
  const l = pieces(bars),
    n = l.findIndex((b) => !read(b)),
    to = n < 0 ? l.length : n + left;
  // The last piece and the whole of it fit in the same day
  return to >= l.length ? null : l[to - 1][1];
}
