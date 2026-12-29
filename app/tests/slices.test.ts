import { describe, expect, it } from 'vitest';
import { FIGURES, levelOf, LIVES, Slices, TIMES } from '../src/core/slices';

const play = (g: Slices, to: number, late = 0, skip = (_: number) => false) => {
  for (let n = 0; n < to; n++)
    g.disc(n).notes.forEach((x, i) => {
      if (!skip(n * 100 + i)) g.down(x.at + late);
      g.pass(x.at + late);
    });
  const d = g.disc(to - 1);
  return g.pass(d.from + d.beat * TIMES + 0.5);
};
describe('the circles of rhythm', () => {
  it('are whole beats, and each figure comes in at its level, without two alike in a row', () => {
    for (const f of FIGURES) expect(f.cuts.reduce((a, b) => a + b)).toBeCloseTo(1);
    const g = new Slices('calm');
    g.disc(60);
    g.discs.forEach((d, i) => {
      if (!i) return;
      expect(d.of).not.toBe(g.discs[i - 1].of);
      expect(FIGURES.indexOf(d.of)).toBeLessThanOrEqual(levelOf(i));
      expect(d.from).toBeCloseTo(g.discs[i - 1].from + g.discs[i - 1].beat * TIMES);
    });
    expect(new Set(g.discs.map((d) => d.of)).size).toBe(FIGURES.length);
  });
  it('are all won by whoever is always as late as a slow device', () => {
    const g = new Slices('brisk');
    play(g, 40, 0.12);
    expect([g.lives, g.right, g.best]).toEqual([LIVES, 40, 40]);
  });
  it('forgive one time of the four, and take a life for two', () => {
    const g = new Slices('calm');
    expect(play(g, 1, 0, (k) => k === 0)).toHaveLength(1);
    expect([g.lives, g.right]).toEqual([LIVES, 1]);
    const h = new Slices('calm');
    play(h, 1, 0, (k) => k < 2);
    expect([h.lives, h.right, h.streak]).toEqual([LIVES - 1, 0, 0]);
  });
  it('are not won by touching all the time', () => {
    const g = new Slices('calm');
    g.disc(3);
    for (let t = 0; t < g.disc(4).from; t += 0.09) {
      g.down(t);
      g.pass(t);
    }
    expect(g.lives).toBeLessThan(LIVES - 1);
  });
  it('begin again from the one that was there, after a rest', () => {
    const g = new Slices('calm');
    play(g, 2);
    g.again(2, 100);
    expect(g.disc(2).from).toBe(100);
    expect(g.disc(3).notes[0].at).toBeCloseTo(100 + g.disc(2).beat * TIMES);
    expect(g.now(100.1)).toBe(2);
  });
});
