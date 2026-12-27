import { SKILLS, type Skill } from './skills';
import { dayNo } from './tutor';
import type { Session } from './types';

/**
 * What a teacher remembers of a student: the places that resist, those that got better and those that are over, and the same of each side of
 * playing (the high notes, the rhythm…). Like the tutor, all of it comes out of the sessions: nothing is written down apart, and whatever is
 * changed in them changes here too. No clock, no storage, no texts. The reasons: docs/design/memory.md.
 */
export const M = {
  /** days going wrong that make a place one that resists, and days clean in a row that settle it */ stuck: 2,
  settled: 2,
  /** laps in a row over a passage that say it resists, if nobody was listening */ laps: 3,
  /** the longest passage, in bars, and places of one piece at the most: with more, it is the whole piece that is hard */ long: 8,
  most: 3,
  /** days until going back to it */ again: { stuck: 1, better: 2 },
  /** and until seeing whether it still comes out, each time longer */ check: [7, 21, 60],
  /** after so many days going wrong it is left alone for a while */ tired: 5,
  rest: 7,
  /** after these days nobody remembers what happened, except as something old */ old: 45,
  /** of a side of playing: days that count as now, notes and days needed to say something */ now: 3,
  notes: 20,
  days: 3,
  good: 0.9,
  bad: 0.8,
  /** how far under the rest of what was played, and how much better than before, for it to be worth saying */ under: 0.05,
  more: 0.06,
};

export type How = 'stuck' | 'better' | 'over';
export interface Place {
  piece: string;
  /** bar indexes */ bars: [number, number];
  how: How;
  /** days it went wrong */ days: number;
  /** the first of them, and the last day it was played (see dayNo) */ since: number;
  last: number;
  /** the speed of that last time */ rate: number;
  /** days clean in a row */ clean: number;
}
export interface Topic {
  id: Skill;
  /** `over`: it used to cost, and it does not any more */ how: How | 'good';
  /** 0 to 1: now, and before that */ right: number;
  before: number | null;
  /** the share of each day, for a drawing */ trail: number[];
  /** where it went wrong lately, the worst first */ at: { piece: string; bars: number[] }[];
}
export interface Memory {
  places: Place[];
  topics: Topic[];
}
export type Lesson = Pick<Session, 'piece' | 'at' | 'takes' | 'completed' | 'rate' | 'rating' | 'back'>;

/* ── Places ──────────────────────────────────────────── */
/** What a day says of a bar */
interface Visit {
  /** times it was heard, and how many of them went wrong */ heard: number;
  bad: number;
  /** how the last of them went */ end: boolean;
  /** nobody was listening, but one kept going back to it */ round: boolean;
  /** the whole piece came out clean, as the player says */ said: boolean;
  rate: number;
}
type Bars = Map<number, Visit>;
const visit = (l: Bars, bar: number, rate: number): Visit => {
  let v = l.get(bar);
  if (!v) l.set(bar, (v = { heard: 0, bad: 0, end: false, round: false, said: false, rate }));
  v.rate = rate;
  return v;
};
const upTo = (a: number, b: number, f: (i: number) => void) => {
  for (let i = a; i <= Math.min(b, a + 999); i++) f(i);
};
/** One day of a piece, bar by bar */
function look(sessions: Lesson[]): Bars {
  const l: Bars = new Map(),
    back = new Map<number, number>();
  for (const s of sessions) {
    for (const t of s.takes ?? []) {
      const h = t.heard;
      // What was heard before the ear knew that nobody was playing is not to be trusted: it has no `at`
      if (h?.at) {
        if (h.doubt > h.ok + h.wrong + h.missing) continue;
        upTo(t.from, t.to, (i) => {
          if (h.dim?.includes(i)) return;
          const v = visit(l, i, t.rate);
          v.heard++;
          v.end = !!h.bad?.[i];
          v.bad += +v.end;
        });
      } else if (!t.whole && (t.n ?? 1) >= M.laps && t.to - t.from < 2 * M.long)
        upTo(t.from, t.to, (i) => (visit(l, i, t.rate).round = true));
    }
    for (const [i, n] of Object.entries(s.back ?? {})) {
      back.set(+i, (back.get(+i) ?? 0) + n);
      if (back.get(+i)! > 1) visit(l, +i, s.rate).round = true;
    }
    if (s.completed && s.rating === 'clean')
      for (const t of s.takes ?? [])
        if (t.whole && !t.heard) upTo(t.from, t.to, (i) => (visit(l, i, t.rate).said = true));
  }
  return l;
}
/** true: it went wrong, most of the times, or as many as not and also the last one; false: it came out; null: that day says nothing of it */
const wrong = (v: Visit) => (v.heard ? v.bad * 2 > v.heard - +v.end : v.said ? false : v.round ? true : null);

