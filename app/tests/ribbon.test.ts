import { describe, expect, it } from 'vitest';
import { ES } from '../src/core/es';
import { Book, LESSONS, lessonOf, written } from '../src/core/patterns';
import { onsets } from '../src/core/rhythm';
import { LIVES, Ribbon } from '../src/core/ribbon';

const play = (g: Ribbon, to: number, late = 0, skip = (_bar: number, _note: number) => false) => {
  for (let n = 0; n < to; n++)
    g.bar(n).notes.forEach((x, i) => {
      if (!skip(n, i)) g.down(x.at + late);
      g.pass(x.at + late);
    });
  g.pass(g.bar(to).from + 0.4);
};
const names = LESSONS.flatMap((l) => l.tunes.map((x) => x.name));
describe('the patterns', () => {
  it('fill their bars, and those of a tune do not sound the same', () => {
    for (const { meter, tunes } of LESSONS)
      for (const { name, of } of tunes) {
        const l = of.map((x) => written(x, meter));
        for (const r of l.flat())
          expect(
            r.bars[0].reduce((a, b) => a + b.d, 0),
            name,
          ).toBeCloseTo((meter[0] * 4) / meter[1]);
        expect(new Set(l.map((p) => p.map((r) => String(onsets(r))).join())).size, name).toBe(3);
      }
  });
  it('have long and short notes from the first level on', () => {
    for (const { name, of } of LESSONS[0].tunes)
      expect(new Set(of.flatMap((x) => [...x.replace(/[ |]/g, '')])).size, name).toBeGreaterThan(3);
  });
  it('are said in Spanish', () => {
    for (const x of names) expect(ES[x], x).toBeTruthy();
  });
  it('come all of them, one in each level, and every fourth level mixes the known ones', () => {
    const l = Array.from({ length: 20 }, (_, i) => lessonOf(i + 1));
    expect(l.filter((x) => x !== null)).toEqual(LESSONS.map((_, i) => i));
    expect([l[3], l[7], l[17]]).toEqual([null, null, null]);
    for (let k = 0; k < 20; k++) {
      const b = new Book(),
        known = [1, 2, 3].flatMap((n) => b.level(n).map((x) => x.of));
      // Nothing new in it: what was learnt
      for (const x of b.level(4)) expect(known).toContain(x.of);
    }
  });
  it('do not hurry: the hardest level is not quicker than the first one', () => {
    const b = new Book(),
      speeds = Array.from({ length: 40 }, (_, i) => b.level(i + 1)[0].speed);
    expect(Math.max(...speeds)).toBe(speeds[0]);
  });
});
describe('the ribbon of rhythms', () => {
  it('has bars that are full, one after another', () => {
    const g = new Ribbon();
    g.bar(300);
    g.bars.forEach((b, i) => {
      if (i) expect(b.from).toBeCloseTo(g.bars[i - 1].from + g.bars[i - 1].long);
    });
  });
  it('repeats each pattern, says how many times, and which one comes', () => {
    const g = new Ribbon();
    g.bar(13);
    // Two bars each: AABBABC
    expect(g.bars.slice(0, 14).map((b) => b.run)).toEqual([2, 0, 0, 0, 2, 0, 0, 0, 1, 0, 1, 0, 1, 0]);
    expect(g.bars[2].of).toBe(g.bars[0].of);
    expect(g.after(0)).toBe(g.bars[4].phrase);
    expect(g.after(13)).toBeNull();
  });
  it('is won by whoever is always as late as a slow device', () => {
    for (let k = 0; k < 20; k++) {
      const g = new Ribbon(Math.random, 'brisk');
      play(g, 240, 0.1);
      expect([g.lives, g.done]).toEqual([LIVES, 240]);
    }
  });
  it('forgives one slip in a bar', () => {
    const g = new Ribbon();
    play(g, 1, 0, (_, i) => i === 1);
    expect([g.lives, g.done, g.row, g.bars[0].won]).toEqual([LIVES, 1, 0, 'nearly']);
  });
  it('takes a life for two slips, and brings the phrase back before the next level', () => {
    const g = new Ribbon();
    play(g, 1, 0, (_, i) => i < 2);
    expect([g.lives, g.done, g.bars[0].won]).toEqual([LIVES - 1, 0, 'no']);
    g.bar(16);
    expect(g.bars.filter((b) => b.back).map((b) => b.n)).toEqual([14, 15]);
    expect(g.bars[14]).toMatchObject({ of: g.bars[0].of, level: 1, run: 1 });
    expect(g.bars[16].level).toBe(2);
  });
  it('does not forgive the only note of a bar', () => {
    const g = new Ribbon(() => 0);
    const long = g.bar(5);
    expect(long.notes.length).toBe(1);
    play(g, 6, 0, (n) => n === 5);
    expect([g.lives, long.won]).toEqual([LIVES - 1, 'no']);
  });
  it('begins with the level that is asked for', () => {
    expect(new Ribbon(Math.random, 'calm', 7).bar(0).level).toBe(7);
  });
  it('is not won by touching all the time', () => {
    const g = new Ribbon();
    for (let t = 0; t < g.bar(12).from; t += 0.11) {
      g.down(t);
      g.pass(t);
    }
    expect(g.lives).toBeLessThanOrEqual(0);
  });
  it('goes on from the bar that was there, after a rest, and with the same ones after it', () => {
    const g = new Ribbon();
    play(g, 3);
    const { from } = g.bar(3),
      then = g.bar(5).of;
    g.down(from);
    g.restart(3);
    expect(g.bar(3)).toMatchObject({ from, extra: 0 });
    expect(g.bar(3).notes.every((x) => !x.how)).toBe(true);
    expect(g.bar(5).of).toBe(then);
  });
});
