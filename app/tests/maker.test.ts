import { describe, expect, it } from 'vitest';
import COURSE from '../src/core/academy/course.json';
import { RHYTHM } from '../src/core/ladder';
import { Maker, Sure, type Order } from '../src/core/maker';
import { onsets } from '../src/core/rhythm';
import { Ribbon } from '../src/core/ribbon';

/** All the orders of the course, and one of each step */
const orders: [string, Order][] = [
  ...RHYTHM.map((r, i): [string, Order] => [r.title, { step: i + 1 }]),
  ...(COURSE.lessons as { id: string; steps: { practise?: Order }[] }[]).flatMap((l) =>
    l.steps.flatMap((s): [string, Order][] => (s.practise ? [[l.id, s.practise]] : [])),
  ),
];
const whole = (o: Order, times = 12) => {
  const m = new Maker(o);
  return { m, l: Array.from({ length: times }, (_, i) => m.level(i + 1)).flat() };
};
describe('exercises made on the spot', () => {
  it('have whole bars, and in each one as many notes as are struck', () => {
    expect(orders.length).toBeGreaterThan(40);
    for (const [name, o] of orders)
      for (const x of whole(o).l)
        for (const r of x.of) {
          expect(
            r.bars[0].reduce((a, b) => a + b.d, 0),
            name,
          ).toBeCloseTo((r.meter[0] * 4) / r.meter[1]);
          expect(onsets(r).length, name).toBeGreaterThan(0);
          if (o.notes) expect(r.on!.length, name).toBe(onsets(r).length);
        }
  });
  it('have what was asked for in every phrase, and nothing that was not learnt', () => {
    for (const { step } of RHYTHM.map((_, i) => ({ step: i + 1 }))) {
      const news = RHYTHM[step - 1].cells.map((c) => String(c.map(Math.abs)));
      if (!news.length) continue;
      for (const x of whole({ step }).l) {
        const all = x.of.map((r) => String(r.bars[0].map((b) => b.d))).join(',');
        expect(
          news.some((n) => all.includes(n)),
          `${RHYTHM[step - 1].title}: ${all}`,
        ).toBe(true);
      }
    }
    const lengths = new Set(
      whole({ step: 5 }).l.flatMap((x) => x.of.flatMap((r) => r.bars[0].map((b) => b.d))),
    );
    expect([...lengths].sort()).toEqual([0.5, 1, 1.5, 2, 4]);
  });
  it('repeat a phrase before changing it', () => {
    const [a, b, c, d] = new Maker({ step: 5 }).level(1);
    expect(a.of).toBe(b.of);
    expect(d.of).toBe(a.of);
    expect(c.of).not.toBe(a.of);
  });
  it('go often by the notes that are new, use only those that were given, and come home', () => {
    const notes = ['G4', 'A4', 'B4', 'C5', 'D5'],
      { l } = whole({ notes, fresh: ['C5'] }, 40),
      all = l.flatMap((x) => x.of.flatMap((r) => r.on!));
    expect(new Set(all)).toEqual(new Set(notes));
    expect(all.filter((n) => n === 'C5').length / all.length).toBeGreaterThan(0.27);
    expect(l[3].of.at(-1)!.on!.at(-1)).toBe('G4');
  });
  it('take the signature that their notes need', () =>
    expect(new Maker({ notes: ['D4', 'F#4', 'C#5'] }).key).toBe(2));
  it('are the music of whoever teaches, if they have written it', () => {
    const { l } = whole({ music: 'B4 B4 | B4:2 | B4:0.5 B4:0.5 B4 | r B4', meter: [2, 4] }, 1);
    expect(l.map((x) => x.of.map((r) => onsets(r).length))).toEqual([
      [2, 1],
      [2, 1],
      [3, 1],
      [3, 1],
    ]);
  });
  it('do not break with what nobody should have written', () => {
    for (const o of [
      {},
      { meter: [7, 8] },
      { figures: [[5]] },
      { figures: [[0.3]] },
      { step: 13, meter: [2, 4] },
    ])
      expect(whole(o as Order, 3).l.length).toBeGreaterThan(0);
  });
});
describe('practice', () => {
  const late = (g: Ribbon, n: number, miss: boolean) => {
    const b = g.bar(n);
    b.notes.forEach((x, i) => {
      if (!miss || i > 1) g.down(x.at);
      g.pass(x.at);
    });
    g.pass(g.bar(n + 1).from);
  };
  it('takes no lives, brings back what got away, and slows down; and goes up again', () => {
    const g = new Ribbon(Math.random, 'steady', 1, { from: new Maker({ step: 5 }), calm: true }),
      of = g.bar(0).phrase;
    late(g, 0, true);
    expect(g.bar(0).won).toBe('no');
    for (let n = 1; n < 30; n++) late(g, n, false);
    expect(g.lives).toBe(4);
    expect(g.bars.find((b) => b.back)?.phrase).toBe(of);
    const speeds = g.bars.map((b) => b.speed);
    expect(Math.min(...speeds)).toBeLessThan(60);
    expect(speeds.at(-1)).toBe(60);
  });
  it('is over when it comes out, and what does not come out takes away', () => {
    const s = new Sure(3);
    s.tell('no');
    s.tell('all');
    s.tell('all');
    s.tell('no');
    s.tell('nearly');
    expect([s.got, s.done]).toEqual([1.5, false]);
    s.tell('all');
    s.tell('all');
    expect(s.done).toBe(true);
    s.tell('no');
    expect(s.done).toBe(true);
  });
});