interface Bar {
  days: number;
  since: number;
  last: number;
  rate: number;
  clean: number;
  how: How | null;
}
const start = (): Bar => ({ days: 0, since: 0, last: 0, rate: 1, clean: 0, how: null });
function step(b: Bar, day: number, bad: boolean, rate: number) {
  if (bad) {
    // What had been settled resists again at once; a single slip, played clean since, is forgotten
    if (b.how === 'over') b.days = M.stuck - 1;
    else if (b.clean && b.days < M.stuck) b.days = 0;
    if (!b.days) b.since = day;
    b.days++;
    b.clean = 0;
  } else if (b.days) {
    // Clean, but a good deal slower than when it went wrong: that is the way there, and not the end of it
    if (rate >= Math.min(M.good, b.rate - 0.01) || b.clean) b.clean++;
  }
  b.last = day;
  if (bad || !b.days || rate >= b.rate) b.rate = rate;
  b.how = b.days < M.stuck ? null : b.clean >= M.settled ? 'over' : bad ? 'stuck' : 'better';
}
/** Bars together that are going the same way, none of them too long to be played round and round */
function gather(piece: string, bars: Map<number, Bar>): Place[] {
  const out: Place[] = [];
  for (const over of [false, true]) {
    const l = [...bars].filter(([, b]) => b.how && (b.how === 'over') === over).sort((a, b) => a[0] - b[0]),
      mine: Place[] = [];
    for (const [i, b] of l) {
      const p = mine.at(-1);
      if (p && i - p.bars[1] <= 2 && i - p.bars[0] < M.long) {
        p.bars[1] = i;
        if (b.how === 'stuck') p.how = 'stuck';
        p.days = Math.max(p.days, b.days);
        p.since = Math.min(p.since, b.since);
        p.last = Math.max(p.last, b.last);
        p.rate = Math.min(p.rate, b.rate);
        p.clean = Math.min(p.clean, b.clean);
      } else
        mine.push({
          piece,
          bars: [i, i],
          how: b.how!,
          days: b.days,
          since: b.since,
          last: b.last,
          rate: b.rate,
          clean: b.clean,
        });
    }
    out.push(...mine.sort((a, b) => b.days - a.days || b.last - a.last).slice(0, M.most));
  }
  return out;
}

/* ── Sides of playing ────────────────────────────────── */
interface Sum {
  day: number;
  ok: number;
  n: number;
  /** everything that was judged in those same times */ all: [ok: number, n: number];
  at: Map<string, Map<number, number>>;
}
const share = (l: Sum[]) => {
  const n = l.reduce((a, x) => a + x.n, 0);
  return n ? l.reduce((a, x) => a + x.ok, 0) / n : 0;
};
function topic(id: Skill, l: Sum[]): Topic | null {
  const now = l.slice(-M.now),
    past = l.slice(0, -M.now).slice(-2 * M.now),
    n = now.reduce((a, x) => a + x.n, 0);
  if (l.length < M.days || n < M.notes) return null;
  const right = share(now),
    before = past.reduce((a, x) => a + x.n, 0) >= M.notes / 2 ? share(past) : null,
    rest =
      now.reduce((a, x) => a + x.all[0], 0) /
      Math.max(
        1,
        now.reduce((a, x) => a + x.all[1], 0),
      ),
    how: Topic['how'] | null =
      right >= M.good
        ? before !== null && before < M.bad
          ? 'over'
          : 'good'
        : before !== null && right - before >= M.more
          ? 'better'
          : right < M.bad && rest - right >= M.under
            ? 'stuck'
            : null;
  if (!how) return null;
  const at = new Map<string, Map<number, number>>();
  for (const x of now)
    for (const [piece, bars] of x.at) {
      const m = at.get(piece) ?? new Map<number, number>();
      for (const [b, k] of bars) m.set(b, (m.get(b) ?? 0) + k);
      at.set(piece, m);
    }
  const sum = (m: Map<number, number>) => [...m.values()].reduce((a, b) => a + b, 0);
  return {
    id,
    how,
    right,
    before,
    trail: l.slice(-8).map((x) => x.ok / x.n),
    at: [...at]
      .sort((a, b) => sum(b[1]) - sum(a[1]))
      .slice(0, 2)
      .map(([piece, m]) => ({
        piece,
        bars: [...m]
          .sort((a, b) => b[1] - a[1])
          .slice(0, 4)
          .map(([b]) => b)
          .sort((a, b) => a - b),
      })),
  };
}

