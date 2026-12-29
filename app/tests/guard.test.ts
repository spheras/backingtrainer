import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import {
  addressOf,
  clean,
  infoOf,
  LIMITS,
  link,
  manifestOf,
  mp3Seconds,
  Newer,
  Refused,
  shelfOf,
  speechOf,
  teacherOf,
  textsOf,
} from '../src/core/guard';
import type { PieceCard } from '../src/core/types';
import FORMAT from './format.json';

const ID = 'k7m2q3xw4t3a',
  send = (x: unknown) => new TextEncoder().encode(typeof x === 'string' ? x : JSON.stringify(x)).buffer,
  change = (x: object, by: object) =>
    Object.fromEntries(Object.entries({ ...x, ...by }).filter(([, v]) => v !== null)),
  shelf = (...pieces: unknown[]) => shelfOf(send({ pieces }), ID);
const READ: Record<string, (x: object) => unknown> = {
  library: (x) => manifestOf(send(x)),
  card: (x) => {
    if (shelf(x).dropped) throw new Refused();
  },
  piece: (x) => infoOf(send(x), shelf(FORMAT.card).shelf.cards[0]),
  texts: (x) => textsOf(send(x), ID),
  teacher: (x) => teacherOf(send(x)),
  speech: (x) => speechOf(send(x)),
};

/** What the guard understands of a schema: whatever else it said would not be looked at */
const KNOWS =
  'type enum minimum maximum maxLength minLength pattern items minItems maxItems required properties propertyNames additionalProperties additionalItems description'.split(
    ' ',
  );
const words = (s: any): string[] =>
  Array.isArray(s)
    ? s.flatMap(words)
    : typeof s === 'object'
      ? [
          ...Object.keys(s),
          ...Object.values(s.properties ?? {}).flatMap(words),
          ...[s.items, s.propertyNames, s.additionalProperties].flatMap((x) => (x ? words(x) : [])),
        ]
      : [];

describe('what a library sends', () => {
  it('is described with nothing that the guard would pass over', () => {
    const all = import.meta.glob('../src/core/schemas/*.json', { eager: true, import: 'default' });
    for (const [f, s] of Object.entries(all))
      expect(
        [...new Set(words(s))].filter((k) => !KNOWS.includes(k) && !k.startsWith('$') && k !== 'title'),
        f,
      ).toEqual([]);
  });
  it.each(FORMAT.cases as [string, string, object, boolean][])('%s: %s', (what, _, by, good) => {
    const x = change(FORMAT[what as 'card'], by);
    if (good) expect(() => READ[what](x)).not.toThrow();
    else expect(() => READ[what](x)).toThrow(Refused);
  });
  it('only what is known gets through, with the id of the library before its own', () => {
    const { cards } = shelf({
      ...FORMAT.card,
      imported: true,
      moves: [1],
      from: 'Tutti Academy',
      library: 'x',
    }).shelf;
    expect(cards[0]).toMatchObject({ id: `${ID}:study-1`, library: ID, title: 'Study in C' });
    for (const k of ['imported', 'moves', 'from']) expect(cards[0]).not.toHaveProperty(k);
    const i = infoOf(
      send({ ...FORMAT.piece, id: 'greensleeves', title: 'Another', duration: 9e9 }),
      cards[0],
    );
    expect([i.id, i.title, i.duration, i.band]).toEqual([`${ID}:study-1`, 'Study in C', 12.5, []]);
  });
  it('a bad piece does not take the others with it', () => {
    const r = shelf(FORMAT.card, { ...FORMAT.card, id: 'b', level: 9 }, null, 7, { ...FORMAT.card, id: 'c' });
    expect([r.shelf.cards.map((c) => c.id), r.dropped]).toEqual([[`${ID}:study-1`, `${ID}:c`], 3]);
    expect(shelf(FORMAT.card, FORMAT.card).shelf.cards).toHaveLength(1);
  });
  it('a list that is not one is refused whole', () => {
    for (const x of [
      '',
      'null',
      '[]',
      '{"pieces":{}}',
      '<html>',
      '[['.repeat(1e5),
      '{"pieces":[],"works":7}',
    ])
      expect(() => shelfOf(send(x), ID), x.slice(0, 20)).toThrow(Refused);
    expect(() => shelfOf(send({ pieces: Array(3001).fill(0) }), ID)).toThrow(Refused);
    expect(() => shelfOf(new Uint8Array([0xff, 0xfe, 0x00]).buffer, ID)).toThrow(Refused);
  });
  it('one of the future asks for another app', () =>
    expect(() => manifestOf(send({ format: 'tutti-library', schema: 2, anything: 1 }))).toThrow(Newer));
  it('texts lose what cannot be seen', () => {
    expect(clean('a\u202Eb\u0000c\u200Bd\n e  f')).toBe('abcd e f');
    expect(clean('Dvořák')).toBe('Dvořák');
    expect(clean('Z' + '\u0301'.repeat(40)).length).toBeLessThan(5);
    expect(() => manifestOf(send({ ...FORMAT.library, name: '\u202E\u200B' }))).toThrow(Refused);
  });
});

