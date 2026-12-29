import { describe, expect, it } from 'vitest';
import course from '../src/core/academy/course.json';
import {
  fits,
  full,
  mark,
  partIn,
  partId,
  PARTS,
  roomIn,
  rungFor,
  tasks,
  written,
  type Done,
  type Task,
} from '../src/core/exam/course';
import { GRADES } from '../src/core/exam';
import { midiOf, parse, signature } from '../src/core/snippet';
import { dealt } from '../src/core/studies';
import type { Beat } from '../src/core/rhythm';

const courseOf = (id: string) => course.units.find((u) => u.id === id)?.grade,
  tops = GRADES.map((g) => rungFor('rhythm', g, courseOf));
/** Whoever does everything well */
function perfect(x: Task): Done {
  if (x.is === 'names' || x.is === 'heard') return x.notes;
  if (x.is === 'signed')
    return x.line.music
      .replace(/\|/g, ' ')
      .split(/\s+/)
      .flatMap((n, i) => (parse(n).alter ? [i] : []));
  // With the figures that are there, and no others
  const all = x.rhythm.bars.flat(),
    go = (at: number, l: Beat[][]): Beat[][] | null => {
      if (at === all.length) return l;
      for (const c of x.cells)
        if (
          fits(x.rhythm, l, c) &&
          c.every((b, i) => Math.abs((all[at + i]?.d ?? -1) - b.d) < 1e-6 && !all[at + i].rest === !b.rest)
        ) {
          const y = go(at + c.length, [...l, c]);
          if (y) return y;
        }
      return null;
    };
  return go(0, [])!;
}
const all = GRADES.flatMap((g) =>
  Array.from({ length: 60 }, (_, i) => i).flatMap((i) =>
    (['writing', 'dictation'] as const).flatMap((p) =>
      tasks(p, g, tops[g - 1], dealt(g * 1000 + i)).map((x) => ({ g, x })),
    ),
  ),
);
describe('the exam of a course', () => {
  it('has names for its parts', () => {
    for (const p of PARTS) expect(partIn(partId(3, p))).toEqual({ grade: 3, part: p });
    expect(partIn('course.2')).toEqual({ grade: 2, part: undefined });
    expect(partIn('course.6')).toBeNull();
    expect(partIn('course.2.singing')).toBeNull();
    expect(partIn('rhythm.2')).toBeNull();
  });
  it('asks to read what belongs to the course, and more in each one', () => {
    for (const l of ['rhythm', 'reading'] as const) {
      const t = GRADES.map((g) => rungFor(l, g, courseOf));
      expect(t).toEqual([...t].sort((a, b) => a - b));
      // The rhythm has all its figures in the third year
      expect(new Set(t.slice(0, 4)).size).toBe(l === 'rhythm' ? 3 : 4);
    }
  });
  it('can be done without a mistake', () => {
    for (const { x } of all) {
      const l = perfect(x),
        m = mark(x, l);
      expect(m.ok, JSON.stringify(x)).toBe(m.of);
      expect(m.of).toBeGreaterThan(0);
      expect(full(x, l)).toBe(true);
    }
  });
  it('is not passed by leaving it empty, nor by touching everything', () => {
    for (const { x } of all) {
      if (x.is === 'heard' || x.is === 'names')
        expect(
          mark(
            x,
            x.notes.map((_, i) => (i || x.is === 'names' ? null : x.notes[0])),
          ).ok,
        ).toBe(0);
      if (x.is === 'beat') expect(mark(x, []).ok).toBe(0);
      if (x.is === 'signed') {
        expect(mark(x, []).ok).toBe(0);
        const m = mark(
          x,
          x.line.music
            .replace(/\|/g, ' ')
            .split(/\s+/)
            .map((_, i) => i),
        );
        expect(m.ok / m.of).toBeLessThan(0.9);
      }
    }
  });
  it('writes notes that fit on the stave, in their key, and nothing before its course', () => {
    for (const { g, x } of all) {
      if (x.is !== 'heard' && x.is !== 'names') continue;
      for (const n of x.notes) {
        const y = parse(n);
        expect(midiOf(y)).toBeGreaterThanOrEqual(59);
        expect(midiOf(y)).toBeLessThanOrEqual(82);
        if (x.is === 'heard') expect(y.alter).toBe(signature(x.key, y.step));
        if (g === 1) expect(y.alter).toBe(0);
        expect(['E#4', 'B#4', 'B#5', 'E#5', 'Cb5', 'Fb4']).not.toContain(
          x.is === 'names' && g < 5 && Math.abs(x.key) < 5 ? n : '',
        );
      }
    }
  });
  it('fills the bars of a rhythm, one after another', () => {
    for (const { x } of all) {
      if (x.is !== 'beat') continue;
      const l = perfect(x) as Beat[][];
      expect(written(x.rhythm, l).bars.length).toBe(x.rhythm.bars.length);
      expect(roomIn(x.rhythm, l)).toBe(0);
      expect(x.cells.length).toBeGreaterThan(2);
    }
  });
});
