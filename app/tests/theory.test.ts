import { describe, expect, it } from 'vitest';
import course from '../src/core/academy/course.json';
import es from '../src/core/academy/es.json';
import { doingOf } from '../src/core/doing';
import { KEYBOARD } from '../src/core/keyboard';
import type { Page } from '../src/core/teachers';
import { alike } from '../src/core/studied';

describe('the course of the head of the academy', () => {
  const lessons = new Map(course.lessons.map((l) => [l.id, l]));
  it('has every lesson in one unit, and every unit with something to do', () => {
    const given = course.units.flatMap((u) => u.lessons);
    expect(new Set(given).size).toBe(given.length);
    expect(given.filter((id) => !lessons.has(id))).toEqual([]);
    expect(lessons.size).toBe(given.length);
    for (const l of course.lessons)
      expect(
        (l.steps as Page[]).some((s) => doingOf(s) && doingOf(s) !== 'show'),
        l.id,
      ).toBe(true);
  });
  it('is in Spanish, too', () => {
    const said = [...course.units.flatMap((u) => [u.title, u.aim]), ...course.lessons.map((l) => l.title)];
    for (const l of course.lessons) for (const s of l.steps) said.push(s.says);
    expect(said.filter((x) => !Object.hasOwn(es, x))).toEqual([]);
  });
  it('asks for keys that there are', () => {
    const keys = new Set(KEYBOARD.board!.parts.map((p) => p.id)),
      notes = (n: number) => n >= KEYBOARD.low && n <= KEYBOARD.high;
    for (const l of course.lessons)
      for (const s of l.steps as Page[]) {
        expect(
          [...(s.show?.press ?? []), ...(s.find?.parts ?? [])].filter((k) => !keys.has(k)),
          l.id,
        ).toEqual([]);
        expect([...(s.find?.notes ?? []), ...(s.place?.notes ?? [])].every(notes), l.id).toBe(true);
      }
  });
});
describe('two copies of a student', () => {
  it('keep what was learnt on either side', () => {
    expect(alike(undefined, undefined)).toBeUndefined();
    expect(alike(undefined, { lessons: ['x'] })).toEqual({ lessons: ['x'] });
    expect(
      alike({ from: 'a', lessons: ['x', 'y'] }, { from: 'b', lessons: ['y', 'z'], known: ['c'] }),
    ).toEqual({
      from: 'a',
      lessons: ['x', 'y', 'z'],
      known: ['c'],
    });
  });
});
