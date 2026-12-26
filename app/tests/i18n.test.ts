import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { EN } from '../src/core/en';
import { guess, plural, speak, t, tone } from '../src/core/i18n';

const files = (d: string): string[] =>
  readdirSync(d, { withFileTypes: true }).flatMap((e) =>
    e.isDirectory()
      ? files(join(d, e.name))
      : /\.(vue|ts)$/.test(e.name) && !/^(en|i18n)\.ts$/.test(e.name)
        ? [join(d, e.name)]
        : [],
  );
const code = files('src').map((f) => [f, readFileSync(f, 'utf8')] as const),
  STR = String.raw`'((?:[^'\\]|\\.)*)'`;
/** Every text given to t(), also in its branches: t(a ? 'x' : 'y') */
const used = code.flatMap(([f, s]) =>
  [
    ...s.matchAll(new RegExp(String.raw`\bt\((?:[^'()]*\? )?${STR}(?: : ${STR})?`, 'g')),
    ...s.matchAll(new RegExp(String.raw`\bplural\([^']*${STR}, ${STR}`, 'g')),
    ...s.matchAll(new RegExp(String.raw`\btoast\(${STR}(?:, ${STR})?`, 'g')),
  ]
    .flatMap((m) => [m[1], m[2]])
    .filter((x) => x)
    .map((x) => [f, x.replace(/\\(.)/g, '$1')] as const),
);
const gaps = (s: string) => [...new Set(s.match(/\{\d\}/g) ?? [])].sort().join();

vi.stubGlobal('document', { documentElement: {} });
afterEach(() => speak('es'));
describe('the two languages', () => {
  it('Spanish for whoever reads it, English for the rest', () => {
    expect(guess(['es-ES', 'en'])).toBe('es');
    expect(guess(['es-MX'])).toBe('es');
    expect(guess(['en-US', 'es'])).toBe('en');
    expect(guess(['de-DE', 'fr'])).toBe('en');
    expect(guess(['ca-ES', 'es-ES', 'en'])).toBe('es');
    expect(guess([])).toBe('en');
    expect(guess(['est'])).toBe('en');
  });
  it('all that the code says is in English too', () => {
    expect(used.length).toBeGreaterThan(250);
    expect([...new Set(used.filter(([, x]) => !(x in EN)).map((x) => x.join(': ')))]).toEqual([]);
  });
  it('with the same gaps', () =>
    expect(Object.entries(EN).filter(([a, b]) => gaps(a) !== gaps(b))).toEqual([]));
  it('fills them, and leaves alone what it does not know', () => {
    speak('en');
    expect(t('Perfil de {0}', 'Ana')).toBe('Ana’s profile');
    expect(plural(1, 'pieza', 'piezas')).toBe('1 piece');
    expect(t('Vals del Danubio')).toBe('Vals del Danubio');
    speak('es');
    expect(t('Perfil de {0}', 'Ana')).toBe('Perfil de Ana');
  });
  it('names the notes with letters', () => {
    speak('en');
    expect(['Do♯', 'Si♭ mayor', 'Mi6', 'La menor'].map(tone)).toEqual(['C♯', 'B♭ major', 'E6', 'A minor']);
    speak('es');
    expect(tone('Si♭ mayor')).toBe('Si♭ mayor');
  });
});
const C = 'public/content';
describe.skipIf(!existsSync(`${C}/index.json`))('the pieces', () => {
  const index = JSON.parse(readFileSync(`${C}/index.json`, 'utf8')).pieces as {
      id: string;
      collection: string;
      composer: string;
    }[],
    en = JSON.parse(readFileSync(`${C}/en.json`, 'utf8'));
  const info = index.map((p) => JSON.parse(readFileSync(`${C}/${p.id}/piece.json`, 'utf8')));
  it('have title and comment in English', () =>
    expect(index.filter((p) => !en[p.id]?.title || !en[p.id].about).map((p) => p.id)).toEqual([]));
  it('and what surrounds them', () => {
    speak('en');
    const odd = new Set<string>(),
      see = (s?: string) => {
        if (
          s &&
          t(s) === s &&
          /[áéíóúñ¿¡«]|\b(el|la|los|las|de|del|para|con|y|voz|popular|cuerdas?|flauta)\b/i.test(s)
        )
          odd.add(s);
      };
    for (const p of info) {
      see(p.collection);
      if (/popular|siglo|an[oó]nimo|tradicional| y /i.test(p.composer)) see(p.composer);
      see(p.rights);
      (p.reasons ?? []).forEach(see);
      (p.parts ?? []).forEach((x: string | { name: string }) => see(typeof x === 'string' ? x : x.name));
      (p.sections ?? []).forEach((x: { name: string }) => see(x.name));
    }
    expect([...odd]).toEqual([]);
  });
});
