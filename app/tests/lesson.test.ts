import { describe, expect, it } from 'vitest';
import type { Unit } from '../src/core/teachers';
import { sights } from '../src/core/brief';
import {
  current,
  decide,
  enough,
  freshest,
  handed,
  homework,
  mastered,
  placed,
  plan,
  progress,
  study,
  type Outcome,
} from '../src/core/lesson';
import { newState } from '../src/core/practice';
import { choose, shapes } from '../src/core/speech';
import type { Life } from '../src/core/tutor';

const all = { sound: 's', technique: 't', study: 'e', work: 'w', friend: 'f' };
const kinds = (m: number, p = {}) => plan(m, { ...all, ...p }).map((s) => s.kind);
const st = (id: string, x = {}) => ({ ...newState('p', id), ...x });
const life = (now: Life['now']) => ({ now }) as Life;
const U = (id: string, level: Unit['level'] = 3): Unit => ({
  id,
  level,
  title: id,
  aim: '',
  listen: '',
  sound: [`${id}-s`],
  technique: [`${id}-t1`, `${id}-t2`],
  studies: [`${id}-e1`, `${id}-e2`],
  works: [`${id}-w1`, `${id}-w2`],
});
const there = () => true;

describe('the class of a day', () => {
  it('adds up to the minutes there are, and the work has the most of them', () => {
    for (const m of [10, 20, 30, 45, 60])
      for (const p of [{}, { friend: undefined }, { study: undefined }, { work: undefined }]) {
        const l = plan(m, { ...all, ...p });
        expect(l.reduce((a, s) => a + s.minutes, 0)).toBe(m);
        expect(Math.min(...l.map((s) => s.minutes))).toBeGreaterThanOrEqual(2);
        const w = l.find((s) => s.kind === 'work');
        if (w) expect(w.minutes).toBe(Math.max(...l.map((s) => s.minutes)));
      }
  });
  it('with little time, few things; always sound first and an old friend last', () => {
    expect(kinds(10)).toEqual(['sound', 'work']);
    expect(kinds(20)).toEqual(['sound', 'technique', 'work', 'friend']);
    expect(kinds(20, { friend: undefined })).toEqual(['sound', 'technique', 'study', 'work']);
    expect(kinds(30)).toEqual(['sound', 'technique', 'study', 'work', 'friend']);
    expect(plan(30, {})).toEqual([]);
  });
  it('a step is done with most of its time, or once through if it is an exercise', () => {
    const s = { piece: 'x', minutes: 10 };
    expect(enough({ ...s, kind: 'work' }, 300, 1)).toBe(false);
    expect(enough({ ...s, kind: 'work' }, 370, 0)).toBe(true);
    expect(enough({ ...s, kind: 'sound' }, 60, 1)).toBe(true);
    expect(enough({ ...s, kind: 'sound' }, 60, 0)).toBe(false);
  });
  it('exercises take turns', () => {
    expect(freshest(['a', 'b', 'c'], { a: st('a', { completed: 2 }), b: st('b', { completed: 1 }) })).toBe(
      'c',
    );
    expect(
      freshest(['a', 'b'], { a: st('a', { completed: 1, last: 9 }), b: st('b', { completed: 1, last: 5 }) }),
    ).toBe('b');
    expect(freshest([], {})).toBeUndefined();
  });
});

