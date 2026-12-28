import { describe, expect, it } from 'vitest';
import { Climb, cutsOf, dance, LEVELS, type Work } from '../src/core/dance';
import { Run } from '../src/core/hero';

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
describe('the climb', () => {
  const play = (hit: (i: number) => boolean) => {
    const c = new Climb(work()),
      r = new Run(c.begin(), 0.12, 1, c.cuts, 0, false, c.tune),
      seen: number[] = [];
    let n = 0;
    for (let t = 0; t < 39; t += 0.02) {
      c.look(r, t, 2.5);
      for (const g of r.gems)
        if (g.is === 'coming' && Math.abs(g.at - t) < 0.0101 && hit(n++)) r.tap(g.lane, g.at);
      r.pass(t);
      for (const x of r.told()) if (x.is === 'level') seen.push(x.level);
    }
    return { c, r, seen };
  };
  it('goes up when all is well, and what comes is still in order and whole', () => {
    const { c, r, seen } = play(() => true);
    expect(seen).toEqual([3, 5, 6]);
    expect(c.top).toBe(5);
    expect(r.share).toBe(1);
    expect(r.gems.map((g) => g.at)).toEqual(r.gems.map((g) => g.at).sort((a, b) => a - b));
    expect(r.phrases.every((p) => p.won && p.all === p.hit)).toBe(true);
    // Whoever draws the score knows every note, and they are the very ones that are hit
    expect(r.gems.filter((g) => !g.beat).every((g) => r.tune.includes(g))).toBe(true);
    expect(r.tune.every((g) => g.is === 'hit')).toBe(true);
  });
  it('stays when it is hard enough', () => expect(play((i) => i % 4 !== 0).seen).toEqual([]));
});
