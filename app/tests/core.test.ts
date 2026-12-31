import { existsSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import {
  TimeMap,
  SmoothClock,
  barAt,
  beatsOf,
  clicksOf,
  countIn,
  interp,
  mmss,
  clickable,
} from '../src/core/time';
import {
  applySession,
  christmas,
  hardest,
  monday,
  newState,
  nextRate,
  perDay,
  starsFor,
} from '../src/core/practice';
import { arrange, byline } from '../src/core/catalog';
import { FACES, portrait, SCENES } from '../src/core/portraits';
import { style } from '../src/core/eras';
import { person } from '../src/core/people';
import { altered, chosen, nothing, options, pulses, pick, signature, written } from '../src/core/filter';
import { fits, interval, lift, lifted, nearest, possible } from '../src/core/instruments';
import { checkBackup } from '../src/core/db';
import type { Bar, PieceCard, PieceInfo, Session } from '../src/core/types';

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
  it('clicks as the player likes: six in 6/8, or three, and never what does not fit', () => {
    expect(clickable(3)).toEqual([0.5, 1, 1.5, 3]);
    expect(clickable(4)).toEqual([0.5, 1, 2, 4]);
    expect(clickable(4.5)).toEqual([0.5, 1.5]);
    const six = { i: 1, q: 3, end: 6, beats: [3, 4.5] };
    expect(clicksOf(six, 3, 1.5, 1.5)).toEqual([
      { q: 3, soft: false },
      { q: 4.5, soft: false },
    ]);
    expect(clicksOf(six, 3, 1.5, 0.5).map((x) => +x.soft)).toEqual([0, 1, 1, 0, 1, 1]);
    // As if it were in 3/4: the clicks are beats of their own
    expect(clicksOf(six, 3, 1.5, 1).map((x) => [x.q, x.soft])).toEqual([
      [3, false],
      [4, false],
      [5, false],
    ]);
    // A bar of another length keeps its beats
    expect(clicksOf({ i: 4, q: 0, end: 3.5, beats: [0, 1, 2, 3] }, 3, 1, 3).length).toBe(4);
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
  it('does not tremble with a wireless speaker, whose clock goes in long steps', () => {
    for (const step of [0.085, 0.17]) {
      const c = new SmoothClock();
      let was = 0,
        worst = 0;
      for (let i = 0; i < 900; i++) {
        // Asked more than once in a picture, as the screens do
        const t = i / 60,
          a = Math.floor(t / step) * step,
          v = c.read(a, 100 + t);
        expect(c.read(a, 100 + t)).toBe(v);
        if (i > 180) worst = Math.max(worst, Math.abs(v - was - 1 / 60));
        was = v;
      }
      // Each picture moves on by what it lasts
      expect(worst).toBeLessThan(0.0045);
      expect(c.jumps).toBe(0);
    }
  });
  it('goes after the sound if it falls behind for good', () => {
    const c = new SmoothClock();
    let v = 0;
    for (let i = 0; i < 300; i++) v = c.read(i / 60 - (i > 120 ? 0.2 : 0), i / 60);
    expect(v).toBeCloseTo(299 / 60 - 0.2, 2);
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
    keyName: 'C major',
    palette: ['', '', ''],
    ambience: 'none',
    instrument: 'Flute',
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
        'Attributed to J. S. Bach',
        'Patty and Mildred Hill',
        'Koji Kondo and Mahito Yokota',
        'Traditional, Irish',
        'Tutti Academy',
        ' ',
      ].map(byline),
    ).toEqual([
      'Beethoven, Ludwig van',
      'Bach, J. S.',
      'Hill, Patty and Mildred',
      'Kondo, Koji and Mahito Yokota',
      'Traditional',
      'Tutti Academy',
      'Unknown',
    ]);
    expect(
      show(
        arrange(
          [
            C('b', { composer: 'Johann Sebastian Bach' }),
            C('z', { composer: 'Carl Philipp Bach' }),
            C('a', { composer: 'Attributed to J. S. Bach' }),
          ],
          'author',
        ),
      ),
    ).toEqual(['Bach, Carl Philipp: z', 'Bach, Johann Sebastian: a b']);
  });
  it('sorts numbers and accents as people do, also backwards', () => {
    const l = [C('Work 10'), C('Work 2'), C('¿Ícaro?'), C('Ibis')];
    expect(show(arrange(l, 'title'))).toEqual(['I: Ibis ¿Ícaro?', 'W: Work 2 Work 10']);
    expect(show(arrange(l, 'title', true))).toEqual(['W: Work 10 Work 2', 'I: ¿Ícaro? Ibis']);
  });
  it('level, duration, key and last played', () => {
    const l = [
        C('a', { level: 5, duration: 250, keyName: 'E minor' }),
        C('b', { level: 1, keyName: 'E♭ major' }),
        C('c', { level: 1, duration: 130, keyName: 'C major' }),
      ],
      now = 1e12;
    expect(show(arrange(l, 'level'))).toEqual(['First notes: b c', 'Challenge: a']);
    expect(show(arrange(l, 'level', true))).toEqual(['Challenge: a', 'First notes: b c']);
    expect(show(arrange(l, 'time'))).toEqual([
      'Up to 2 minutes: b',
      '2 to 4 minutes: c',
      'Over 4 minutes: a',
    ]);
    expect(show(arrange(l, 'key'))).toEqual(['C major: c', 'E♭ major: b', 'E minor: a']);
    expect(
      show(arrange(l, 'recent', false, (id) => ({ a: now - 9 * 864e5, c: now - 1000 })[id] ?? 0, now)),
    ).toEqual(['Last 7 days: c', 'Last month: a', 'Not played yet: b']);
  });
  it('never loses a piece', () => {
    const l = Array.from({ length: 40 }, (_, i) =>
      C('p' + i, {
        level: (i * 7) % 6,
        duration: i * 11,
        composer: ['', 'X Y', 'Z'][i % 3],
        keyName: ['', 'A minor'][i % 2],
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
      collection: 'Dances',
      kids: false,
      level: 1,
      duration: 60,
      bpm: 90,
      keyName: 'C major',
      palette: ['', '', ''],
      ambience: 'none',
      instrument: 'Flute',
      range: [62, 74],
      contour: [],
      size: 0,
      rev: '',
      ...o,
    }) as never;
  const l = [
      P('a', {}),
      P('b', { level: 2, range: [60, 90], keyName: 'B♭ major' }),
      P('c', { level: 2, alone: true, duration: 200, keyName: 'E minor' }),
      P('d', { level: 3, imported: true, keyName: '' }),
    ],
    ids = (x: { id: string }[]) => x.map((p) => p.id).join('');
  it('widens inside a facet and narrows across them', () => {
    expect(ids(pick(l, nothing(), {}))).toBe('abcd');
    expect(ids(pick(l, { ...nothing(), level: ['1', '2'] }, {}))).toBe('abc');
    expect(ids(pick(l, { ...nothing(), level: ['1', '2'], time: ['Up to 2 minutes'] }, {}))).toBe('ab');
    expect(ids(pick(l, { ...nothing(), mark: ['done'] }, { b: { plays: 2, completed: 1 } as never }))).toBe(
      'b',
    );
    expect(ids(pick(l, { ...nothing(), kind: ['My own'] }, {}))).toBe('d');
    const again = l.map((p, i) => Object.assign({}, p, { rounds: i === 1 }));
    expect(ids(pick(again, { ...nothing(), band: ['rounds'] }, {}))).toBe('b');
    expect(ids(pick(again, { ...nothing(), band: ['band'] }, {}))).toContain('b');
    const written = l.map((p, i) => Object.assign({}, p, { orchestra: i === 1 }));
    expect(ids(pick(written, { ...nothing(), band: ['orchestra'] }, {}))).toBe('b');
  });
  it('counterpoint is found as a whole and by its kinds, and a work has those of its movements', () => {
    const m = [
      P('a', {}),
      P('b', { forms: ['two voices', 'canon'] }),
      P('c', { forms: ['fugue'] }),
      P('d', { moves: [P('d-1', {}), P('d-2', { forms: ['canon'] })] }),
    ];
    const form = (x: string) => ids(pick(m, { ...nothing(), form: [x] }, {}));
    expect(form('counterpoint')).toBe('bcd');
    expect(form('canon')).toBe('bd');
    expect(form('fugue')).toBe('c');
    expect(options(m, nothing(), {}).form.map((o) => [o.value, o.n])).toEqual([
      ['counterpoint', 3],
      ['two voices', 1],
      ['canon', 2],
      ['fugue', 1],
    ]);
  });
  it('the number beside each option is what choosing it would show', () => {
    for (const c of [
      nothing(),
      { ...nothing(), level: ['2'] },
      { ...nothing(), time: ['Up to 2 minutes'], band: ['band'] },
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
        P('e', { composer: 'Anonymous' }),
      ],
      o = options(m, nothing(), {}).author;
    expect(o.map((x) => `${x.label} ${x.n}`)).toEqual([
      'Bach, Johann Sebastian 2',
      'Schumann, Clara 1',
      'Schumann, Robert 1',
      'Traditional 1',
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
    ).toEqual(['Slow, up to 71: y', 'Fast, from 132: x']);
  });
  it('everybody in the catalogue has a style', () => {
    const l = JSON.parse(readFileSync('public/content/index.json', 'utf8')).pieces as PieceCard[];
    expect([...new Set(l.filter((p) => !style(p)).map((p) => person(p.composer)))]).toEqual([]);
  });
  it('every portrait is somebody in the catalogue, and has its picture', () => {
    // Some of them only wrote what is in the library of a teacher, which may be on this computer or not
    const theirs = ['flute', 'recorder', 'melodica'].map((x) =>
        [`../.tools/tutti-${x}`, `../../tutti-${x}`]
          .map((d) => `${d}/site/index.json`)
          .find((f) => existsSync(f)),
      ),
      who = new Set(
        ['public/content/index.json', ...theirs.filter((f) => f !== undefined)].flatMap((f) =>
          (JSON.parse(readFileSync(f, 'utf8')).pieces as { composer: string }[]).map((p) =>
            person(p.composer),
          ),
        ),
      );
    for (const k of Object.keys(FACES)) {
      if (theirs.every(Boolean)) expect(who, k).toContain(k);
      expect(portrait(k), k).toBeTruthy();
    }
  });
  it('every picture made for a piece is of one that exists', () => {
    const l = JSON.parse(readFileSync('public/content/index.json', 'utf8')).pieces as { id: string }[];
    expect(SCENES.filter((s) => !l.some((p) => p.id === s))).toEqual([]);
    expect(SCENES).toContain('greensleeves');
  });
  it('a score fits the flute, or another instrument, when it can reach its notes', () => {
    expect(fits({ range: [60, 90] }, { low: 60, high: 84 })).toBe(false);
    expect(fits({ range: [60, 90] })).toBe(true);
    expect(fits({ range: [59, 90] })).toBe(false);
  });
  it('if it does not fit where it is written, it is looked for an octave above or below', () => {
    const recorder = { low: 72, high: 91 };
    expect(lift({ range: [62, 79] }, recorder)).toBe(12);
    expect(lift({ range: [72, 84] }, recorder)).toBe(0);
    expect(lift({ range: [90, 98] }, recorder)).toBe(-12);
    expect(lift({ range: [60, 90] }, recorder)).toBe(null);
    expect(
      [
        [62, 79],
        [72, 84],
        [90, 98],
        [62, 86],
        [60, 90],
      ].map((r) => nearest({ range: r as [number, number] }, recorder)),
    ).toEqual([12, 0, -12, 12, 12]);
  });
  it('a piece is possible if it only goes a little higher than what is easy, and never lower than the instrument', () => {
    const flute = { low: 60, high: 93 };
    expect(
      [
        [60, 94],
        [62, 96],
        [59, 93],
        [60, 97],
      ].map((r) => possible({ range: r as [number, number] }, flute)),
    ).toEqual([true, true, false, false]);
  });
  it('of a duet only the voice that is played has to fit, and the other one goes with it', () => {
    const duet = {
        range: [55, 74] as [number, number],
        voices: [
          [67, 74],
          [55, 62],
        ] as [number, number][],
      },
      flute = { low: 60, high: 93 };
    expect([lift(duet, flute), lift(duet, flute, 2), nearest(duet, flute)]).toEqual([0, 12, 0]);
    const info = {
      ...duet,
      solo: [
        [0, 1, 67],
        [1, 1, 74],
      ],
      second: [
        [0, 1, 55],
        [1, 1, 62],
      ],
    } as unknown as PieceInfo;
    expect(lifted(info).up).toBe(undefined);
    expect(lifted(info, 2)).toMatchObject({
      up: 12,
      solo: [
        [0, 1, 79],
        [1, 1, 86],
      ],
      second: [
        [0, 1, 67],
        [1, 1, 74],
      ],
    });
  });
  it('how far a score is written from what sounds, as an interval', () => {
    expect([0, 2, 9, -3, 12, 14, 21, -12, 24, -24].map(interval)).toEqual(
      ['', 'M2', 'M6', '-m3', 'P8', 'M9', 'M13', '-P8', 'P15', '-P15'], // as Verovio reads them
    );
  });
  it('counts sharps and flats', () => {
    expect(['C major', 'A minor', 'B♭ major', 'F♯ major', 'C minor', 'C♯ minor', ''].map(signature)).toEqual([
      0,
      0,
      -2,
      6,
      -3,
      4,
      null,
    ]);
  });
});

describe('the signature of a key', () => {
  it('names what it alters, in order', () => {
    expect(altered(signature('B major')!)).toEqual(['F♯', 'C♯', 'G♯', 'D♯', 'A♯']);
    expect(altered(signature('F minor')!)).toEqual(['B♭', 'E♭', 'A♭', 'D♭']);
    expect(altered(0)).toEqual([]);
  });
  it('is the one that each instrument reads', () => {
    expect(written('B♭ major', 0)).toBe('B♭ major');
    expect(written('B♭ major', 2)).toBe('C major'); // clarinet
    expect(written('B♭ major', 14)).toBe('C major'); // tenor sax
    expect(written('E♭ major', 9)).toBe('C major'); // alto sax
    expect(written('E minor', 2)).toBe('F♯ minor');
    expect(written('F minor', 9)).toBe('D minor');
    expect(written('A♭ major', 2)).toBe('B♭ major');
    expect(written('', 2)).toBe('');
  });
});
