import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { graspOf } from '../src/solid/hands';

const plan = (name: string) =>
  JSON.parse(readFileSync(resolve(__dirname, `../../tools/blender/${name}.hands.json`), 'utf8'));

describe('the hands that hold an instrument', () => {
  it('are those that our instruments bring', () => {
    for (const name of ['flute', 'recorder']) expect(graspOf(plan(name)), name).toBeTruthy();
  });

  it('come from others, so nothing odd is taken', () => {
    const good = plan('flute');
    expect(graspOf(undefined)).toBeNull();
    expect(graspOf({ size: 1 })).toBeNull();
    expect(graspOf({ ...good, size: 'big' })).toBeNull();
    expect(graspOf({ ...good, left: { ...good.left, at: [0, null, 0] } })).toBeNull();
    expect(graspOf({ ...good, left: { ...good.left, fingers: { sixth: { up: [0, 0, 0, 0] } } } })).toBeNull();
    expect(graspOf({ ...good, left: { ...good.left, fingers: { index: { up: [0, 0] } } } })).toBeNull();
  });
});
