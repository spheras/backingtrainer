import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { hands } from '../src/core/hands';
import { onKeys } from '../src/core/keyhand';
import type { Hands, Part } from '../src/core/teachers';

/** Five octaves of a keyboard: white keys of 50 by 190, and black ones between them */
const parts: Part[] = [];
let x = 0;
for (let m = 48; m <= 84; m++) {
  const dark = [1, 3, 6, 8, 10].includes(m % 12);
  parts.push({
    id: `k${m}`,
    look: dark ? 'black' : 'white',
    at: dark ? [x - 15, 0, 30, 116] : [x, 0, 50, 190],
  });
  if (!dark) x += 50;
}
const size: [number, number] = [x, 190],
  lay = (side: 'left' | 'right', ...midi: (number | null)[]) => {
    const rest: Hands = { [side]: midi.map((m) => (m === null ? '' : `k${m}`)) };
    return onKeys(hands(size, parts, rest, [])[0], parts)!;
  },
  /** degrees that each long finger leans, from how it lies on five keys in a row */ lean = (
    on: ReturnType<typeof lay>,
  ) => on.fingers.slice(1).map((f) => f.turn - f.was);

describe('the hand on a keyboard', () => {
  it('is straight, and on five keys in a row no finger leans', () => {
    const on = lay('right', 60, 62, 64, 65, 67);
    expect(Math.abs(on.turn)).toBeLessThan(1);
    for (const v of lean(on)) expect(Math.abs(v)).toBeLessThan(4);
  });
  it('opens like a fan before it stretches: every finger a little, and the ends more', () => {
    const l = lean(lay('right', 60, null, null, null, 69));
    for (let i = 1; i < l.length; i++) expect(l[i]).toBeGreaterThan(l[i - 1]);
  });
  it('is the same one in the mirror', () => {
    const r = lay('right', 60, 62, 64, 65, 67),
      l = lay('left', 67, 65, 64, 62, 60);
    r.fingers.forEach((f, k) => expect(l.fingers[k].turn).toBeCloseTo(f.turn, 0));
  });
  it('is only its fingers when the thumb goes under: from above it would be a tangle', () => {
    expect(lay('right', 65, 62, 64, null, null).back).toBe('');
  });
  it('is only its fingers, straight, where it would be twisted', () => {
    const on = lay('right', 60, 74, 62, 77, 64);
    expect(on.back).toBe('');
    for (const v of lean(on)) expect(v).toBe(0);
  });
  const lessons = resolve(__dirname, '../../../tutti-melodica/teacher/teacher.json');
  it.skipIf(!existsSync(lessons))('can be drawn in every lesson, and no finger is twisted', () => {
    const t = JSON.parse(readFileSync(lessons, 'utf8')),
      board = t.instrument.board,
      seen = new Map<string, Hands>();
    JSON.stringify(t.lessons, (k, v) => {
      if (k === 'hands' && v) seen.set(JSON.stringify(v), v);
      return v;
    });
    expect(seen.size).toBeGreaterThan(20);
    let drawn = 0;
    for (const [name, rest] of seen)
      for (const hand of hands(board.size, board.parts, rest, [])) {
        const on = onKeys(hand, board.parts);
        expect(on, name).toBeTruthy();
        if (on!.back) drawn++;
        expect(Math.abs(on!.turn), name).toBeLessThan(6);
        for (const v of lean(on!))
          expect(Math.abs(v), `${name}: ${lean(on!).map(Math.round)}`).toBeLessThan(18);
      }
    // Without the hand, only where the thumb goes under
    expect(drawn).toBeGreaterThan(seen.size - 9);
  });
});
