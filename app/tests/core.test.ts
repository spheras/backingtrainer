import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { TimeMap, SmoothClock, barAt, beatsOf, countIn, interp, mmss } from '../src/core/time';
import {
  applySession,
  christmas,
  hardest,
  monday,
  newState,
  nextRate,
  perDay,
  starsFor,
  suggest,
} from '../src/core/practice';
import { arrange, byline } from '../src/core/catalog';
import { FACES, portrait, SCENES } from '../src/core/portraits';
import { style } from '../src/core/eras';
import { person } from '../src/core/people';
import { chosen, nothing, options, pulses, pick, signature } from '../src/core/filter';
import { fits } from '../src/core/instruments';
import { checkBackup } from '../src/core/db';
import type { Bar, PieceCard, Session } from '../src/core/types';

const bar = (i: number, q: number, end: number, beat = 1, first = false): Bar => ({
  i,
  q,
  end,
  id: 'm' + i,
  beats: beatsOf(q, end, beat, first),
});
const S = (x: Partial<Session>): Session => ({
  profile: 'a',
  piece: 'p',
  title: 'P',
  at: Date.UTC(2026, 11, 20, 12),
  seconds: 60,
  rate: 1,
  from: 0,
  to: 8,
  completed: true,
  solo: true,
  loops: 0,
  ...x,
});

