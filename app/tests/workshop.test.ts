import { describe, expect, it } from 'vitest';
import { bars } from '../src/core/music';
import { RHYTHM } from '../src/core/ladder';
import { drawer, hasIn, made, ofTheDay, strandsOn, type Plan } from '../src/core/teaching';
import { plan } from '../src/core/lesson';
import type { Unit } from '../src/core/teachers';
import { awkward, filledIn, keyOf, lineFor, notesIn, orderId, orderIn, workshop } from '../src/core/workshop';

const long = (b: { d: number }[]) => b.reduce((a, x) => a + x.d, 0);
/** Every bar with its beats, and no figure that cannot be written */
function whole(id: string) {
  const o = orderIn(id)!;
  expect(o, id).not.toBeNull();
  expect(orderId(o)).toBe(id);
  const l = lineFor(o),
    all = bars(l.music),
    full = (l.meter![0] * 4) / l.meter![1];
  for (const b of all) expect(long(b), `${id}: ${l.music}`).toBeCloseTo(full);
  // A tie joins a note with itself
  all.flat().forEach((x, i, y) => x.tie && expect(y[i + 1]?.n, `${id}: ${l.music}`).toBe(x.n));
  const d = workshop(o);
  expect(d.info.bars).toBe(all.length);
  expect(d.info.solo!.every((n) => Number.isFinite(n[2]))).toBe(true);
  expect(d.xml).toContain('<score-partwise');
  return { l, all, d };
}
describe('exercises made on the spot', () => {
  it('have an id that is their recipe, and nothing else is one', () => {
    for (const id of ['x.change.B4-C5.legato', 'x.hold.Fs4.swell', 'x.tune.G4-A4-B4.3.217']) whole(id);
    for (const id of [
      'x.change.B4.legato',
      'x.change.B4-C5.loud',
      'x.change.B4-C5.legato.3',
      'x.tune.G4-A4-B4.3',
      'x.tune.G4-A4-B4.99.1',
      'x.change.H4-C5.legato',
      'x.scale.G.major.1.legato',
    ])
      expect(orderIn(id), id).toBeNull();
  });
  it('are whole bars, with every tool and every way', () => {
    for (const how of ['short', 'long', 'swell', 'fade']) whole(`x.hold.G4-A4-B4.${how}`);
    for (const how of ['legato', 'tongued']) {
      whole(`x.change.C5-D5.${how}`);
      whole(`x.change.E4-Fs4-G4.${how}`);
      whole(`x.leap.G4-D5-G5.${how}`);
    }
    for (const how of ['crotchets', 'quavers', 'mixed', 'staccato', 'triplets', 'semiquavers'])
      whole(`x.tongue.G4-A4.${how}`);
    for (let n = 3; n <= 16; n++) {
      const notes = Array.from({ length: n }, (_, i) => ['G4', 'A4', 'B4', 'C5', 'D5'][i % 5]).join('-');
      whole(`x.rhythms.${notes}.all`);
      whole(`x.rhythms.${notes}.slow`);
    }
  });
  it('use each step of the training, with the notes that are given and no other, and come home', () => {
    for (let k = 1; k <= RHYTHM.length; k++)
      for (const tool of ['figure', 'tune'])
        for (const seed of [1, 77, 4021]) {
          const { d } = whole(`x.${tool}.G4-A4-B4-C5-D5.${k}.${seed}`),
            midis = new Set(d.info.solo!.map((n) => n[2]));
          expect([...midis].every((m) => [67, 69, 71, 72, 74].includes(m))).toBe(true);
          expect(d.info.solo!.at(-1)![2]).toBe(67);
        }
  });
  it('take the signature that leaves fewest signs', () => {
    expect(keyOf(['G4', 'A4', 'B4'])).toBe(0);
    expect(keyOf(['E4', 'F#4', 'G4'])).toBe(1);
    expect(keyOf(['A4', 'Bb4'])).toBe(-1);
    expect(keyOf(['D4', 'F#4', 'C#5'])).toBe(2);
  });
  it('are the same for ever, and another with another number', () => {
    const of = (seed: number) => lineFor(orderIn(`x.tune.G4-A4-B4-C5-D5.4.${seed}`)!).music;
    expect(of(5)).toBe(of(5));
    expect(of(5)).not.toBe(of(6));
  });
});
describe('what is looked for on the day', () => {
  const has = { new: ['B4', 'C5'], known: ['G4', 'A4', 'B4', 'C5'], hard: ['G4', 'B4', 'E4', 'F#4', 'G4'] };
  it('takes the place of its word', () => {
    expect(filledIn('x.change.new.legato', has, 3)).toBe('x.change.B4-C5.legato');
    expect(filledIn('x.tune.known.2', has, 3)).toBe('x.tune.G4-A4-B4-C5.2.3');
    expect(filledIn('x.change.hard.legato', has, 3)).toBe('x.change.B4-E4.legato');
    expect(filledIn('x.rhythms.hard.all', has, 3)).toBe('x.rhythms.G4-B4-E4-Fs4-G4.all');
    expect(filledIn('x.scale.G.major.1.legato', has, 3)).toBe('x.scale.G.major.1.legato');
    expect(filledIn('x.rhythms.hard.all', { ...has, hard: [] }, 3)).toBeNull();
  });
  it('finds the two notes that are furthest apart', () =>
    expect(awkward(['G4', 'A4', 'A4', 'E5'])).toEqual(['A4', 'E5']));
  it('comes out of the notes that have been taught', () => {
    // B; then A and G; then C, alone
    expect(hasIn([[71], [69, 67]])).toMatchObject({ new: ['G4', 'A4'], known: ['G4', 'A4', 'B4'] });
    expect(hasIn([[71], [69, 67], [72], []]).new).toEqual(['C5', 'B4']);
    const wide = hasIn([[62, 64, 65, 66, 67, 69, 70, 71, 72, 74, 76, 77, 78, 79], [73]]);
    expect(wide.known.length).toBeLessThanOrEqual(8);
    expect(wide.known).toContain('C#5');
    // With the highest notes just learnt, every other day is for those in the middle; and what was played yesterday counts today
    const high = [
        [60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81, 83, 84],
        [86, 88, 89],
      ],
      [one, two] = [0, 1].map((d) => hasIn(high, [], d));
    expect(one.known).toContain('F6');
    expect(two.known).not.toContain('D6');
    expect(two.known[0]).toBe('C5');
    const [a, b] = [one, two].map((h) => made(['x.tune.known.2'], h, 9)[0]);
    expect([a.other, b.other]).toEqual([b.mark, a.mark]);
  });
  it('reads the notes of some bars out of a score', () => {
    const { d } = whole('x.change.E4-Fs4.legato');
    expect(notesIn(d.xml, [0, 1])).toEqual(['E4', 'F#4', 'E4', 'F#4']);
  });
});
describe('how a teacher gives a class', () => {
  const p: Plan = {
      strands: ['breath', 'sound', 'fingers', 'reading'].map((id) => ({ id, title: id, why: id })),
      week: [
        ['breath', 'sound'],
        ['sound', 'fingers'],
        ['breath', 'reading'],
      ],
    },
    unit = (id: string, practice?: Unit['practice']) => ({ id, practice }) as Unit;
  it('shares the strands out among the days of the week, and goes round', () => {
    const on = (n: number) => strandsOn(p, {}, n).map((s) => s.id);
    expect([on(1), on(2), on(3), on(4)]).toEqual([
      ['breath', 'sound'],
      ['sound', 'fingers'],
      ['breath', 'reading'],
      ['breath', 'sound'],
    ]);
    expect(strandsOn(p, { week: [['fingers']] }, 2).map((s) => s.id)).toEqual(['fingers']);
    expect(strandsOn({ strands: p.strands }, {}, 2)).toHaveLength(4);
  });
  it('goes on with what the units before say, if this one says nothing', () => {
    const l = [unit('a', { breath: ['x.hold.B4.long'] }), unit('b', { sound: ['x'] }), unit('c')];
    expect(drawer(l, l[2], 'breath')).toEqual(['x.hold.B4.long']);
    expect(drawer(l, l[0], 'sound')).toEqual([]);
  });
  it('gives the one that has been played least, whatever its number was', () => {
    const l = made(['x.tune.known.2', 'x.change.new.legato'], hasIn([[67, 69, 71]]), 9);
    expect(l.map((m) => m.mark)).toEqual(['x.tune.G4-A4-B4.2', 'x.change.G4-A4.legato']);
    const states = { 'x.tune.G4-A4-B4.2.8': { completed: 1, last: 5 } } as never;
    expect(ofTheDay(l, states)).toBe('x.change.G4-A4.legato');
  });
  it('fits in the minutes there are, and does not hurry', () => {
    const turns = ['breath', 'sound', 'fingers', 'reading'].map((strand) => ({
        strand,
        piece: 'x',
        share: 1,
      })),
      parts = { sound: 'a', technique: 'b', work: 'w', study: 's', friend: 'f' };
    const s = plan(30, parts, undefined, turns);
    expect(s.map((x) => x.strand ?? x.kind)).toEqual([
      'breath',
      'sound',
      'fingers',
      'reading',
      'study',
      'work',
      'friend',
    ]);
    expect(s.reduce((a, x) => a + x.minutes, 0)).toBe(30);
    expect(plan(8, parts, undefined, turns).filter((x) => x.strand).length).toBeLessThan(4);
    expect(plan(30, parts).map((x) => x.kind)).toContain('sound');
  });
});
