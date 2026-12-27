import type { Heard, Report } from '../audio/judge';
import type { Hearing, Take } from './types';
import { SKILLS, tests, type Tune } from './skills';
import { above, LATE } from './verdict';

const middle = (l: number[]) => {
  const s = [...l].sort((a, b) => a - b),
    m = s.length >> 1;
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
};
/**
 * What is kept of a verdict once it has been shown: which notes put each side to the test and how many came out, the bars with mistakes,
 * the moment and the tuning. `places`: where in the score (quarters) each note judged is. `a4`: the A
 * that was chosen. The sound itself is never kept.
 */
export function hearing(
  p: Tune,
  places: number[],
  r: Report,
  barOf: (q: number) => number,
  a4 = 440,
): Hearing | undefined {
  if (r.deaf) return undefined;
  const test = tests(p),
    index = new Map(p.solo.map((n, i) => [n[0], i])),
    by: Hearing['by'] = {},
    bad: Record<number, number> = {},
    at: NonNullable<Hearing['at']> = {},
    told = new Map<number, boolean>(),
    cents: Record<number, number[]> = {},
    off: number[] = [];
  r.notes.forEach((h: Heard, k) => {
    const i = index.get(places[k]);
    if (i === undefined) return;
    const bar = barOf(places[k]);
    told.set(bar, told.get(bar) || h.v !== 'doubt');
    if (h.off !== undefined) off.push(h.off);
    if (h.v === 'ok' && h.cents !== undefined) (cents[p.solo[i][2]] ??= []).push(h.cents - above(a4));
    if (h.v === 'doubt') return;
    if (h.v !== 'ok') bad[bar] = (bad[bar] ?? 0) + 1;
    for (const s of SKILLS) {
      if (s === 'rhythm' ? h.off === undefined : !test[s](i)) continue;
      const good = s === 'rhythm' ? Math.abs(h.off!) <= LATE : h.v === 'ok',
        x = (by[s] ??= [0, 0]);
      x[0] += +good;
      x[1]++;
      if (!good && !at[s]?.includes(bar)) (at[s] ??= []).push(bar);
    }
  });
  const dim = [...told].filter(([, x]) => !x).map(([b]) => b);
  const round = (x: number) => Math.round(x * 1000) / 1000;
  return {
    ok: r.ok,
    wrong: r.wrong,
    missing: r.missing,
    doubt: r.doubt,
    ...(Object.keys(by).length ? { by } : {}),
    ...(Object.keys(bad).length ? { bad } : {}),
    at,
    ...(dim.length ? { dim } : {}),
    ...(r.lean === null ? {} : { lean: round(r.lean) }),
    ...(off.length < 6 ? {} : { spread: round(middle(off.map(Math.abs))) }),
    ...(Object.keys(cents).length
      ? {
          cents: Object.fromEntries(
            Object.entries(cents).map(([m, l]) => [m, [Math.round(middle(l)), l.length] as [number, number]]),
          ),
        }
      : {}),
  };
}

/** Hangs a verdict on the time through it speaks of. The microphone takes a while, and by then there may be others. */
export function attach(takes: Take[], of: Pick<Take, 'rate' | 'from'>, heard: Hearing | undefined) {
  const i = takes.findLastIndex((t) => t.rate === of.rate && t.from === of.from && !t.heard),
    t = takes[i];
  if (!t || !heard) return;
  if ((t.n ?? 1) > 1) {
    const { n, ...one } = t;
    t.n = n! - 1;
    if (t.n === 1) delete t.n;
    takes.splice(i + 1, 0, { ...one, heard });
  } else t.heard = heard;
}

/** Writes down one more time through. Laps alike are counted, not repeated, and a very long visit keeps the last ones. */
export function note(takes: Take[], t: Take): Take {
  const p = takes.at(-1);
  if (p && !p.heard && !t.heard && p.rate === t.rate && p.from === t.from && p.to === t.to && !t.whole) {
    p.n = (p.n ?? 1) + 1;
    p.at = t.at;
    return p;
  }
  takes.push(t);
  if (takes.length > 40) takes.shift();
  return t;
}