describe('time map', () => {
  const m = new TimeMap([0, 4, 8], [1, 3, 7]);
  it('goes both ways', () => {
    expect(m.sec(2)).toBe(2);
    expect(m.sec(6)).toBe(5);
    for (const q of [0, 1.3, 4, 7.9, 8]) expect(m.pos(m.sec(q))).toBeCloseTo(q, 9);
  });
  it('goes on at the last tempo outside the map', () => {
    expect(m.sec(9)).toBe(8);
    expect(m.sec(-2)).toBe(0);
  });
  it('refuses maps that go back', () => {
    expect(() => new TimeMap([0, 1, 1], [0, 1, 2])).toThrow();
    expect(() => new TimeMap([0, 1], [2, 1])).toThrow();
  });
  it('steady tempo', () => {
    const s = TimeMap.steady(120, 0.5, 8);
    expect(s.sec(8)).toBeCloseTo(4.5);
  });
  it('from taps, extended to the whole piece', () => {
    const t = TimeMap.taps(
      [
        [4, 3],
        [8, 5],
        [12, 7.4],
      ],
      16,
    );
    expect(t.sec(0)).toBeCloseTo(1);
    expect(t.sec(10)).toBeCloseTo(6.2);
    expect(t.sec(16)).toBeCloseTo(9.8);
  });
  it('ignores a repeated tap', () => {
    expect(
      TimeMap.taps(
        [
          [0, 1],
          [4, 0.9],
          [8, 5],
        ],
        8,
      ).sec(8),
    ).toBe(5);
  });
  it('interp with one point', () => expect(interp(3, [1], [7])).toBe(7));
});
describe('bars', () => {
  const bars = [bar(0, 0, 1, 1, true), bar(1, 1, 5), bar(2, 5, 9)];
  it('finds the bar', () => {
    expect(barAt(bars, 0).i).toBe(0);
    expect(barAt(bars, 0.99).i).toBe(0);
    expect(barAt(bars, 1).i).toBe(1);
    expect(barAt(bars, 99).i).toBe(2);
  });
  it('beats of compound and pick-up bars', () => {
    expect(beatsOf(0, 3, 1.5)).toEqual([0, 1.5]);
    expect(beatsOf(0, 0.5, 1.5, true)).toEqual([0.5].filter((x) => x < 0.5));
    expect(beatsOf(0, 2.5, 1, true)).toEqual([0.5, 1.5]);
  });
  const map = TimeMap.steady(60, 0, 9);
  it('counts one bar at the speed of the passage', () => {
    const c = countIn(map, bars, bars[1], 1, 0.5, 4, 1);
    expect(c.beats.map((b) => b.n)).toEqual([1, 2, 3, 4]);
    expect(c.length).toBeCloseTo(8);
  });
  it('counts the missing beats before a pick-up', () => {
    const c = countIn(map, bars, bars[0], 1, 1, 4, 1);
    expect(c.beats.map((b) => b.n)).toEqual([1, 2, 3, 4, 1, 2, 3]);
    expect(c.length).toBeCloseTo(7);
  });
  it('can be silent', () => expect(countIn(map, bars, bars[1], 0, 1, 4, 1).length).toBe(0));
});
describe('smooth clock', () => {
  it('filters the steps of the audio clock and follows real jumps', () => {
    const c = new SmoothClock();
    let worst = 0;
    for (let i = 0; i < 600; i++) {
      const t = i / 60,
        a = Math.floor(t / 0.0213) * 0.0213;
      const v = c.read(a, 100 + t);
      if (i > 60) worst = Math.max(worst, Math.abs(v - t));
    }
    expect(worst).toBeLessThan(0.025);
    expect(c.jumps).toBe(0);
    expect(c.read(50, 110)).toBeCloseTo(50);
    expect(c.jumps).toBe(1);
  });
});
describe('practice', () => {
  it('stars', () => {
    expect(starsFor({ completed: false, rate: 1, solo: false })).toBe(0);
    expect(starsFor({ completed: true, rate: 0.7, solo: false })).toBe(1);
    expect(starsFor({ completed: true, rate: 1, solo: true })).toBe(2);
    expect(starsFor({ completed: true, rate: 1, solo: false })).toBe(3);
  });
  it('keeps the best of every session', () => {
    let s = applySession(newState('a', 'p'), S({ rate: 0.8, rating: 'clean' }));
    s = applySession(s, S({ rate: 0.6 }));
    expect([s.best, s.clean, s.plays, s.seconds, s.rate]).toEqual([0.8, 0.8, 2, 120, 0.6]);
  });
  it('suggests a speed', () => {
    expect(nextRate(0.7, 'clean')).toBe(0.8);
    expect(nextRate(0.9, 'clean')).toBe(0.95);
    expect(nextRate(0.4, 'lost')).toBe(0.4);
    expect(nextRate(1.3, 'clean')).toBe(1.3);
    expect(nextRate(0.8, 'some')).toBe(0.8);
  });
  it('minutes per day', () => {
    const now = new Date(2026, 11, 25, 9).getTime();
    const d = perDay(
      [
        S({ at: new Date(2026, 11, 24, 23, 59).getTime() }),
        S({ at: new Date(2026, 11, 24, 0, 1).getTime() }),
      ],
      3,
      now,
    );
    expect(d.map((x) => x.minutes)).toEqual([0, 2, 0]);
  });
  it('weeks start on monday', () => {
    expect(monday(new Date(2026, 11, 27, 20)).getDate()).toBe(21);
    expect(monday(new Date(2026, 11, 21)).getDate()).toBe(21);
  });
  it('finds the hardest passage', () => {
    expect(hardest({ 3: 2 }, 20)).toBeNull();
    expect(hardest({ 9: 5, 10: 4, 8: 1 }, 20)).toEqual([8, 11]);
    expect(hardest({ 0: 5 }, 3)).toEqual([0, 2]);
    expect(hardest({ 19: 7 }, 20)).toEqual([16, 19]);
  });
  it('suggests what was left half way', () => {
    const c = (id: string, level: number) => ({ id, level, kids: false });
    const r = suggest(
      [c('hard', 5), c('mine', 2), c('new', 2), c('done', 2)],
      { mine: { ...newState('a', 'mine'), plays: 1 }, done: { ...newState('a', 'done'), completed: 2 } },
      2,
    );
    expect(r.map((x) => x.id)).toEqual(['mine', 'new', 'done', 'hard']);
  });
  it('suggestions of equal merit take turns, day by day', () => {
    const c = Array.from({ length: 40 }, (_, i) => ({ id: 'p' + i, level: i < 30 ? 2 : 4, kids: false })),
      on = (d: number) => suggest(c, {}, 2, 8, false, d).map((x) => x.id);
    expect(on(1)).toEqual(on(1));
    expect(new Set([1, 2, 3, 4, 5].flatMap(on)).size).toBeGreaterThan(15);
    expect(on(3).every((x) => +x.slice(1) < 30)).toBe(true);
  });
  it('knows when it is Christmas', () => {
    const at = (m: number, d: number) => christmas(new Date(2026, m - 1, d));
    expect([at(11, 14), at(11, 15), at(12, 25), at(1, 6), at(1, 7), at(7, 1)]).toEqual([
      false,
      true,
      true,
      true,
      false,
      false,
    ]);
  });
  it('time', () => expect(mmss(65.9)).toBe('1:05'));
});
describe('backup', () => {
  it('rejects anything else', () => {
    expect(() => checkBackup({})).toThrow();
    expect(() => checkBackup(null)).toThrow();
    expect(() =>
      checkBackup({ app: 'backingtrainer', version: 1, profiles: [{}], states: [], sessions: [] }),
    ).toThrow();
  });
  it('accepts a good one', () =>
    expect(
      checkBackup({
        app: 'backingtrainer',
        version: 1,
        made: 0,
        profiles: [],
        states: [],
        sessions: [],
        settings: null,
      }).version,
    ).toBe(1));
});

