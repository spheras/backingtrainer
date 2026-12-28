import { describe, expect, it } from 'vitest';
import { cutsOf, dance, LEVELS, type Work } from '../src/core/dance';
import { Run } from '../src/core/hero';
import { LIVES, starsAt, Survival } from '../src/core/survive';

/** Sixteen bars of crotchets, with a band that plays the quavers, and a long note each four bars */
const solo: [number, number, number][] = Array.from({ length: 16 }, (_, b) =>
    b % 4 === 3
      ? ([[b * 4, 4, 72]] as [number, number, number][])
      : [0, 1, 2, 3].map((k): [number, number, number] => [b * 4 + k, 1, 67 + ((b + k * 2) % 7)]),
  ).flat(),
  work = (more: Partial<Work> = {}): Work => ({
    id: 'tune',
    solo,
    band: Array.from({ length: 128 }, (_, i) => i / 2),
    bars: Array.from({ length: 16 }, (_, i) => i * 4),
    beat: 1,
    end: 64,
    sec: (q) => q * 0.6,
    rate: 1,
    ...more,
  }),
  hand = (lane: number) => lane >> 1;

describe('the dance of the fingers', () => {
  it('has every note of the melody at any level, more beats at each one, and is always the same', () => {
    const l = LEVELS.map((_, i) => dance(work(), i));
    for (const g of l) expect(g.filter((x) => !x.beat).map((x) => x.midi)).toEqual(solo.map((n) => n[2]));
    const many = l.map((g) => g.length);
    expect(many[0]).toBeGreaterThan(solo.length);
    expect(many.at(-1)).toBeGreaterThan(solo.length * 2);
    expect([...many].sort((a, b) => a - b)).toEqual(many);
    expect(dance(work(), 5)).toEqual(l[5]);
    expect(dance(work({ id: 'another' }), 5)).not.toEqual(l[5]);
  });
  it('can be done with two fingers: none has to be in two places, nor taps while it holds', () => {
    for (const [i, x] of LEVELS.entries())
      for (const rate of [1, 0.75]) {
        const was = [-9, -9],
          till = [-9, -9];
        for (const g of dance(work({ rate }), i)) {
          const h = hand(g.lane);
          expect((g.at - was[h]) / rate).toBeGreaterThanOrEqual(x.hand * 0.9);
          expect(till[h]).toBeLessThan(g.at);
          was[h] = g.at;
          till[h] = g.end > g.at ? g.end : -9;
        }
      }
  });
  it('repeats its rhythm from one bar to the next, so that it can be learnt', () => {
    const bar = (n: number) =>
      dance(work(), 3)
        .filter((g) => g.at >= n * 2.4 - 0.01 && g.at < n * 2.4 + 2.39)
        .map((g) => (g.at - n * 2.4).toFixed(2));
    expect(new Set(bar(5))).toEqual(new Set(bar(6)));
  });
  it('counts its phrases after a first bar that is short', () => {
    expect(cutsOf({ bars: [0, 1, 5, 9, 13, 17, 21], end: 25 })).toEqual([0, 17]);
  });
});
describe('surviving', () => {
  /** Plays for so many seconds; `hit` says if one is hit, by its number */
  const play = (seconds: number, hit: (n: number, at: number) => boolean, more: Partial<Work> = {}) => {
    const s = new Survival(work(more)),
      r = new Run([], 0.12, 1, [], 0, false, s.tune),
      seen: [level: number, at: number][] = [];
    s.quick = true;
    let n = 0,
      turn = 0,
      t = -2;
    for (; t < seconds && s.lives; t += 0.02) {
      s.look(r, t, 5);
      if (s.at(t).n !== turn) {
        turn = s.at(t).n;
        s.clean();
      }
      for (const g of r.gems)
        if (g.is === 'coming' && Math.abs(g.at - t) < 0.0101 && hit(n++, t)) r.tap(g.lane, g.at);
      if (r.pass(t).length) s.fail(t);
      for (const x of r.told()) {
        if (x.is === 'level') seen.push([x.level, Math.round(t)]);
        if (x.is === 'phrase') s.whole(r.phrases[x.n].from);
      }
    }
    return { s, r, seen, t };
  };
  it('goes round for ever, two levels at once if nothing gets away, and then faster and faster', () => {
    const { s, r, seen } = play(200, () => true);
    // A turn is 38.4 s, too short to go up in the middle of it
    expect(seen.slice(0, 4).map((x) => x[0])).toEqual([3, 5, 6, 7]);
    expect(seen.slice(0, 3).map((x) => x[1])).toEqual([38, 77, 115]);
    expect(s.turns.slice(0, 3).map((x) => x.rate)).toEqual([1, 1, 1]);
    expect(s.turns[4].rate).toBeCloseTo(1.06);
    expect(s.turns.every((x, i, l) => !i || x.from === l[i - 1].to)).toBe(true);
    expect(s.lives).toBe(LIVES);
    expect(r.share).toBe(1);
    // What was played long ago is not kept
    expect(r.gems[0].at).toBeGreaterThan(170);
    expect(r.gems.map((g) => g.at)).toEqual(r.gems.map((g) => g.at).sort((a, b) => a - b));
  });
  it('ends when the lives do, and gives time to get in again after each one', () => {
    const { s, t } = play(200, (_, at) => at < 20);
    expect(s.lives).toBe(0);
    expect(t).toBeGreaterThan(20 + 4 * 1.5);
    expect(t).toBeLessThan(20 + 4 * 1.5 + 5);
  });
  it('gives a life back for a whole phrase, and never more than there were', () => {
    const { s } = play(30, (_, at) => at < 3 || at > 4);
    expect(s.lives).toBe(LIVES);
    expect(play(9, (_, at) => at < 3 || at > 4).s.lives).toBe(LIVES - 1);
  });
  it('goes up in the middle of a long work, and at the turn if it is short', () => {
    const long = play(60, (n) => n % 20 !== 0, { sec: (q) => q * 1.5 }).seen;
    expect(long[0][0]).toBe(2);
    expect(long[0][1]).toBe(48);
    const short = play(40, (n) => n % 60 !== 0, { sec: (q) => q * 0.3 }).seen;
    expect(short.map((x) => x[1])).toEqual([38]);
  });
  it('follows the page, which is clean again in each turn', () => {
    const { s } = play(37, () => true);
    expect(s.tune.filter((g) => g.is === 'hit').length).toBeGreaterThan(s.tune.length - 3);
    expect(s.phrases.filter((p) => p.won).length).toBe(4);
    expect(play(40, () => true).s.tune.filter((g) => g.is === 'hit').length).toBeLessThan(5);
    expect(s.sec(s.time(3, 7))).toBeCloseTo(7);
  });
  it('has its stars in the levels', () => expect([1, 3, 5, 7, 12].map(starsAt)).toEqual([0, 1, 2, 3, 3]));
});
