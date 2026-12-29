import { describe, expect, it } from 'vitest';
import {
  aimAt,
  begins,
  beside,
  daysOn,
  drop,
  G,
  going,
  move,
  NONE,
  notYet,
  open,
  pick,
  propose,
  ripe,
  stepOf,
  type Growth,
  type Known,
  type Thread,
} from '../src/core/growth';

const course = ['head', 'three', 'break', 'low', 'octave', 'scales'].map((id) => ({ id })),
  step = (id: string, from: string) => ({
    id,
    from,
    title: id,
    aim: '',
    sign: '',
    practice: [`x.long.${id}`],
  }),
  sound: Thread = {
    id: 'long',
    strand: 'sound',
    title: 'A steady sound',
    why: '',
    sides: ['high', 'low'],
    steps: [step('four', 'three'), step('eight', 'low'), step('high', 'octave')],
  },
  scales: Thread = {
    id: 'scales',
    strand: 'keys',
    title: 'Scales',
    why: '',
    sides: ['keys'],
    steps: [step('five', 'three'), step('octave', 'scales')],
  },
  waves: Thread = {
    id: 'waves',
    strand: 'sound',
    title: 'Vibrato',
    why: '',
    steps: [step('slow', 'low')],
  },
  DAY = 864e5,
  T0 = new Date(2026, 11, 1, 12).getTime(),
  known = (unit: string, x: Partial<Known> = {}): Known => ({
    course,
    unit,
    today: 100,
    topics: [],
    last: {},
    ...x,
  });
const topic = (id: 'high' | 'keys') => ({
  id,
  how: 'stuck' as const,
  right: 0.5,
  before: null,
  trail: [],
  at: [],
});

describe('the step of a thread', () => {
  it('is open once its notes have been taught', () => {
    expect(open(sound.steps[1], course, 'break')).toBe(false);
    expect(open(sound.steps[1], course, 'low')).toBe(true);
    expect(open(step('x', 'gone'), course, 'scales')).toBe(false);
  });
  it('begins where the course was a unit ago', () => {
    expect(begins(sound, course, 'head')).toBeNull();
    expect(begins(sound, course, 'three')?.id).toBe('four');
    expect(begins(sound, course, 'low')?.id).toBe('four');
    expect(begins(sound, course, 'octave')?.id).toBe('eight');
  });
  it('is one’s own, wherever the course is', () => {
    const g: Growth = { at: { long: { step: 'four', since: 1 } }, goals: [] };
    expect(stepOf(sound, g, course, 'scales')?.id).toBe('four');
    // It went ahead of the course: there it waits
    expect(stepOf(sound, { ...g, at: { long: { step: 'high', since: 1 } } }, course, 'low')).toBeNull();
    // A step that the teacher has taken away
    expect(stepOf(sound, { ...g, at: { long: { step: 'old', since: 1 } } }, course, 'three')?.id).toBe(
      'four',
    );
  });
  it('goes on, goes back and gets to its end', () => {
    let g = move(aimAt(NONE, 'long', 5), sound, sound.steps[0], 1, 9);
    expect(g).toMatchObject({ at: { long: { step: 'eight', since: 9 } }, goals: [] });
    g = move(g, sound, sound.steps[1], -1, 10);
    expect(g.at.long.step).toBe('four');
    expect(move(g, sound, sound.steps[0], -1, 11)).toBe(g);
    g = move(g, sound, sound.steps[2], 1, 12);
    expect(g.at.long.over).toBe(true);
    expect(stepOf(sound, g, course, 'scales')).toBeNull();
    expect(beside(sound, sound.steps[0], 1)?.id).toBe('eight');
  });
});

describe('when to ask whether a step is over', () => {
  const s = (day: number, right: number | null, piece = 'x.a', completed = true) => ({
      piece,
      at: T0 + day * DAY,
      completed,
      right,
    }),
    d0 = Math.min(
      ...daysOn(
        [s(0, 1)],
        () => true,
        (x) => x.right,
        0,
      ).map((x) => x.day),
    ),
    on = (l: ReturnType<typeof s>[], since = d0) =>
      daysOn(
        l,
        (p) => p === 'x.a',
        (x) => x.right,
        since,
      );
  it('counts days, and each one by its best', () => {
    const l = on([s(0, 0.4), s(0, 0.9), s(1, null), s(2, 0.7, 'other'), s(3, 1, 'x.a', false)]);
    expect(l.map((x) => x.right)).toEqual([0.9, null]);
    expect(on([s(0, 1), s(4, 1)], d0 + 2)).toHaveLength(1);
  });
  it('five days, the last two of them not wrong', () => {
    const good = on([0, 1, 2, 3, 4].map((d) => s(d, 0.95)));
    expect(ripe(good, d0 + 4)).toBe(true);
    expect(ripe(good.slice(1), d0 + 4)).toBe(false);
    expect(ripe(on([s(0, 1), s(1, 1), s(2, 1), s(3, 1), s(4, 0.5)]), d0 + 4)).toBe(false);
    // Nobody was listening, and nobody said anything: it is asked all the same
    expect(ripe(on([0, 1, 2, 3, 4].map((d) => s(d, null))), d0 + 4)).toBe(true);
  });
  it('after “not yet”, a week without asking', () => {
    const l = on([0, 1, 2, 3, 4].map((d) => s(d, 1))),
      g = notYet(NONE, sound, sound.steps[0], d0 + 4);
    expect(ripe(l, d0 + 5, g.at.long)).toBe(false);
    expect(ripe(l, d0 + 4 + G.wait, g.at.long)).toBe(true);
  });
});

describe('what is worth looking after', () => {
  const all = [sound, waves, scales];
  it('what resists comes first, and says why', () => {
    const l = propose(all, NONE, known('scales', { topics: [topic('keys')] }));
    expect(l[0].thread.id).toBe('scales');
    expect(l[0].because).toEqual({ is: 'side', side: 'keys' });
  });
  it('then what the course left behind, and what has been left alone', () => {
    const g: Growth = { at: { long: { step: 'four', since: 1 } }, goals: [] },
      l = propose(all, g, known('scales', { last: { long: 99, waves: 60, scales: 99 } }));
    expect(l.map((x) => x.because.is)).toEqual(['behind', 'alone', 'turn']);
  });
  it('one of each strand, and two at the most', () => {
    const l = propose(all, NONE, known('scales'));
    expect(pick(l).map((x) => x.thread.strand)).toEqual(['sound', 'keys']);
    expect(pick(l, [sound]).map((x) => x.thread.id)).toEqual(['scales']);
  });
  it('nothing that cannot be done yet, nor what was put aside', () => {
    expect(propose(all, NONE, known('head'))).toEqual([]);
    const g = drop(aimAt(NONE, 'long', 100), 'long', 100);
    expect(g.goals).toEqual([]);
    expect(propose([sound], g, known('scales'))).toEqual([]);
    expect(propose([sound], g, known('scales', { today: 100 + G.wait }))).toHaveLength(1);
  });
  it('a goal lasts its weeks, and there are never more than two', () => {
    let g = aimAt(aimAt(aimAt(NONE, 'a', 1), 'b', 2), 'c', 3);
    expect(g.goals.map((x) => x.thread)).toEqual(['b', 'c']);
    expect(going(g, 2 + G.weeks, () => true).map((x) => x.thread)).toEqual(['c']);
    expect(going(g, 4, (x) => x !== 'b').map((x) => x.thread)).toEqual(['c']);
    g = { ...g, on: false };
    expect(going(g, 4, () => true)).toEqual([]);
  });
});
