import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { ES } from '../src/core/es';
import { guess, plural, speak, t, tone } from '../src/core/i18n';
import { profileNow, speakerNow } from '../src/core/once';
import TEACHER from '../src/core/schemas/teacher.json';
import { WORDS } from '../src/core/words';

const files = (d: string): string[] =>
  readdirSync(d, { withFileTypes: true }).flatMap((e) =>
    e.isDirectory()
      ? files(join(d, e.name))
      : /\.(vue|ts)$/.test(e.name) && !/^(es|i18n)\.ts$/.test(e.name)
        ? [join(d, e.name)]
        : [],
  );
const code = files('src').map((f) => [f, readFileSync(f, 'utf8')] as const),
  STR = String.raw`'((?:[^'\\]|\\.)*)'`;
/** Every text given to t(), also in its branches: t(a ? 'x' : 'y') */
const used = code.flatMap(([f, s]) =>
  [
    ...s.matchAll(new RegExp(String.raw`\bt\(\s*(?:[^'()]*\? )?${STR}(?: : ${STR})?`, 'g')),
    ...s.matchAll(new RegExp(String.raw`\bplural\([^']*${STR},\s*${STR}`, 'g')),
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
  it('all that the code says is in Spanish too', () => {
    expect(used.length).toBeGreaterThan(250);
    expect([...new Set(used.filter(([, x]) => !(x in ES)).map((x) => x.join(': ')))]).toEqual([]);
  });
  it('and so are the tables of the teacher, which are translated on being shown', () => {
    const src = readFileSync('src/core/teacher.ts', 'utf8');
    for (const name of ['KINDS', 'TIPS', 'SUBJECTS', 'STARTS']) {
      const table = src.match(new RegExp(String.raw`export const ${name}\b[^=]*= ([[{][\s\S]*?\n[\]}])`))![1],
        l = [...table.matchAll(new RegExp(STR, 'g'))].map((m) => m[1].replace(/\\(.)/g, '$1'));
      expect(l.length).toBeGreaterThan(3);
      expect(l.filter((x) => !(x in ES) && !/^(sax|melodica|recorder)$/.test(x))).toEqual([]);
    }
  });
  it('and what a teacher says when they have no words of their own, for the same occasions as in the format', () => {
    expect(Object.values(WORDS).filter((x) => !(x in ES))).toEqual([]);
    expect(Object.keys(WORDS)).toEqual(Object.keys(TEACHER.properties.words.properties));
    for (const [k, text] of Object.entries(WORDS)) {
      const told = (TEACHER.properties.words.properties as Record<string, { description: string }>)[k];
      expect(gaps(text), k).toBe(gaps(told.description));
    }
  });
  it('with the same gaps', () =>
    expect(Object.entries(ES).filter(([a, b]) => gaps(a) !== gaps(b))).toEqual([]));
  it('fills them, and leaves alone what it does not know', () => {
    expect(t('{0}’s profile', 'Ana')).toBe('Perfil de Ana');
    expect(plural(1, 'piece', 'pieces')).toBe('1 pieza');
    expect(t('Vals del Danubio')).toBe('Vals del Danubio');
    speak('en');
    expect(t('{0}’s profile', 'Ana')).toBe('Ana’s profile');
  });
  it('says in Spanish where each arrangement comes from', () => {
    const from = '../tools/scores/adapted',
      all = readdirSync(from).map((x) => JSON.parse(readFileSync(join(from, x), 'utf8')).rights as string);
    speak('es');
    expect(all.length).toBeGreaterThan(70);
    expect(all.filter((x) => / (the|given|from|of) /.test(t(x).replace(/Digital and .+? Lab/, '')))).toEqual(
      [],
    );
  });
  it('names the notes and the keys as each language does', () => {
    expect(['C♯', 'B♭', 'E', 'A'].map(tone)).toEqual(['Do♯', 'Si♭', 'Mi', 'La']);
    expect(['B♭ major', 'A minor', 'goes up to E♭6'].map((x) => t(x))).toEqual([
      'Si♭ mayor',
      'La menor',
      'sube hasta el Mi♭6',
    ]);
    speak('en');
    expect(tone('B♭')).toBe('B♭');
    expect(t('B♭ major')).toBe('B♭ major');
  });
  it('reads what was kept from when the data was in Spanish', () => {
    expect(profileNow({ instrument: 'Clarinete', transpose: 2 } as never)).toMatchObject({
      instrument: 'Flute',
      transpose: 0,
    });
    expect(speakerNow({ id: 'device', name: 'Este dispositivo', delay: null }).name).toBe('This device');
    expect(speakerNow({ id: 'x', name: 'Salón', delay: 90 }).name).toBe('Salón');
  });
});
const C = 'public/content',
  /** Words that both languages share */ SAME = new Set(['Sonatas', 'Piano', 'Oboe', 'Violas', 'Marimba']);
describe.skipIf(!existsSync(`${C}/index.json`))('the pieces', () => {
  const index = JSON.parse(readFileSync(`${C}/index.json`, 'utf8')).pieces as {
      id: string;
      collection: string;
      composer: string;
    }[],
    es = JSON.parse(readFileSync(`${C}/es.json`, 'utf8'));
  const info = index.map((p) => JSON.parse(readFileSync(`${C}/${p.id}/piece.json`, 'utf8')));
  it('have title and comment in Spanish', () =>
    expect(index.filter((p) => !es[p.id]?.title || !es[p.id].about).map((p) => p.id)).toEqual([]));
  it('and what surrounds them', () => {
    const odd = new Set<string>(),
      see = (s?: string) => {
        if (s && t(s) === s && !SAME.has(s)) odd.add(s);
      };
    for (const p of info) {
      see(p.collection);
      see(p.keyName);
      if (/traditional|anonymous|attributed| and /i.test(p.composer)) see(p.composer);
      see(p.rights);
      see(p.credits);
      (p.reasons ?? []).forEach(see);
      (p.parts ?? []).forEach((x: string) => see(x));
    }
    expect([...odd]).toEqual([]);
  });
  it('are in English themselves', () => {
    const texts = info.flatMap((p) => [p.collection, p.keyName, p.about, p.rights, ...p.reasons, ...p.parts]);
    expect(
      texts.filter((s) => /[¿¡«]|\b(el|los|las|del|con|para|una)\b/.test(s.replace(/“.*?”/g, ''))),
    ).toEqual([]);
  });
});
