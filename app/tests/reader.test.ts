import { describe, expect, it } from 'vitest';
import { InTime, stretch, Waiting, type Sign } from '../src/core/reader';

const page = (n: number, each = 0.5): Sign[] =>
  Array.from({ length: n }, (_, i) => ({ q: i, at: i * each, long: each, pc: i % 12 }));
describe('a score that is read with a finger', () => {
  it('judges the rhythm without the delay that all the touches have', () => {
    const x = new InTime(page(8), false);
    for (let i = 0; i < 8; i++) if (i !== 3) x.down(i * 0.5 + 0.11);
    const r = x.end();
    expect([r.ok, r.of, r.extra, r.bad]).toEqual([7, 8, 0, [3]]);
    expect(r.late).toBeCloseTo(0.11, 1);
  });
  it('says which came too soon or too late: they are not right, but neither are they one too many', () => {
    const x = new InTime(page(8, 1), false);
    for (let i = 0; i < 8; i++) x.down(i + (i === 2 ? -0.3 : i === 5 ? 0.34 : 0));
    const r = x.end();
    expect(r).toMatchObject({ ok: 6, of: 8, extra: 0, rushed: 1, dragged: 1, bad: [2, 5] });
    expect([r.how[2], r.how[5]]).toEqual(['off', 'off']);
  });
  it('only counts what was reached', () => {
    const x = new InTime(page(8), false);
    for (let i = 0; i < 4; i++) x.down(i * 0.5);
    expect(x.end(1.9)).toMatchObject({ ok: 4, of: 4, bad: [] });
    expect(x.end(1.9).how.slice(4)).toEqual(['', '', '', '']);
  });
  it('asks for the key too, when it is about notes', () => {
    const x = new InTime(page(6), true);
    for (let i = 0; i < 6; i++) x.down(i * 0.5, i === 2 ? 9 : i);
    expect(x.end()).toMatchObject({ ok: 5, of: 6, bad: [2] });
  });
  it('waits for each note, and tells how many were read in a minute', () => {
    const x = new Waiting(page(5));
    let t = 10;
    for (let i = 0; i < 5; i++) {
      if (i === 1) expect(x.down(t, 7)).toBe(false);
      expect(x.down(t, i)).toBe(true);
      t += 2;
    }
    expect(x.over && x.whole).toBe(true);
    const r = x.end();
    expect(r).toMatchObject({ ok: 4, of: 5, bad: [1] });
    expect(r.pace).toBeCloseTo(30);
  });
  it('does not count the time of whoever goes to open the door', () => {
    const x = new Waiting(page(3));
    x.down(1, 0);
    x.down(3, 1);
    x.down(103, 2);
    expect(x.end().pace).toBeCloseTo(120 / 14);
  });
  it('finds the bars that resisted, together and few', () => {
    const bars = Array.from({ length: 10 }, (_, i) => ({ id: `${i}`, i, q: i * 4, end: i * 4 + 4 }));
    expect(stretch(bars as never, [])).toBeNull();
    expect(stretch(bars as never, [1, 20, 21, 29])).toEqual([5, 7]);
    expect(stretch(bars as never, [9])).toEqual([2, 2]);
  });
});
