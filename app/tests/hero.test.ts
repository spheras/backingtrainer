import { describe, expect, it } from 'vitest';
import {
  better,
  chart,
  lanes,
  played,
  Run,
  starsOf,
  times,
  together,
  WAYS,
  type Best,
  type Gem,
} from '../src/core/hero';
import { ES } from '../src/core/es';
import { written } from '../src/ui/rain/road';

const sec = (q: number) => q / 2,
  // Two quarters, four semiquavers, and a long one
  solo = [
    [0, 1, 67],
    [1, 1, 69],
    [2, 0.25, 71],
    [2.25, 0.25, 72],
    [2.5, 0.25, 74],
    [2.75, 0.25, 72],
    [3, 3, 71],
  ] as [number, number, number][],
  gem = (at: number, lane = 0, end = at): Gem => ({ at, end, lane, midi: 60, d: 1, is: 'coming', held: 0 });

describe('what is won', () => {
  const row = (n: number, d = 0.5) => Array.from({ length: n }, (_, i) => gem(i * d));
  it('says how each tap was, and counts them', () => {
    const r = new Run(row(4), 0.16);
    expect(r.tap(0, 0)).toMatchObject({ how: 'perfect', points: 100 });
    r.late = 0;
    expect(r.tap(0, 0.6)).toMatchObject({ how: 'good', points: 60 });
    r.late = 0;
    expect(r.tap(0, 1.15)).toMatchObject({ how: 'late' });
    r.late = 0;
    expect(r.tap(0, 1.35)).toMatchObject({ how: 'early' });
    expect(r.said).toEqual({ perfect: 1, good: 1, early: 1, late: 1 });
  });
  it('tells once each multiplication and each whole phrase, and a phrase with a gap is not whole', () => {
    const r = new Run(row(12), 0.16, 1, [0, 2, 4]);
    const news = r.gems.flatMap((g, i) => {
      if (i !== 5) r.tap(0, g.at);
      r.pass(g.at + 0.3);
      return r.told();
    });
    // The third one is all there; the second one lost a note
    expect(news.filter((n) => n.is === 'phrase').map((n) => n.n)).toEqual([0, 2]);
    expect(r.phrases.map((p) => p.won)).toEqual([true, false, true]);
    const l = new Run(row(21), 0.16);
    l.gems.forEach((g) => l.tap(0, g.at));
    expect(l.told()).toEqual([
      { is: 'times', times: 2, row: 10 },
      { is: 'times', times: 3, row: 20 },
    ]);
  });
  it('gives something more for what is held to its end, and adds up', () => {
    const r = new Run(
      [gem(0, 0, 1), gem(2, 0, 3), ...row(30).map((g) => ({ ...g, at: g.at + 5, end: g.at + 5 }))],
      0.16,
    );
    r.tap(0, 0);
    r.pass(1.1);
    expect(r.told()).toMatchObject([{ is: 'whole', points: 50 }]);
    r.tap(0, 2);
    r.pass(2.3);
    r.lift(0);
    r.pass(3.2);
    expect(r.told()).toEqual([]);
    expect(r.ends).toBe(1);
    r.gems.slice(2).forEach((g) => r.tap(0, g.at));
    const w = r.won;
    expect(w.notes).toBe(3200);
    expect(w.row).toBeGreaterThan(3000);
    expect(w.notes + w.row + w.held + w.phrases).toBeCloseTo(r.score, 6);
  });
});
describe('the road', () => {
  it('goes to the right when the melody goes up, and stays where it is when it does', () => {
    const l = lanes([60, 62, 64, 64, 62, 60, 60, 67, 72], 5);
    expect(l[1]).toBeGreaterThan(l[0]);
    expect(l[2]).toBeGreaterThan(l[1]);
    expect(l[3]).toBe(l[2]);
    expect(l[4]).toBeLessThan(l[3]);
    expect(l[6]).toBe(l[5]);
    expect(l.every((x) => x >= 0 && x < 5)).toBe(true);
    expect(lanes([60, 72, 50], 1)).toEqual([0, 0, 0]);
  });
  it('has every note where all are asked for, and those on the beat where they are not', () => {
    expect(chart(solo, sec, { lanes: 1, gap: 0.12 }).map((x) => x.at)).toEqual([
      0, 0.5, 1, 1.125, 1.25, 1.375, 1.5,
    ]);
    expect(chart(solo, sec, { lanes: 3, gap: 0.5 }).map((x) => x.at)).toEqual([0, 0.5, 1, 1.5]);
    // Half as fast there is time for more
    expect(chart(solo, sec, { lanes: 3, gap: 0.5 }, 0.5).map((x) => x.at)).toEqual([0, 0.5, 1, 1.25, 1.5]);
    const early = [
      [0.25, 0.75, 60],
      [1, 1, 62],
    ] as [number, number, number][];
    expect(chart(early, sec, { lanes: 3, gap: 0.5 }).map((x) => x.at)).toEqual([0.5]);
  });
  it('holds only the long notes', () => {
    const l = chart(solo, sec, { lanes: 1, gap: 0.12 });
    expect(l.filter((x) => x.end > x.at).map((x) => x.at)).toEqual([1.5]);
    expect(l.at(-1)!.end).toBeCloseTo(3 - 0.12);
  });
  it('draws each length as it is written', () => {
    const l: [number, string][] = [
      [4, '4'],
      [3, '2.'],
      [2, '2'],
      [1.5, '1.'],
      [1, '1'],
      [0.75, '0.5.'],
      [0.5, '0.5'],
      [2 / 3, '1'],
      [1 / 3, '0.5'],
      [0.25, '0.25'],
      [1 / 6, '0.25'],
    ];
    for (const [d, is] of l)
      expect(
        written(d)
          .map((x) => (x === true ? '.' : x || ''))
          .join(''),
        `${d}`,
      ).toBe(is);
  });
});