describe('the whole catalogue', () => {
  const C = (id: string, x: Partial<PieceCard> = {}): PieceCard => ({
    id,
    title: id,
    subtitle: '',
    composer: '',
    collection: 'A',
    kids: false,
    level: 1,
    duration: 60,
    bpm: 60,
    keyName: 'Do mayor',
    palette: ['', '', ''],
    ambience: 'none',
    instrument: 'Flauta',
    range: [60, 72],
    contour: [],
    size: 1,
    rev: '',
    ...x,
  });
  const show = (g: ReturnType<typeof arrange>) =>
    g.map((x) => `${x.name}: ${x.list.map((p) => p.title).join(' ')}`);
  it('looks composers up by surname', () => {
    expect(
      [
        'Ludwig van Beethoven',
        'Atribuida a J. S. Bach',
        'Patty y Mildred Hill',
        'Koji Kondo y Mahito Yokota',
        'Tradicional irlandesa',
        'BackingTrainer',
        ' ',
      ].map(byline),
    ).toEqual([
      'Beethoven, Ludwig van',
      'Bach, J. S.',
      'Hill, Patty y Mildred',
      'Kondo, Koji y Mahito Yokota',
      'Tradicional',
      'BackingTrainer',
      'Sin autor',
    ]);
    expect(
      show(
        arrange(
          [
            C('b', { composer: 'Johann Sebastian Bach' }),
            C('z', { composer: 'Carl Philipp Bach' }),
            C('a', { composer: 'Atribuida a J. S. Bach' }),
          ],
          'author',
        ),
      ),
    ).toEqual(['Bach, Carl Philipp: z', 'Bach, Johann Sebastian: a b']);
  });
  it('sorts numbers and accents as people do, also backwards', () => {
    const l = [C('Obra 10'), C('Obra 2'), C('¿Ícaro?'), C('Ibis')];
    expect(show(arrange(l, 'title'))).toEqual(['I: Ibis ¿Ícaro?', 'O: Obra 2 Obra 10']);
    expect(show(arrange(l, 'title', true))).toEqual(['O: Obra 10 Obra 2', 'I: ¿Ícaro? Ibis']);
  });
  it('level, duration, key and last played', () => {
    const l = [
        C('a', { level: 5, duration: 250, keyName: 'Mi menor' }),
        C('b', { level: 1, keyName: 'Mi♭ mayor' }),
        C('c', { level: 1, duration: 130, keyName: 'Do mayor' }),
      ],
      now = 1e12;
    expect(show(arrange(l, 'level'))).toEqual(['Primeras notas: b c', 'Reto: a']);
    expect(show(arrange(l, 'level', true))).toEqual(['Reto: a', 'Primeras notas: b c']);
    expect(show(arrange(l, 'time'))).toEqual([
      'Hasta 2 minutos: b',
      'De 2 a 4 minutos: c',
      'Más de 4 minutos: a',
    ]);
    expect(show(arrange(l, 'key'))).toEqual(['Do mayor: c', 'Mi♭ mayor: b', 'Mi menor: a']);
    expect(
      show(arrange(l, 'recent', false, (id) => ({ a: now - 9 * 864e5, c: now - 1000 })[id] ?? 0, now)),
    ).toEqual(['Últimos 7 días: c', 'Último mes: a', 'Sin tocar todavía: b']);
  });
  it('never loses a piece', () => {
    const l = Array.from({ length: 40 }, (_, i) =>
      C('p' + i, {
        level: (i * 7) % 6,
        duration: i * 11,
        composer: ['', 'X Y', 'Z'][i % 3],
        keyName: ['', 'La menor'][i % 2],
      }),
    );
    for (const s of ['level', 'author', 'style', 'title', 'time', 'pace', 'key', 'kind', 'recent'] as const) {
      const g = arrange(l, s);
      expect(g.flatMap((x) => x.list).length).toBe(40);
      expect(new Set(g.map((x) => x.name)).size).toBe(g.length);
    }
  });
});

