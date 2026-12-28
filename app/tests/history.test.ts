import { describe, expect, it } from 'vitest';
import { merge, rebuild, uidOf } from '../src/core/history';
import { applySession, newState } from '../src/core/practice';
import type { Session } from '../src/core/types';

let n = 0;
const s = (at: number, x: Partial<Session> = {}): Session => ({
  id: ++n,
  profile: 'a',
  piece: 'p',
  title: 'P',
  at,
  seconds: 60,
  rate: 0.8,
  from: 0,
  to: 9,
  completed: true,
  solo: false,
  loops: 0,
  ...x,
});
const told = (l: Session[]) => l.reduce(applySession, newState('a', 'p'));

describe('changing the past', () => {
  const l = [
    s(1),
    s(2, { rate: 1, rating: 'clean', accuracy: 0.97 }),
    s(3, { completed: false, seconds: 30 }),
  ];
  it('deleting one leaves the state as if it had never been', () => {
    for (const x of l) {
      const rest = l.filter((y) => y !== x);
      expect(rebuild(told(l), l, rest)).toEqual({ ...told(rest), rate: told(l).rate });
    }
    expect(rebuild(told(l), l, [])).toMatchObject({
      plays: 0,
      completed: 0,
      seconds: 0,
      best: 0,
      clean: 0,
      stars: 0,
    });
  });
  it('and putting it back leaves it as it was', () => {
    const rest = l.slice(1);
    expect(rebuild(rebuild(told(l), l, rest), rest, l)).toEqual(told(l));
  });
  it('editing changes the sums, not the choices of the player', () => {
    const st = { ...told(l), fav: true, rate: 0.65, heat: { 3: 4 }, loop: [1, 2] as [number, number] },
      after = l.map((x) => (x.id === l[0].id ? { ...x, seconds: 600 } : x)),
      r = rebuild(st, l, after);
    expect(r).toMatchObject({ seconds: 690, plays: 3, fav: true, rate: 0.65, heat: { 3: 4 }, loop: [1, 2] });
  });
  it('what a state knew that no session tells is not lost', () => {
    // As when somebody kept their state from before the sessions were kept
    const st = { ...told(l), plays: 13, completed: 12, seconds: 9000, stars: 3, clean: 1.1 };
    expect(rebuild(st, l, l.slice(0, 2))).toMatchObject({
      plays: 12,
      completed: 12,
      seconds: 8970,
      stars: 3,
      clean: 1.1,
    });
  });
  it('one that may only have been listened to counts for nothing until somebody says that it was played', () => {
    const x = s(7, { unsure: true, rate: 1 }),
      sure = { ...x, unsure: undefined, rating: 'clean' as const };
    expect(told([...l, x])).toEqual(told(l));
    expect(rebuild(told(l), [...l, x], [...l, sure])).toMatchObject({ plays: 4, completed: 3, clean: 1 });
  });
  it('the sessions of another profile are not mine', () =>
    expect(rebuild(told(l), l, [...l, s(9, { profile: 'b' })])).toEqual(told(l)));
});

describe('bringing a copy', () => {
  const here = [s(1), s(2)],
    old = here.map(({ id: _, ...x }) => ({ ...x, id: 77 }));
  it('an old copy, whose sessions have no name yet, doubles nothing', () => {
    expect(merge(here, old, [], [])).toEqual({ add: [], change: [], drop: [], same: 2 });
    expect(
      merge(
        here.map((x) => ({ ...x, uid: uidOf(x) })),
        old,
        [],
        [],
      ).same,
    ).toBe(2);
  });
  it('only what is new comes in, once, and with a number of its own', () => {
    const more = s(3, { id: here[0].id }),
      m = merge(here, [...old, more, more], [], []);
    expect(m.add).toEqual([{ ...more, id: undefined }].map(({ id: _, ...x }) => x));
  });
  it('a session moved to another day is still the same', () => {
    const moved = { ...here[0], uid: uidOf(here[0]), at: 99, edited: 5 };
    expect(merge([moved], old.slice(0, 1), [], [])).toMatchObject({ add: [], change: [], same: 1 });
    expect(merge(here, [moved], [], []).change).toEqual([{ ...moved, id: here[0].id }]);
  });
  it('of two changes, the last one', () => {
    const a = { ...here[0], uid: 'u', note: 'a', edited: 5 },
      b = { ...a, note: 'b', edited: 9 };
    expect(merge([a], [b], [], []).change[0].note).toBe('b');
    expect(merge([b], [a], [], [])).toMatchObject({ change: [], same: 1 });
  });
  it('what was deleted does not come back, and what was deleted there goes here too', () => {
    expect(merge(here.slice(1), old, [uidOf(here[0])], [])).toMatchObject({ add: [], same: 1 });
    expect(merge(here, [], [], [uidOf(here[1])]).drop).toEqual([here[1]]);
  });
});
