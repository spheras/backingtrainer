import { describe, expect, it } from 'vitest';
import { drawn, gained, scored, type Trial, type TrialPart } from '../src/core/trial';
import type { Rating, Session } from '../src/core/types';

const played = (piece: string, at: number, rating: Rating, x: Partial<Session> = {}): Session => ({
  profile: 'p',
  piece,
  title: piece,
  at,
  seconds: 30,
  rate: 1,
  from: 0,
  to: 7,
  completed: true,
  solo: false,
  loops: 0,
  rating,
  ...x,
});
const parts: TrialPart[] = [
  { title: 'Scales', says: '', of: ['a', 'b', 'c'], draw: 2, marks: 60 },
  { title: 'At sight', says: '', of: ['x'], marks: 40, once: true },
];
describe('the exam of playing', () => {
  it('draws different things, and leaves out what cannot be made', () => {
    const l = drawn(
      parts,
      (id) => (id === 'b' ? null : `${id}!`),
      () => 0.99,
    );
    expect(l).toEqual([['c!', 'a!'], ['x!']]);
    expect(drawn(parts, () => null)).toEqual([[], []]);
  });
  it('counts the best of the first three times, and only the first one at sight', () => {
    const l = [
      played('a', 5, 'clean'),
      played('a', 11, 'lost'),
      played('a', 12, 'some'),
      played('a', 13, 'some', { solo: true }),
      played('a', 14, 'lost', { completed: false }),
      played('a', 15, 'some'),
      played('a', 16, 'clean'),
    ];
    expect(gained('a', 10, l)).toBe(0.7);
    expect(gained('a', 10, l, true)).toBe(0.35);
    expect(gained('b', 10, l)).toBeNull();
    // Nobody has said that it was played
    expect(gained('a', 1, [played('a', 2, 'clean', { unsure: true })])).toBeNull();
  });
  it('is marked with what is heard, when it is heard', () => {
    const heard = { ok: 30, wrong: 10, missing: 0, doubt: 0 },
      s = played('a', 11, 'clean', {
        takes: [{ whole: true, heard, rate: 1 }] as unknown as Session['takes'],
      });
    expect(gained('a', 10, [s])).toBe(0.5);
  });
  it('adds up, and is over when everything has been played', () => {
    const t: Trial = { unit: 'u', at: 10, picks: [['a', 'b'], ['x']] },
      l = [played('a', 11, 'clean'), played('b', 12, 'some')];
    expect(scored(parts, t, l)).toMatchObject({ total: 51, whole: false });
    expect(scored(parts, t, [...l, played('x', 13, 'some')])).toMatchObject({ total: 79, whole: true });
  });
});