const ORDER: Record<How | 'good', number> = { stuck: 0, better: 1, over: 2, good: 3 };
/** The name of a bar in what was forgotten on purpose */
export const spot = (piece: string, bar: number) => `${piece}/${bar}`;
/** `forgot`: until which moment the student said that a bar is not worth remembering. Only works: an exercise is the way, and a work, the proof */
export function remember(sessions: Lesson[], forgot: Record<string, number> = {}): Memory {
  const days = new Map<number, Map<string, Lesson[]>>(),
    bars = new Map<string, Map<number, Bar>>(),
    sides = new Map<Skill, Sum[]>();
  for (const s of [...sessions].sort((a, b) => a.at - b.at)) {
    const k = dayNo(s.at),
      d = days.get(k) ?? new Map<string, Lesson[]>();
    days.set(k, d);
    d.set(s.piece, [...(d.get(s.piece) ?? []), s]);
    for (const { heard: h } of s.takes ?? []) {
      if (!h?.at || !h.by) continue;
      for (const id of SKILLS) {
        const x = h.by[id];
        if (!x?.[1]) continue;
        const l = sides.get(id) ?? [];
        sides.set(id, l);
        let sum = l.at(-1);
        if (sum?.day !== k) l.push((sum = { day: k, ok: 0, n: 0, all: [0, 0], at: new Map() }));
        sum.ok += x[0];
        sum.n += x[1];
        sum.all[0] += h.ok;
        sum.all[1] += h.ok + h.wrong + h.missing;
        for (const b of h.at[id] ?? []) {
          const m = sum.at.get(s.piece) ?? new Map<number, number>();
          m.set(b, (m.get(b) ?? 0) + 1);
          sum.at.set(s.piece, m);
        }
      }
    }
  }
  for (const [day, d] of days)
    for (const [piece, l] of d) {
      const all = bars.get(piece) ?? new Map<number, Bar>();
      bars.set(piece, all);
      for (const [i, v] of look(l)) {
        const w = wrong(v);
        if (w === null || day <= (forgot[spot(piece, i)] ?? 0)) continue;
        const b = all.get(i) ?? start();
        all.set(i, b);
        step(b, day, w, v.rate);
      }
    }
  return {
    places: [...bars]
      .flatMap(([piece, l]) => gather(piece, l))
      .sort((a, b) => ORDER[a.how] - ORDER[b.how] || b.last - a.last || b.days - a.days),
    topics: [...sides]
      .flatMap(([id, l]) => topic(id, l) ?? [])
      .sort((a, b) => ORDER[a.how] - ORDER[b.how] || a.right - b.right),
  };
}

/* ── What to do with it ──────────────────────────────── */
/** The day it is time to go back to a place */
export const due = (p: Place) =>
  p.last +
  (p.how === 'over'
    ? M.check[Math.min(M.check.length - 1, p.clean - M.settled)]
    : p.how === 'stuck' && p.days >= M.tired
      ? M.rest
      : M.again[p.how]);
/** The place for the class of a day: what resists before what gets better, and that before what was settled; among alike, the one that has waited
 *  longest. What was left long ago comes after everything else. */
export function recall(places: Place[], day: number, free: (piece: string) => boolean): Place | null {
  return (
    places
      .filter((p) => free(p.piece) && due(p) <= day)
      .sort(
        (a, b) =>
          +(day - a.last > M.old) - +(day - b.last > M.old) ||
          ORDER[a.how] - ORDER[b.how] ||
          a.last - b.last ||
          b.days - a.days,
      )[0] ?? null
  );
}
/** One comes into it from the bar before, as one would with a teacher */
export const passage = (p: Place): [number, number] => [Math.max(0, p.bars[0] - 1), p.bars[1]];
/** The speed to go back to it at */
export const speed = (p: Place) => {
  const r = Math.min(1, p.how === 'stuck' ? p.rate - 0.1 : p.how === 'better' ? p.rate + 0.05 : p.rate);
  return Math.round(Math.max(0.5, r) * 100) / 100;
};
/** What became of a place on a day: whether it was played at all, and how it came out */
export function fate(p: Pick<Place, 'piece' | 'bars'>, today: Lesson[]): 'out' | 'still' | null {
  const l = look(today.filter((s) => s.piece === p.piece));
  let seen = 0,
    bad = 0;
  upTo(p.bars[0], p.bars[1], (i) => {
    const v = l.get(i),
      w = v ? wrong(v) : null;
    if (w === null) return;
    seen++;
    bad += +w;
  });
  return seen * 2 < p.bars[1] - p.bars[0] + 1 ? null : bad ? 'still' : 'out';
}
/** The side of playing to work on, if one of them lags behind */
export const lagging = (m: Memory): Skill | null => m.topics.find((x) => x.how === 'stuck')?.id ?? null;
