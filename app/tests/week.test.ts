import { describe, expect, it } from 'vitest';
import { calendar, DAYS, goal, monday, pieces, stage, type Bars, type Week } from '../src/core/week';

const M = monday(20_000),
  week = (x: Partial<Week> = {}): Week => ({ from: M, since: M, held: [], ...x }),
  drawn = (today: number, w: Week, want = DAYS, off?: number) =>
    calendar(M + today, want, w, off === undefined ? undefined : M + off)
      .map((d) => (d.is === 'held' ? 'x' : d.is === 'rest' ? '.' : d.moved ? 'm' : 'c'))
      .join('');

describe('the week', () => {
  it('begins on Monday', () => {
    // The 1st of January of 1970 was a Thursday
    expect(monday(0)).toBe(-3);
    expect(monday(4)).toBe(4);
    expect(monday(10)).toBe(4);
    for (let d = 19_990; d < 20_010; d++) expect((d - monday(d) + 7) % 7).toBe(d - monday(d));
  });
  it('has its classes on the days that suit', () => {
    expect(drawn(0, week())).toBe('c.c.c.c');
    expect(drawn(2, week({ held: [M] }))).toBe('x.c.c.c');
    expect(drawn(0, week(), [5])).toBe('.....c.');
    expect(drawn(0, week(), [])).toBe('.......');
  });
  it('moves the one that could not be to today, or away from the others', () => {
    expect(drawn(1, week())).toBe('.mc.c.c');
    expect(drawn(1, week({ held: [M + 1] }))).toBe('.xc.c.c');
    // Wednesday was asked for as a day off
    expect(drawn(2, week({ held: [M] }), DAYS, 2)).toBe('x..mc.c');
  });
  it('leaves out what does not fit any more, and does not carry it over', () => {
    expect(drawn(6, week())).toBe('......c');
    expect(drawn(5, week())).toBe('.....mc');
    expect(drawn(6, week(), DAYS, 6)).toBe('.......');
  });
  it('owes nothing from before the first day', () => {
    expect(drawn(3, week({ since: M + 3 }))).toBe('....c.c');
  });
  it('frees the next one if there was one more, but never the last', () => {
    expect(drawn(1, week({ held: [M, M + 1] }))).toBe('xx..c.c');
    expect(drawn(5, week({ held: [M, M + 2, M + 4, M + 5] }))).toBe('x.x.xxc');
    expect(drawn(1, week({ held: [M], more: [M + 1] }))).toBe('xc..c.c');
  });
  it('has the same number of classes whatever happens, while there is room', () => {
    for (let today = 0; today < 7; today++)
      for (let k = 0; k < 1 << today; k++) {
        const held = [0, 1, 2, 3, 4, 5].filter((i) => (k >> i) & 1).map((i) => M + i),
          l = calendar(M + today, DAYS, week({ held })),
          n = l.filter((d) => d.is !== 'rest').length;
        expect(n).toBeGreaterThanOrEqual(Math.min(4, held.length + 7 - today));
        expect(n).toBeLessThanOrEqual(Math.max(4, held.length + 1));
      }
  });
});

describe('a work along the week', () => {
  const none = () => false;
  it('is read in halves that begin with a phrase, or in more if it is long', () => {
    expect(pieces(12)).toEqual([[0, 11]]);
    expect(pieces(32)).toEqual([
      [0, 15],
      [16, 31],
    ]);
    expect(pieces(33)[1]).toEqual([16, 32]);
    for (let n = 16; n < 400; n++) {
      const l = pieces(n);
      expect(l[0][0]).toBe(0);
      expect(l.at(-1)![1]).toBe(n - 1);
      l.forEach(([a, z], i) => {
        expect(z).toBeGreaterThan(a);
        if (i) expect(a).toBe(l[i - 1][1] + 1);
      });
    }
  });
  it('goes from the first half to playing it for the teacher', () => {
    const read: string[] = [],
      is = (b: Bars) => read.includes(b.join());
    expect(stage(1, 4, 32, false, is)).toMatchObject({ do: 'part', n: 1, of: 2, bars: [0, 15] });
    read.push('0,15');
    expect(stage(2, 4, 32, false, is)).toMatchObject({ do: 'part', n: 2 });
    read.push('16,31');
    expect(stage(3, 4, 32, false, is)).toEqual({ do: 'whole' });
    expect(stage(4, 4, 32, true, is)).toEqual({ do: 'listen' });
  });
  it('is not cut when it is known, when it is short, or when nobody knows how long it is', () => {
    expect(stage(1, 4, 32, true, none)).toEqual({ do: 'whole' });
    expect(stage(1, 4, 12, false, none)).toEqual({ do: 'whole' });
    expect(stage(1, 4, undefined, false, none)).toEqual({ do: 'whole' });
    expect(stage(1, 1, 12, false, none)).toEqual({ do: 'whole' });
  });
  it('promises only what fits', () => {
    expect(goal(4, 32, false, none)).toBeNull();
    expect(goal(2, 32, false, none)).toBeNull();
    expect(goal(4, 240, false, none)).toBe(159);
    expect(goal(4, 240, true, none)).toBeNull();
  });
});
