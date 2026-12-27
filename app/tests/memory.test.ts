import { describe, expect, it } from 'vitest';
import { due, fate, lagging, passage, recall, remember, speed, spot, type Lesson } from '../src/core/memory';
import { returns } from '../src/core/trail';
import { dayNo } from '../src/core/tutor';
import type { Hearing, Take } from '../src/core/types';

const DAY = 864e5,
  T0 = new Date(2026, 10, 2, 12).getTime(),
  D0 = dayNo(T0),
  at = (d: number) => T0 + d * DAY;
const heard = (bad: number[] = [], x: Partial<Hearing> = {}): Hearing => ({
  ok: 40 - bad.length,
  wrong: bad.length,
  missing: 0,
  doubt: 0,
  at: {},
  ...(bad.length ? { bad: Object.fromEntries(bad.map((b) => [b, 1])) } : {}),
  ...x,
});
const take = (h?: Hearing, x: Partial<Take> = {}): Take => ({
  rate: 1,
  from: 0,
  to: 19,
  whole: true,
  at: 0,
  heard: h,
  ...x,
});
const on = (d: number, takes: Take[], x: Partial<Lesson> = {}): Lesson => ({
  piece: 'a',
  at: at(d),
  takes,
  completed: true,
  rate: 1,
  ...x,
});
/** A day for each list: the bars that went wrong */
const days = (...l: number[][]) => l.map((bad, d) => on(d, [take(heard(bad))]));
const seen = (l: Lesson[]) => remember(l).places.map((p) => [p.how, ...p.bars, p.days]);

describe('the places', () => {
  it('one slip is nothing; two days is a place that resists', () => {
    expect(seen(days([4]))).toEqual([]);
    expect(seen(days([4], [4]))).toEqual([['stuck', 4, 4, 2]]);
    expect(seen(days([4], [], [4]))).toEqual([]);
  });
  it('it gets better with a clean day, and two settle it', () => {
    expect(seen(days([4], [4], []))).toEqual([['better', 4, 4, 2]]);
    expect(seen(days([4], [4], [], []))).toEqual([['over', 4, 4, 2]]);
    // And if it comes back, it is one that resists at once
    expect(seen(days([4], [4], [], [], [4]))).toEqual([['stuck', 4, 4, 2]]);
  });
  it('clean but much slower is only on the way', () => {
    const slow = (d: number) => on(d, [take(heard(), { rate: 0.6 })]);
    expect(seen([...days([4], [4]), slow(2), slow(3), slow(4)])).toEqual([['better', 4, 4, 2]]);
  });
  it('bars together are one place, no longer than can be repeated, and not half a piece', () => {
    expect(seen(days([3, 5, 12], [3, 4, 12]))).toEqual([
      ['stuck', 3, 3, 2],
      ['stuck', 12, 12, 2],
    ]);
    const all = Array.from({ length: 20 }, (_, i) => i),
      l = remember(days(all, all)).places;
    expect(l.length).toBe(3);
    expect(Math.max(...l.map((p) => p.bars[1] - p.bars[0] + 1))).toBeLessThanOrEqual(8);
  });
  it('most of the times of a day decide it, and not the first one', () => {
    const l = (d: number) => on(d, [take(heard([4])), take(heard()), take(heard())]);
    expect(seen([l(0), l(1)])).toEqual([]);
    // As many good as bad: how it ended
    const two = (...x: number[][]) =>
      [0, 1].map((d) =>
        on(
          d,
          x.map((bad) => take(heard(bad))),
        ),
      );
    expect(seen(two([4], []))).toEqual([]);
    expect(seen(two([], [4])).length).toBe(1);
  });
  it('without a microphone, going round and round says it, and the word of the player settles it', () => {
    const round = (d: number) =>
        on(d, [take(undefined, { from: 6, to: 9, whole: false, n: 5 })], { completed: false }),
      clean = (d: number) => on(d, [take()], { rating: 'clean' });
    expect(seen([round(0)])).toEqual([]);
    expect(seen([round(0), round(1)])).toEqual([['stuck', 6, 9, 2]]);
    expect(seen([round(0), round(1), clean(2), clean(3)])).toEqual([['over', 6, 9, 2]]);
  });
  it('with the score following, what one goes back from', () => {
    const l = (d: number, n: number) => on(d, [], { completed: false, back: { 7: n } });
    expect(seen([l(0, 2), l(1, 3)])).toEqual([['stuck', 7, 7, 2]]);
    expect(seen([l(0, 1), l(1, 1)])).toEqual([]);
    const step = (i: number, wait?: number) => ({ i, wait });
    expect(returns([step(-1, 0), step(0), step(1), step(2), step(3), step(0), step(1)])).toEqual([3]);
    expect(returns([step(-1, 0), step(0), step(1), step(0), step(1)])).toEqual([]); // the note before: that is not going back
    expect(returns([step(-1, 0), step(0), step(5), step(1, 2), step(2)])).toEqual([5]);
  });
  it('does not trust what was heard before the ear knew that nobody played, nor bars it could not hear', () => {
    const old = heard([4]);
    delete old.at;
    expect(seen([0, 1].map((d) => on(d, [take(old)])))).toEqual([]);
    const dim = (d: number) => on(d, [take(heard([], { dim: [4] }))]);
    expect(seen([...days([4], [4]), dim(2), dim(3)])).toEqual([['stuck', 4, 4, 2]]);
    const deaf = (d: number) => on(d, [take(heard([4], { ok: 3, doubt: 30 }))]);
    expect(seen([deaf(0), deaf(1)])).toEqual([]);
  });
  it('what the student wants forgotten is forgotten, until it goes wrong again', () => {
    const l = days([4], [4]),
      no = { [spot('a', 4)]: D0 + 1 };
    expect(remember(l, no).places).toEqual([]);
    expect(remember([...l, on(2, [take(heard([4]))]), on(3, [take(heard([4]))])], no).places.length).toBe(1);
  });
});

