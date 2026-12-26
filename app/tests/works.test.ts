import { describe, expect, it } from 'vitest';
import { gather, moveName, together } from '../src/core/works';
import { newState } from '../src/core/practice';
import type { PieceCard } from '../src/core/types';

const C = (id: string, title: string, x: Partial<PieceCard> = {}) =>
  ({
    id,
    title,
    subtitle: 'BWV 1 · Largo',
    composer: 'X',
    collection: 'c',
    level: 3,
    duration: 100,
    size: 10,
    range: [62, 80],
    ...x,
  }) as PieceCard;
const own = [
  C('a', 'Alba'),
  C('w-2', 'Obra · 2', { level: 5, range: [60, 79], subtitle: 'BWV 1 · Presto' }),
  C('b', 'Boda'),
  C('w-1', 'Obra · 1'),
  C('w-3', 'Obra · 3', { level: 4 }),
];

describe('works in several movements', () => {
  it('become one entry, where the first of them was, with the movements in order', () => {
    const g = gather(own, { w: 'Trata de…' });
    expect(g.map((x) => x.id)).toEqual(['a', 'w', 'b']);
    const w = g[1];
    expect([w.title, w.subtitle, w.duration, w.size, w.level, w.range, w.about]).toEqual([
      'Obra',
      'BWV 1 · 3 movimientos',
      300,
      30,
      4,
      [60, 80],
      'Trata de…',
    ]);
    expect(w.moves!.map((m) => m.id)).toEqual(['w-1', 'w-2', 'w-3']);
    expect(moveName(w.moves![1])).toBe('Presto');
  });
  it('leaves alone what only looks like one', () => {
    const l = [
      C('solo-1', 'Vals · 1'),
      C('x', 'Marcha · 2'),
      C('mia-1', 'M · 1', { imported: true }),
      C('mia-2', 'M · 2', { imported: true }),
      C('andersen-41-1', 'Estudio n.º 1'),
      C('andersen-41-3', 'Estudio n.º 3'),
    ];
    expect(gather(l)).toEqual(l);
  });
  it('is finished when all of its movements are', () => {
    const moves = gather(own)[1].moves!,
      s = (id: string, x = {}) => ({ ...newState('p', id), plays: 1, completed: 1, stars: 2, last: 5, ...x }),
      of = (...l: ReturnType<typeof s>[]) =>
        together('w', moves, Object.fromEntries(l.map((x) => [x.piece, x])));
    expect(of()).toBeUndefined();
    expect(of(s('w-1'), s('w-2', { last: 9 }))).toMatchObject({ completed: 0, stars: 0, plays: 2, last: 9 });
    expect(of(s('w-1'), s('w-2'), s('w-3', { stars: 1 }))).toMatchObject({
      completed: 1,
      stars: 1,
      piece: 'w',
    });
    expect(of(s('w', { fav: true, plays: 0, completed: 0 }))).toMatchObject({
      fav: true,
      plays: 0,
      completed: 0,
    });
  });
});
