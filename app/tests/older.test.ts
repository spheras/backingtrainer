import { readdirSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { able, LACKING } from '../src/core/older';

describe('older browsers', () => {
  it('get the same from what is written here as from what they lack', () => {
    const lists = [[], [4], [4, 8, 15, 16, 23, 42], new Float32Array([1, 2, 3])] as number[][];
    for (const l of lists) {
      for (let i = -8; i < 8; i++) expect(LACKING.at.call(l, i)).toBe(l.at(i));
      for (const f of [(v: number) => v % 2 === 0, (_: number, i: number) => i < 2, () => false]) {
        expect(LACKING.findLast.call(l, f as never)).toBe(l.findLast(f));
        expect(LACKING.findLastIndex.call(l, f as never)).toBe(l.findLastIndex(f));
      }
    }
  });
  it('are asked whether they can run the engraver', () => expect(able()).toBe(true));
  it('are not asked for colours or patterns that they do not know', () => {
    const bad = (readdirSync('src', { recursive: true }) as string[])
      .filter((f) => /\.(ts|vue|css)$/.test(f))
      .filter((f) => /color-mix\(|\d(cqw|cqi|cqh)\b|\(\?<[=!]/.test(readFileSync('src/' + f, 'utf8')));
    expect(bad).toEqual([]); // channels(…) in fx/looks.ts and `rgb(var(--ink-rgb) / 40%)` instead
  });
});