describe('addresses', () => {
  it.each([
    ['Ana/flute-duets', 'https://ana.github.io/flute-duets/'],
    ['https://github.com/ana/flute-duets', 'https://ana.github.io/flute-duets/'],
    ['github.com/ana/flute-duets/', 'https://ana.github.io/flute-duets/'],
    ['https://ana.github.io/flute-duets', 'https://ana.github.io/flute-duets/'],
    ['ana.github.io/flute-duets/library.json', 'https://ana.github.io/flute-duets/'],
    ['https://example.org/a/index.html?x=1#y', 'https://example.org/a/'],
    ['  https://example.org  ', 'https://example.org/'],
    ['localhost:8000', 'http://localhost:8000/'],
    ['http://127.0.0.1:4185/bad', 'http://127.0.0.1:4185/bad/'],
  ])('%s', (typed, to) => expect(addressOf(typed)).toBe(to));
  it.each([
    '',
    'a library',
    'http://example.org/',
    'http://192.168.1.1/',
    'http://localhost.example.org/',
    'https://ana:secret@example.org/',
    'javascript:alert(1)',
    'javascript://example.org/%0aalert(1)',
    'data:text/html,x',
    'file:///C:/x',
    'https://' + 'a'.repeat(400),
  ])('not %s', (typed) => expect(addressOf(typed)).toBeNull());
  it('links are https, with nobody’s name inside', () => {
    expect(link('https://example.org/a')?.host).toBe('example.org');
    for (const x of [
      'http://example.org',
      'javascript:alert(1)',
      'https://bank.com@example.org',
      '',
      undefined,
    ])
      expect(link(x)).toBeNull();
  });
});

/** Frames of silence at 128 kbps, 44100 Hz: 417 bytes and 26 ms each; at 8 kbps and 8000 Hz (MPEG 2.5), 72 bytes and 72 ms */
const frames = (n: number, head = [0xff, 0xfb, 0x90, 0x00], size = 417) => {
  const b = new Uint8Array(n * size);
  for (let i = 0; i < n; i++) b.set(head, i * size);
  return b;
};
const join = (...l: Uint8Array[]) => new Uint8Array(l.flatMap((x) => [...x])).buffer;
describe('sound', () => {
  it('is measured frame by frame', () => {
    expect(mp3Seconds(frames(100).buffer)).toBeCloseTo((100 * 1152) / 44100, 5);
    const tag = new Uint8Array(10 + 300);
    tag.set([0x49, 0x44, 0x33, 3, 0, 0, 0, 0, 2, 44]);
    expect(mp3Seconds(join(tag, frames(100)))).toBeCloseTo((100 * 1152) / 44100, 5);
  });
  it('a small file may be hours long, and it is noticed', () =>
    expect(mp3Seconds(frames(100_000, [0xff, 0xe3, 0x18, 0xc4], 72).buffer)).toBeGreaterThan(7000));
  it('what is not an mp3 is not taken for one', () => {
    const flac = new Uint8Array(50_000).fill(7);
    flac.set([0x66, 0x4c, 0x61, 0x43]);
    expect(mp3Seconds(flac.buffer)).toBeNull();
    expect(mp3Seconds(join(frames(4), flac))).toBeNull();
    expect(mp3Seconds(new ArrayBuffer(0))).toBeNull();
    expect(mp3Seconds(new Uint8Array([0x49, 0x44, 0x33]).buffer)).toBeNull();
  });
});

const C = 'public/content';
describe.skipIf(!existsSync(`${C}/index.json`))('our own library', () => {
  it('goes through the same door as the rest', () => {
    const raw = readFileSync(`${C}/index.json`),
      { shelf: s, dropped } = shelfOf(new Uint8Array(raw).buffer, ID);
    expect(dropped).toBe(0);
    expect(raw.length).toBeLessThan(LIMITS.index);
    expect(
      Object.keys(textsOf(new Uint8Array(readFileSync(`${C}/es.json`)).buffer, ID)).length,
    ).toBeGreaterThan(200);
    const at = (c: PieceCard) => c.id.slice(ID.length + 1);
    for (const c of s.cards)
      expect(
        () => infoOf(new Uint8Array(readFileSync(`${C}/${at(c)}/piece.json`)).buffer, c),
        c.id,
      ).not.toThrow();
    for (const d of readdirSync(C).slice(0, 40))
      if (existsSync(`${C}/${d}/backing.mp3`))
        expect(mp3Seconds(new Uint8Array(readFileSync(`${C}/${d}/backing.mp3`)).buffer), d).toBeGreaterThan(
          10,
        );
  }, 60_000); // three hundred files: the disk may be busy
});