describe('filters of the catalogue', () => {
  const P = (id: string, o: object) =>
    ({
      id,
      title: id,
      subtitle: '',
      composer: '',
      collection: 'Bailes',
      kids: false,
      level: 1,
      duration: 60,
      bpm: 90,
      keyName: 'Do mayor',
      palette: ['', '', ''],
      ambience: 'none',
      instrument: 'Flauta',
      range: [62, 74],
      contour: [],
      size: 0,
      rev: '',
      ...o,
    }) as never;
  const l = [
      P('a', {}),
      P('b', { level: 2, range: [60, 90], keyName: 'Si♭ mayor' }),
      P('c', { level: 2, alone: true, duration: 200, keyName: 'Mi menor' }),
      P('d', { level: 3, imported: true, keyName: '' }),
    ],
    ids = (x: { id: string }[]) => x.map((p) => p.id).join('');
  it('widens inside a facet and narrows across them', () => {
    expect(ids(pick(l, nothing(), {}))).toBe('abcd');
    expect(ids(pick(l, { ...nothing(), level: ['1', '2'] }, {}))).toBe('abc');
    expect(ids(pick(l, { ...nothing(), level: ['1', '2'], instrument: ['Oboe'] }, {}))).toBe('ac');
    expect(ids(pick(l, { ...nothing(), mark: ['done'] }, { b: { plays: 2, completed: 1 } as never }))).toBe(
      'b',
    );
    expect(ids(pick(l, { ...nothing(), kind: ['Las mías'] }, {}))).toBe('d');
  });
  it('the number beside each option is what choosing it would show', () => {
    for (const c of [
      nothing(),
      { ...nothing(), level: ['2'] },
      { ...nothing(), instrument: ['Violín'], band: ['band'] },
    ]) {
      const o = options(l, c, {});
      for (const id of Object.keys(o) as (keyof typeof o)[])
        for (const x of o[id]) expect(x.n).toBe(pick(l, { ...c, [id]: [x.value] }, {}).length);
    }
  });
  it('people are one, however they are written, and can be kept or left out', () => {
    const m = [
        P('a', { composer: 'J. S. Bach' }),
        P('b', { composer: 'Johann Sebastian Bach' }),
        P('c', { composer: 'Clara Schumann' }),
        P('d', { composer: 'Robert Schumann' }),
        P('e', { composer: 'Anónimo' }),
      ],
      o = options(m, nothing(), {}).author;
    expect(o.map((x) => `${x.label} ${x.n}`)).toEqual([
      'Bach, Johann Sebastian 2',
      'Schumann, Clara 1',
      'Schumann, Robert 1',
      'Tradicional 1',
    ]);
    const c = { ...nothing(), author: [o[0].value], letter: ['B'] };
    expect(ids(pick(m, c, {}))).toBe('b');
    expect(chosen(c, m).map((x) => x.label)).toEqual(['Bach, Johann Sebastian', 'B']);
  });
  it('the speed is that of the pulse, whatever the metre', () => {
    expect(
      [
        P('a', { bpm: 84, beat: 1.5 }),
        P('b', { bpm: 152, beat: 2 }),
        P('c', { bpm: 66, beat: 0.5 }),
        P('d', { bpm: 140 }),
      ].map(pulses),
    ).toEqual([56, 76, 44, 140]);
    expect(
      arrange([P('x', { bpm: 140 }), P('y', { bpm: 60 })], 'pace').map((g) => `${g.name}: ${ids(g.list)}`),
    ).toEqual(['Lenta, hasta 71: y', 'Rápida, desde 132: x']);
  });
  it('everybody in the catalogue has a style', () => {
    const l = JSON.parse(readFileSync('public/content/index.json', 'utf8')).pieces as PieceCard[];
    expect([...new Set(l.filter((p) => !style(p)).map((p) => person(p.composer)))]).toEqual([]);
  });
  it('every portrait is somebody in the catalogue, and has its picture', () => {
    const who = new Set(
      (JSON.parse(readFileSync('public/content/index.json', 'utf8')).pieces as { composer: string }[]).map(
        (p) => person(p.composer),
      ),
    );
    for (const k of Object.keys(FACES)) {
      expect(who, k).toContain(k);
      expect(portrait(k), k).toBeTruthy();
    }
  });
  it('every picture made for a piece is of one that exists', () => {
    const l = JSON.parse(readFileSync('public/content/index.json', 'utf8')).pieces as { id: string }[];
    expect(SCENES.filter((s) => !l.some((p) => p.id === s))).toEqual([]);
    expect(SCENES).toContain('greensleeves');
  });
  it('a score belongs to every instrument it fits', () => {
    expect(fits({ range: [62, 74] })).toHaveLength(8);
    expect(fits({ range: [60, 90] })).toEqual(['Flauta']);
    expect(fits({ range: [40, 90] })).toEqual([]);
  });
  it('counts sharps and flats', () => {
    expect(
      ['Do mayor', 'La menor', 'Si♭ mayor', 'Fa♯ mayor', 'Do menor', 'Do♯ menor', ''].map(signature),
    ).toEqual([0, 0, -2, 6, -3, 4, null]);
  });
});