describe('going back to them', () => {
  const p = (piece: string, l: number[][], from = 0) =>
    l.map((bad, d) => on(from + d, [take(heard(bad))], { piece }));
  const free = () => true;
  it('the next day what resists, later what is settled, each time later', () => {
    const [a] = remember(days([4], [4])).places;
    expect(due(a)).toBe(D0 + 2);
    const over = (n: number) => remember(days([4], [4], ...Array.from({ length: n }, () => []))).places[0];
    expect([2, 3, 4, 9].map((n) => due(over(n)) - over(n).last)).toEqual([7, 21, 60, 60]);
    // Day after day without a way through: it rests
    expect(due(remember(days([4], [4], [4], [4], [4])).places[0])).toBe(D0 + 4 + 7);
  });
  it('chooses one that is free, what resists first, and the one that has waited longest', () => {
    const l = [...p('a', [[4], [4]]), ...p('b', [[2], [2]], 1), ...p('c', [[1], [1], []])],
      { places } = remember(l);
    expect(recall(places, D0 + 9, free)!.piece).toBe('a');
    expect(recall(places, D0 + 9, (x) => x !== 'a')!.piece).toBe('b');
    expect(recall(places, D0 + 9, (x) => x === 'c')!.how).toBe('better');
    expect(recall(places, D0 + 1, free)).toBeNull();
    // What was left months ago comes after what is alive
    const old = remember([...p('a', [[4], [4]]), ...p('c', [[1], [1], []], 60)]).places;
    expect(recall(old, D0 + 70, free)!.piece).toBe('c');
  });
  it('with a bar to come in, and slower if it resisted', () => {
    const [a] = remember(days([4], [4])).places;
    expect(passage(a)).toEqual([3, 4]);
    expect(speed(a)).toBe(0.9);
    expect(passage({ ...a, bars: [0, 2] })).toEqual([0, 2]);
    expect(speed({ ...a, rate: 0.5 })).toBe(0.5);
  });
  it('knows what became of a place today', () => {
    const [a] = remember(days([4, 5], [4, 5])).places,
      lap = (bad: number[], to = 5) => on(2, [take(heard(bad), { from: 3, to, whole: false })]);
    expect(fate(a, [lap([])])).toBe('out');
    expect(fate(a, [lap([5])])).toBe('still');
    expect(fate(a, [lap([], 3)])).toBeNull();
    expect(fate(a, [])).toBeNull();
  });
});

describe('the sides of playing', () => {
  /** A day with thirty notes in all, ten of them high */
  const day = (d: number, high: number, all: number) =>
    on(d, [
      take(
        heard([], {
          ok: all,
          wrong: 30 - all,
          by: { high: [high, 10] },
          at: high < 10 ? { high: [8] } : {},
        }),
      ),
    ]);
  const how = (...l: [number, number][]) => remember(l.map((x, d) => day(d, ...x))).topics.map((x) => x.how);
  it('says nothing with little to go by', () => {
    expect(how([5, 25], [5, 25])).toEqual([]);
  });
  it('what goes worse than the rest resists, and says where', () => {
    expect(how([5, 25], [6, 25], [5, 24])).toEqual(['stuck']);
    const m = remember([day(0, 5, 25), day(1, 6, 25), day(2, 5, 24)]);
    expect(m.topics[0].at).toEqual([{ piece: 'a', bars: [8] }]);
    expect(lagging(m)).toBe('high');
  });
  it('if everything goes badly it is not this side', () => {
    expect(how([6, 18], [6, 18], [6, 18])).toEqual([]);
  });
  it('better, over, and good from the beginning', () => {
    const bad: [number, number][] = [
      [5, 25],
      [5, 25],
      [6, 25],
    ];
    expect(how(...bad, [7, 26], [7, 26], [8, 27])).toEqual(['better']);
    expect(how(...bad, [10, 30], [9, 29], [10, 30])).toEqual(['over']);
    expect(how([10, 30], [9, 29], [10, 30])).toEqual(['good']);
  });
});
