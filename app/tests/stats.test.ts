import { afterEach, describe, expect, it, vi } from 'vitest';
import { day } from '../src/core/practice';
import { bars, csv, fastest, guide, month, resists, shares, trail } from '../src/core/stats';
import type { Session } from '../src/core/types';

const s = (at: Date, min = 10, x: Partial<Session> = {}): Session => ({
  profile: 'a',
  piece: 'p',
  title: 'P',
  at: at.getTime(),
  seconds: min * 60,
  rate: 1,
  from: 0,
  to: 9,
  completed: true,
  solo: false,
  loops: 0,
  ...x,
});
afterEach(() => vi.unstubAllEnvs());

describe('the month', () => {
  it('goes from Monday to Sunday, and the neighbours stay out of it', () => {
    const m = month([], 2026, 1, new Date(2026, 5, 1).getTime()); // February 2026: from a Sunday to a Saturday
    expect(m.map((w) => w.length)).toEqual([7, 7, 7, 7, 7]);
    expect(m[0].map((d) => d.out)).toEqual([true, true, true, true, true, true, false]);
    expect(m.flat().filter((d) => !d.out).length).toBe(28);
    expect(m.flat().filter((d) => !d.out && d.figure !== 'rest')).toEqual([]);
    expect(m[0][0].figure).toBe('none');
  });
  it('the longer, the longer the note; a day still to come says nothing, nor does today', () => {
    const now = new Date(2026, 4, 20, 9).getTime(),
      d = month(
        [4, 24, 44, 90].map((min, i) => s(new Date(2026, 4, 11 + i, 23, 59), min)),
        2026,
        4,
        now,
      )
        .flat()
        .filter((x) => !x.out),
      f = (n: number) => d[n - 1].figure;
    expect([11, 12, 13, 14, 15, 20, 21].map(f)).toEqual([
      'eighth',
      'quarter',
      'half',
      'whole',
      'rest',
      'none',
      'none',
    ]);
  });
  it('the days when the clocks change are days like any other', () => {
    vi.stubEnv('TZ', 'Europe/Madrid');
    for (const [y, m, d] of [
      [2026, 2, 29],
      [2026, 9, 25],
    ]) {
      const l = [
          s(new Date(y, m, d, 0, 5)),
          s(new Date(y, m, d, 23, 50)),
          s(new Date(y, m, d + 1, 0, 5)),
          s(new Date(y, m, d - 1, 23, 50)),
        ],
        days = month(l, y, m)
          .flat()
          .filter((x) => !x.out);
      expect(days.map((x) => x.date.getDate())).toEqual(days.map((_, i) => i + 1));
      expect([d - 1, d, d + 1].map((n) => days[n - 1].minutes)).toEqual([10, 20, 10]);
      const b = bars(l, 'days', new Date(y, m, d + 1, 12).getTime());
      expect(b.map((x) => x.minutes)).toEqual([0, 0, 0, 0, 10, 20, 10]);
    }
  });
});

describe('the bars', () => {
  it('weeks and months over the end of the year', () => {
    const now = new Date(2027, 0, 2, 12).getTime(), // a Saturday
      l = [
        s(new Date(2026, 11, 28), 5),
        s(new Date(2026, 11, 31, 23), 7, { piece: 'q' }),
        s(new Date(2027, 0, 1), 9),
        s(new Date(2026, 11, 27, 23), 3),
        s(new Date(2026, 0, 31), 99),
      ];
    const w = bars(l, 'weeks', now),
      m = bars(l, 'months', now);
    expect([w.length, m.length, bars(l, 'days', now).length]).toEqual([5, 12, 7]);
    expect(w.at(-1)).toMatchObject({ minutes: 21, days: 3, works: 2 });
    expect(day(w.at(-1)!.to)).toBe('2027-01-03');
    expect(w.at(-2)!.minutes).toBe(3);
    expect(m.slice(-2).map((x) => x.minutes)).toEqual([15, 9]);
    expect(m[0].minutes).toBe(0); // January of last year is a year ago, not this one
  });
  it('months of different lengths are not skipped on the 31st', () =>
    expect(bars([], 'months', new Date(2026, 4, 31).getTime()).map((b) => b.from.getMonth())).toEqual([
      5, 6, 7, 8, 9, 10, 11, 0, 1, 2, 3, 4,
    ]));
  it('a round line, never over the tallest', () =>
    expect([3, 5, 44, 95, 1e5].map(guide)).toEqual([5, 5, 30, 60, 6000]));
});

describe('a work', () => {
  const l = [
    s(new Date(2026, 0, 1, 10), 5, { rate: 0.8, rating: 'some' }),
    s(new Date(2026, 0, 1, 11), 5, { rate: 0.7, accuracy: 0.97 }),
    s(new Date(2026, 0, 2), 5, { rate: 0.9 }),
    s(new Date(2026, 0, 3), 5, { completed: false }),
    s(new Date(2026, 0, 3), 5, { piece: 'q' }),
  ];
  it('of each day, its best time through: clean before fast', () => {
    expect(trail(l, 'p').map((d) => [d.rate, d.clean])).toEqual([
      [0.7, true],
      [0.9, false],
    ]);
    expect(fastest(trail(l, 'p'))).toBe(0.7);
    expect([fastest(trail(l.slice(2), 'p')), fastest([])]).toEqual([0.9, 0]);
  });
  it('adds up the mistakes heard, bar by bar', () => {
    const heard = (bad?: Record<number, number>) => ({
      takes: [
        {
          rate: 1,
          from: 0,
          to: 3,
          whole: true,
          at: 0,
          heard: { ok: 1, wrong: 1, missing: 0, doubt: 0, bad },
        },
      ],
    });
    expect(
      resists([s(new Date(), 1, heard({ 1: 2, 9: 5 })), s(new Date(), 1, heard({ 1: 1 })), ...l], 'p', 4),
    ).toEqual({ bad: [0, 3, 0, 0], heard: 2 });
  });
  it('shares the time out, without the works that nobody knows any more', () =>
    expect(
      shares([...l, s(new Date(), 90, { piece: 'gone' })], (x) => ({ p: 'A', q: 'B' })[x.piece as 'p' | 'q']),
    ).toEqual([
      { name: 'A', minutes: 20, works: 1 },
      { name: 'B', minutes: 5, works: 1 },
    ]));
});

describe('the table for a spreadsheet', () => {
  const card = (id: string) => (id === 'p' ? { title: 'Air, "slow"', composer: 'Bach' } : undefined),
    l = [
      s(new Date(2026, 0, 2, 9, 5), 12.5, { rate: 0.85, note: '=1+1\nend', rating: 'clean' }),
      s(new Date(2026, 0, 1, 9, 5), 30, { piece: '', title: '', manual: true }),
    ];
  it('in order, with quotes where they are needed, and nothing that works like a formula', () => {
    const t = csv(l, card, (x) => x);
    expect(t.split('\r\n')[0].split(',').length).toBe(13);
    expect(t).toContain('2026-01-01,09:05,30,Without the app,,,,,,,,,');
    expect(t).toContain('2026-01-02,09:05,12.5,"Air, ""slow""",Bach,85,1,10,Yes,Clean,,"\'=1+1\nend",');
  });
  it('as Spanish spreadsheets want it', () =>
    expect(csv(l, card, (x) => x, true)).toContain('2026-01-02;09:05;12,5;'));
});