describe('a time through a work', () => {
  it('takes the note of that lane that is nearest', () => {
    const r = new Run([gem(1), gem(1.1, 1), gem(1.2)], 0.15);
    expect(r.tap(0, 0.5)).toBeNull();
    expect(r.tap(0, 1.02)).toMatchObject({ exact: true, gem: { at: 1 } });
    expect(r.tap(0, 1.09)).toMatchObject({ exact: false, gem: { at: 1.2 } });
    expect(r.tap(0, 1.2)).toBeNull();
    expect(r.pass(1.1)).toEqual([]);
    expect(r.pass(1.5).map((g) => g.at)).toEqual([1.1]);
    expect([r.hits, r.gone, r.streak, r.longest]).toEqual([2, 1, 0, 2]);
  });
  it('gets used to a loudspeaker that is late', () => {
    const l = Array.from({ length: 60 }, (_, i) => gem(i)),
      r = new Run(l, 0.12);
    l.forEach((g, i) => {
      r.pass(g.at);
      r.tap(0, g.at + Math.min(0.11, i * 0.01));
    });
    expect(r.hits).toBe(60);
    expect(r.late).toBeGreaterThan(0.08);
    // From then on, those that come even a little later still are in time
    expect(new Run([gem(5)], 0.12).tap(0, 5.18)).toBeNull();
  });
  it('believes whoever has set the speaker, and corrects nothing', () => {
    const l = Array.from({ length: 30 }, (_, i) => gem(i)),
      r = new Run(l, 0.12, 1, [], 0, false);
    for (const g of l) r.tap(0, g.at + 0.1);
    expect([r.hits, r.late, r.said.late]).toEqual([30, 0, 30]);
  });
  it('gives more for a row, and for a long note that is held', () => {
    expect([0, 9, 10, 35, 99].map(times)).toEqual([1, 1, 2, 4, 4]);
    const r = new Run([gem(0, 0, 2)], 0.12);
    r.tap(0, 0);
    const now = r.score;
    r.pass(1);
    expect(r.score).toBeCloseTo(now + 60);
    r.lift(0);
    r.pass(2);
    expect(r.score).toBeCloseTo(now + 60);
  });
  it('counts seconds of the one who plays, and not of the recording', () => {
    const r = new Run([gem(1)], 0.12, 0.5);
    expect(r.tap(0, 1.07)).toBeNull();
    expect(r.tap(0, 1.05)).not.toBeNull();
  });
  it('and nobody who taps all the time wins the three stars in the hard one', () => {
    const l = Array.from({ length: 100 }, (_, i) => gem(1 + i * 0.4, (i * 7) % 5)),
      r = new Run(l, WAYS[3].near);
    for (let t = 0; t < 42; t += 0.35) {
      r.pass(t);
      r.tap(Math.round(t / 0.35) % 5, t);
    }
    expect(starsOf(r.share)).toBe(0);
  });
});

