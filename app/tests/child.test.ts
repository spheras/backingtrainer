import { describe, expect, it } from 'vitest';
import { grown, plot, prize, type Facts } from '../src/core/child';
import type { Unit } from '../src/core/teachers';

const facts = (x: Partial<Facts>): Facts => ({
  lessons: [],
  songs: ['a', 'b', 'c'],
  old: [],
  stars: () => 0,
  notes: 0,
  rains: () => true,
  classes: 0,
  ...x,
});
const is = (x: Partial<Facts>) =>
  plot(facts(x)).map((y) => ('id' in y ? y.id : 'piece' in y ? `${y.is} ${y.piece}` : y.is));

describe('the class of a child', () => {
  it('shows the instrument before asking for anything, and no song comes before its notes', () => {
    const lessons = [
      { id: 'hold', notes: 0 },
      { id: 'blow', notes: 0 },
      { id: 'leaks', notes: 0 },
      { id: 'b-a-g', notes: 2 },
      { id: 'care', notes: 0 },
    ];
    expect(is({ lessons })).toEqual(['hold', 'blow', 'game a']);
    expect(is({ lessons: lessons.slice(2) })).toEqual(['leaks', 'b-a-g', 'song a', 'game a']);
    expect(is({ lessons: lessons.slice(3) })).toEqual(['b-a-g', 'song a', 'game a']);
    // The notes of today are already to be played with
    expect(is({ lessons: lessons.slice(3), notes: 1 })).toEqual(['b-a-g', 'song a', 'quiz', 'game a']);
    // What is left without notes comes one at a time, and does not hold the songs back
    expect(is({ lessons: lessons.slice(4) })).toEqual(['care', 'song a', 'game a']);
    // Two lessons with notes: the songs wait for both
    expect(is({ lessons: [lessons[3], { id: 'c', notes: 1 }] })).toEqual(['b-a-g', 'game a']);
  });
  it('takes the song with fewest stars, and one of before or the game of the notes, by turns', () => {
    const stars = (p: string) => ({ a: 2, b: 0, c: 1 })[p] ?? 3;
    expect(is({ stars, old: ['a', 'z'], notes: 3 })).toEqual(['song b', 'friend a', 'game b']);
    expect(is({ stars, old: ['a', 'z'], notes: 3, classes: 1 })).toEqual(['song b', 'quiz', 'game b']);
    expect(is({ stars, notes: 3 })).toEqual(['song b', 'quiz', 'game b']);
    // The same song is not asked for twice, and not every one can fall as rain
    expect(is({ old: ['a'], rains: (p) => p === 'c' })).toEqual(['song a', 'game c']);
    expect(is({ songs: [] })).toEqual([]);
  });
  it('goes on to the next unit after three songs, however they came out', () => {
    const u = { works: ['a', 'b', 'c', 'd', 'gone'] } as Unit,
      there = (id: string) => id !== 'gone',
      with_ = (l: string[]) => (id: string) => +l.includes(id);
    expect(grown(u, 0, there, with_(['a', 'b']))).toBe(false);
    expect(grown(u, 0, there, with_(['a', 'b', 'd']))).toBe(true);
    expect(grown(u, 1, there, with_(['a', 'b', 'd']))).toBe(false);
    expect(grown({ works: ['a', 'gone'] } as Unit, 0, there, with_(['a']))).toBe(true);
  });
  it('gives stickers that are not in the album yet, while there are any', () => {
    expect(prize(['x', 'y', 'z'], ['x', 'z'])).toBe('y');
    expect(prize(['x', 'y'], ['x', 'y'], () => 0.6)).toBe('y');
  });
});
