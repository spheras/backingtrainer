import { describe, expect, it } from 'vitest';
import { levelOf, LIVES, meterOf, Ribbon } from '../src/core/ribbon';

const play = (g: Ribbon, to: number, late = 0, skip = (_bar: number, _note: number) => false) => {
  for (let n = 0; n < to; n++)
    g.bar(n).notes.forEach((x, i) => {
      if (!skip(n, i)) g.down(x.at + late);
      g.pass(x.at + late);
    });
  g.pass(g.bar(to).from + 0.4);
};
describe('the ribbon of rhythms', () => {
  it('has bars that are full, one after another, in the time of their level', () => {
    const g = new Ribbon();
    g.bar(60);
    g.bars.forEach((b, i) => {
      expect(b.of.meter).toEqual(meterOf(levelOf(i)));
      expect(b.of.bars.flat().reduce((a, x) => a + x.d, 0)).toBeCloseTo((b.of.meter[0] * 4) / b.of.meter[1]);
      if (i) expect(b.from).toBeCloseTo(g.bars[i - 1].from + g.bars[i - 1].long);
    });
  });
  it('is won by whoever is always as late as a slow device', () => {
    for (let k = 0; k < 20; k++) {
      const g = new Ribbon();
      play(g, 40, 0.1);
      expect([g.lives, g.done]).toEqual([LIVES, 40]);
    }
  });
  it('forgives one slip in a bar, and for two it takes a life and brings the bar back', () => {
    const g = new Ribbon();
    play(g, 1, 0, (_, i) => i === 1);
    expect([g.lives, g.done, g.row, g.bars[0].won]).toEqual([LIVES, 1, 0, 'nearly']);
    const h = new Ribbon();
    play(h, 1, 0, (_, i) => i < 2);
    expect([h.lives, h.done, h.bars[0].won]).toEqual([LIVES - 1, 0, 'no']);
    h.bar(4);
    expect(h.bars.filter((b) => b.back).map((b) => b.of)).toEqual([h.bars[0].of]);
  });
  it('is not won by touching all the time', () => {
    const g = new Ribbon();
    for (let t = 0; t < g.bar(8).from; t += 0.11) {
      g.down(t);
      g.pass(t);
    }
    expect(g.lives).toBeLessThanOrEqual(0);
  });
  it('goes on from the bar that was there, after a rest', () => {
    const g = new Ribbon();
    play(g, 3);
    const from = g.bar(3).from;
    g.down(from);
    g.restart(3);
    expect(g.bar(3)).toMatchObject({ from, extra: 0 });
    expect(g.bar(3).notes.every((x) => !x.how)).toBe(true);
  });
});