describe('what is kept', () => {
  const b = (score: number, stars: number): Best => ({
    score,
    stars,
    hit: stars / 3,
    streak: score,
    at: score,
  });
  it('is the best of each thing, also of two copies', () => {
    expect(better(b(10, 3), b(20, 1))).toEqual({ score: 20, stars: 3, hit: 1, streak: 20, at: 20 });
    expect(together({ a: b(1, 1) }, { a: b(2, 0), c: b(3, 1) })).toEqual({
      a: { ...b(2, 1), hit: 1 / 3 },
      c: b(3, 1),
    });
  });
  it('and its words are in Spanish too', () =>
    expect(WAYS.flatMap((w) => [w.name, w.says]).filter((x) => !(x in ES))).toEqual([]));
});
describe('what has been played', () => {
  const b = (stars: number, at: number) => ({ score: 1, hit: 1, streak: 1, stars, at });
  it('is each work with each game, the last one first, with its best stars', () => {
    expect(
      played({
        beat: b(3, 99),
        'greensleeves:easy': b(3, 1),
        'greensleeves:hard': b(1, 5),
        'greensleeves:wind-gale': b(2, 9),
        'flute:canon:beat': b(0, 7),
      }).map((x) => [x.piece, x.game, x.stars, x.at]),
    ).toEqual([
      ['greensleeves', 'wind', 2, 9],
      ['flute:canon', 'rain', 0, 7],
      ['greensleeves', 'rain', 3, 5],
    ]);
  });
});

describe('with the instrument', () => {
  const gem = (at: number, midi: number, end = at): Gem => ({
    at,
    end,
    lane: 1,
    midi,
    d: 1,
    is: 'coming',
    held: 0,
  });
  it('counts the very note that has sounded, although its news comes late', () => {
    const l = [gem(1, 60), gem(1.3, 62), gem(3, 64)],
      r = new Run(l, 0.2, 1, [], 0.25);
    expect(r.pass(1.4)).toEqual([]);
    expect(r.strike(l[0], 1.02)?.how).toBe('perfect');
    expect(r.strike(l[0], 1.02)).toBeNull();
    expect(r.pass(1.8)).toEqual([l[1]]);
    expect(r.strike(l[1], 1.3)).toBeNull();
    expect([r.hits, r.gone]).toEqual([1, 1]);
  });
  it('forgives what got away, when it was the clock that was wrong', () => {
    const l = [gem(1, 60), gem(1.5, 62), gem(2, 64)],
      r = new Run(l, 0.2, 1, [], 0.25);
    expect(r.pass(2.1)).toHaveLength(2);
    r.back();
    expect(r.gone).toBe(0);
    r.strike(l[0], 1);
    r.strike(l[1], 1.5);
    expect(r.pass(1.6)).toEqual([]);
    expect([r.hits, r.gone, r.streak]).toEqual([2, 0, 2]);
  });
});
