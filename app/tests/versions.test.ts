import { describe, expect, it } from 'vitest';
import type { PieceCard, Version } from '../src/core/types';
import { notable, others } from '../src/core/versions';

const card = (id: string, of?: string, kind?: Version, library?: string) =>
  ({ id, library, ...(of && { version: { of, kind } }) }) as PieceCard;

describe('the versions of a work', () => {
  const all = [
    card('a-whole', 'a', 'whole'),
    card('a', 'a', 'short'),
    card('a-easy', 'a', 'easy'),
    card('b', 'b', 'main'),
    card('c'),
    card('x:a', 'a', 'easy', 'x'),
  ];
  it('know one another, the easiest first, and only inside their library', () => {
    expect(others(all[1], all).map((c) => c.id)).toEqual(['a-easy', 'a-whole']);
    expect(others(all[3], all)).toEqual([]);
    expect(others(all[4], all)).toEqual([]);
  });
  it('are told in the lists only when it is a surprise', () =>
    expect(all.map(notable)).toEqual(['Complete version', 'Short version', '', '', '', '']));
});