describe('the course', () => {
  const course = [U('a', 1), U('b', 2), U('c', 3), U('d', 3)];
  it('begins at the level of the student', () => {
    expect([1, 2, 3, 5].map((n) => placed(course, n))).toEqual(['a', 'b', 'c', 'd']);
  });
  it('a unit is over with two exercises, a study and a work', () => {
    const u = course[2],
      states = {
        'c-s': st('c-s', { completed: 1 }),
        'c-t1': st('c-t1', { completed: 1 }),
        'c-e2': st('c-e2', { clean: 0.8 }),
      };
    expect(progress(u, {}, {}, there).part).toBe(0);
    const half = progress(u, {}, states, there);
    expect(half).toMatchObject({ warm: [2, 2], study: [1, 1], work: [0, 1], whole: false });
    expect(half.part).toBeCloseTo(0.5);
    expect(progress(u, { 'c-w1': life('learnt') }, states, there)).toMatchObject({ part: 1, whole: true });
  });
  it('without the library of the studies, they are not asked for', () => {
    const p = progress(course[2], {}, {}, (id) => !id.includes('-e'));
    expect(p.study).toEqual([0, 0]);
  });
  it('goes on to the next one that is not known, and has an end', () => {
    const known = new Set(['c']),
      over = (u: Unit) => known.has(u.id);
    expect(current(course, 'b', over)?.id).toBe('b');
    expect(current(course, 'c', over)?.id).toBe('d');
    expect(current(course, 'gone', over)?.id).toBe('a');
    known.add('d');
    expect(current(course, 'c', over)).toBeNull();
  });
  it('stays with the study that was begun', () => {
    const u = course[0];
    expect(study(u, {}, {}, there)).toBe('a-e1');
    expect(study(u, { 'a-e2': life('working') }, {}, there)).toBe('a-e2');
    expect(study(u, { 'a-e1': life('learnt') }, {}, there)).toBe('a-e2');
    expect(mastered('x', {}, { x: st('x', { clean: 0.85 }) })).toBe(false);
  });
});

describe('the mouth', () => {
  it('opens with the vowels and closes with m, b and p', () => {
    expect(shapes('mapa').map((s) => s.shape)).toEqual(['rest', 'a', 'rest', 'a']);
    expect(shapes('¡Qué bien oírte!').at(-1)!.shape).toBe('rest');
    expect(shapes('Ó')).toMatchObject([{ shape: 'o', at: 0 }]);
    expect(shapes('')).toEqual([]);
  });
  it('takes as long as somebody speaking', () => {
    const s = 'Lo que has estudiado se asienta mientras duermes. Hasta mañana.',
      ms = shapes(s).reduce((a, x) => a + x.ms, 0);
    expect(ms / s.length).toBeGreaterThan(45);
    expect(ms / s.length).toBeLessThan(110);
  });
  it('looks for a voice in the language, and one like that of who speaks', () => {
    const v = (name: string, lang: string) => ({ name, lang, default: false }),
      l = [v('Pablo', 'es-ES'), v('Helena', 'es-ES'), v('Sabina', 'es-MX'), v('Zira', 'en-US')];
    expect(choose(l, 'es', 'es-ES', 'woman')?.name).toBe('Helena');
    expect(choose(l, 'es', 'es-MX', 'woman')?.name).toBe('Sabina');
    expect(choose(l, 'en')?.name).toBe('Zira');
    expect(choose(l, 'fr')).toBeNull();
    // The head of the academy is a man
    expect(choose(l, 'es', 'es-ES', 'man')?.name).toBe('Pablo');
    expect(choose(l, 'en', '', 'man')?.name).toBe('Zira');
  });
});

