import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { THEMES } from '../src/core/themes';

/* In every background, what is written can be read on what is behind it */
const css = readFileSync('src/style.css', 'utf8');
const rules = (sel: string) =>
  Object.fromEntries(
    [...css.matchAll(new RegExp(`^${sel.replace('.', '\\.')} \\{([^}]*)\\}`, 'gm'))]
      .flatMap((m) => [...m[1].matchAll(/(--[\w-]+):\s*([^;]+);/g)])
      .map((m) => [m[1], m[2]]),
  );
const base = rules(':root');
const light = (hex: string) => {
  const [r, g, b] = [1, 3, 5]
    .map((i) => parseInt(hex.slice(i, i + 2), 16) / 255)
    .map((x) => (x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};
const contrast = (a: string, b: string) => {
  const [x, y] = [light(a), light(b)].sort((p, q) => q - p);
  return (x + 0.05) / (y + 0.05);
};
describe('the backgrounds', () => {
  for (const x of THEMES) {
    const all: Record<string, string> = { ...base, ...rules(`.t-${x.id}`) },
      of = (name: string): string => {
        const v = all[name],
          m = /^var\((--[\w-]+)\)$/.exec(v);
        return m ? of(m[1]) : v;
      };
    it(`${x.id}: everything can be read`, () => {
      expect([of('--bg'), of('--card2'), of('--ink'), of('--coral'), of('--amber')]).toEqual([
        x.bg,
        x.id === 'cream' ? of('--card2') : x.card,
        x.ink,
        ...x.lit,
      ]);
      for (const back of ['--bg', '--bg2', '--card', '--card2'])
        for (const [ink, least] of [
          ['--ink', 7],
          ['--dim', 4.5],
          ['--gold', 4.5],
          ['--flame', 3],
          ['--leaf', 3],
        ] as const)
          expect(contrast(of(back), of(ink)), `${ink} on ${back}`).toBeGreaterThanOrEqual(least);
      expect(contrast(of('--on'), of('--coral')), 'on a button').toBeGreaterThanOrEqual(4.5);
    });
  }
});