describe('what she decides after each time', () => {
  const o = (x: Partial<Outcome>) =>
    decide({ rating: 'some', rate: 0.8, times: 1, seconds: 60, room: 600, hard: null, drill: false, ...x });
  it('clean and slow is played faster; clean at its speed, or an exercise, is over', () => {
    expect(o({ rating: 'clean' })).toMatchObject({ do: 'again', why: 'faster' });
    expect((o({ rating: 'clean' }) as { rate: number }).rate).toBeGreaterThan(0.8);
    expect(o({ rating: 'clean', rate: 1 })).toEqual({ do: 'on' });
    expect(o({ rating: 'clean', drill: true })).toEqual({ do: 'on' });
  });
  it('with slips, only the bars where it gets stuck, if they are known', () => {
    expect(o({ hard: [4, 6] })).toEqual({ do: 'bars', bars: [4, 6], rate: 0.8 });
    expect(o({ hard: [4, 6], rate: 1 })).toMatchObject({ rate: 0.9 });
    expect(o({})).toEqual({ do: 'again', rate: 0.8, why: 'same' });
  });
  it('lost, it goes slower, and never below half', () => {
    expect(o({ rating: 'lost' })).toMatchObject({ do: 'again', why: 'slower' });
    expect((o({ rating: 'lost' }) as { rate: number }).rate).toBeLessThan(0.8);
    expect(o({ rating: 'lost', rate: 0.5 })).toMatchObject({ rate: 0.5 });
    expect(o({ rating: 'lost', times: 2, hard: [0, 1] })).toMatchObject({ do: 'bars' });
  });
  it('nobody is kept on the same thing for ever', () => {
    for (const rating of ['clean', 'some', 'lost'] as const) {
      expect(o({ rating, times: 3 })).toEqual({ do: 'on' });
      expect(o({ rating, times: 2, seconds: 700 })).toEqual({ do: 'on' });
    }
  });
});

describe('homework', () => {
  const steps = plan(30, all),
    none = () => null;
  it('is what did not come out: the passage of the work first, and two things at most', () => {
    const last = {
      w: { rating: 'some', rate: 1 },
      e: { rating: 'lost', rate: 0.4 },
      t: { rating: 'some', rate: 0.7 },
    } as const;
    expect(homework(steps, last, (p) => (p === 'w' ? [3, 5] : null), 7)).toEqual([
      { piece: 'w', bars: [3, 5], rate: 0.8, at: 7 },
      { piece: 'e', rate: 0.5, at: 7 },
    ]);
  });
  it('there is none if all of it came out, nor of what was not played', () => {
    expect(homework(steps, { w: { rating: 'clean', rate: 1 } }, () => [3, 5], 7)).toEqual([]);
    expect(homework(steps, {}, () => [3, 5], 7)).toEqual([]);
    expect(homework(steps, { t: { rate: 1 } }, none, 7)).toEqual([]);
  });
  it('is done with a minute on it, after it was given', () => {
    const x = { piece: 'w', rate: 0.8, at: 100 },
      s = (at: number, seconds: number, piece = 'w') => ({ piece, at, seconds });
    expect(handed(x, [s(50, 300), s(150, 40), s(160, 90, 't')])).toBe(false);
    expect(handed(x, [s(150, 40), s(170, 25)])).toBe(true);
  });
});

describe('what there is to see before the first note', () => {
  const piece = (solo: [number, number, number][], keyName = 'C major') =>
    sights(
      { solo, keyName, map: [] } as never,
      (q) => Math.floor(q / 4) + 1,
      null,
      (q) => q * 0.5,
    );
  const kindsOf = (l: { k: string }[]) => l.map((x) => x.k);
  it('says nothing if there is nothing to say', () => {
    expect(piece([])).toEqual([]);
    expect(
      piece([
        [0, 1, 72],
        [1, 1, 74],
      ]),
    ).toEqual([]);
  });
  it('the signs, the highest note and the lowest, with their bars', () => {
    const l = piece(
      [
        [0, 1, 74],
        [4, 1, 86],
        [8, 1, 60],
      ],
      'D major',
    );
    expect(l).toEqual([
      { k: 'signs', n: 2 },
      { k: 'top', midi: 86, bar: 2 },
      { k: 'low', midi: 60, bar: 3 },
    ]);
  });
  it('a long stretch with nowhere to breathe, and where it runs', () => {
    const long = Array.from({ length: 30 }, (_, i) => [i, 1, 72] as [number, number, number]);
    expect(piece([...long, [32, 1, 72]])).toContainEqual({ k: 'breath', seconds: 15, bar: 1 });
    const run = Array.from({ length: 12 }, (_, i) => [40 + i / 4, 0.25, 72] as [number, number, number]);
    expect(kindsOf(piece([[0, 1, 72], [8, 1, 72], [16, 1, 72], ...run]))).toContain('fast');
  });
});
