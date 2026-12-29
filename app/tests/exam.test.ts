import { afterEach, describe, expect, it, vi } from 'vitest';
import { ES } from '../src/core/es';
import {
  another,
  answered,
  brought,
  enough,
  examId,
  GRADES,
  honours,
  isRight,
  joined,
  LONG,
  marked,
  passed,
  questions,
  soundOf,
  SUBJECTS,
  whole,
  type About,
  type Question,
} from '../src/core/exam';
import { INTERVALS, THEORY } from '../src/core/exam/theory';
import { POSITIONS } from '../src/core/exam/positions';
import { best, markIn, markOf } from '../src/core/audition';
import { cuts, nearest, sounds, touch } from '../src/core/fingers';
import { speak } from '../src/core/i18n';
import { fresh, height, medals, type Medal } from '../src/core/medals';
import {
  decoys,
  judge,
  keptWell,
  length,
  Live,
  onsets,
  rhythm,
  spans,
  tappedWell,
  trace,
  type Rhythm,
} from '../src/core/rhythm';
import { engrave, midiOf, nameOf, parse, spell } from '../src/core/snippet';
import { FACTS, MARKS, NEARLY, TERMS } from '../src/core/terms';
import type { Position } from '../src/core/teachers';
import type { Hearing, PieceState, Session } from '../src/core/types';

vi.stubGlobal('document', { documentElement: {} });
afterEach(() => speak('es'));
/** The same dice every time */
function dice(seed: number) {
  let a = seed;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let x = Math.imul(a ^ (a >>> 15), 1 | a);
    x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x;
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
}
const ABOUT: About = {
  notes: [62, 64, 65, 67, 69, 71, 72, 74],
  call: (m) => `n${m}`,
  alike: (a, b) => (a === 62 && b === 74) || (a === 74 && b === 62),
};
const each = (f: (l: Question[], at: string) => void, seeds = 25) => {
  for (const s of SUBJECTS)
    for (const g of GRADES)
      for (let k = 0; k < seeds; k++) f(questions(s, g, ABOUT, dice(k * 97 + g)), `${s.id}.${g} #${k}`);
};
const heads = (xml: string) => [...xml.matchAll(/<duration>(\d+)<\/duration>/g)].length;

describe('the questions', () => {
  it('are read in order as the signature says, and nothing is written before the notes', () => {
    speak('en');
    const reading = SUBJECTS.find((s) => s.id === 'reading')!;
    let keyed = 0;
    for (const g of GRADES)
      for (let k = 0; k < 40; k++)
        for (const q of questions(reading, g, ABOUT, dice(k * 31 + g)).filter((q) => q.topic === 'order')) {
          const notes = q.music!.bars.flat().map((x) => nameOf(parse(x.n as string)));
          expect(q.options[q.right].text).toBe(notes.join(' · '));
          expect(engrave(q.music!)).not.toContain('<accidental>');
          if (q.music!.fifths) keyed++;
        }
    expect(keyed).toBeGreaterThan(50);
  });
  it('are ten, none twice, with answers that are all different', () =>
    each((l, at) => {
      expect(l, at).toHaveLength(LONG);
      expect(new Set(l.map((q) => JSON.stringify([q.ask, q.music, q.heard, q.midi]))).size, at).toBe(LONG);
      for (const q of l) {
        if (q.kind === 'tap' || q.kind === 'press') {
          expect(q.options, at).toHaveLength(0);
          continue;
        }
        const keys = q.options.map((o) => o.text ?? JSON.stringify(o.music));
        expect(q.options.length, `${at} ${q.ask} ${keys}`).toBeGreaterThanOrEqual(3);
        expect(new Set(keys).size, `${at} ${q.ask} ${keys}`).toBe(keys.length);
        expect(q.options[q.right], at).toBeDefined();
        expect(
          keys.every((x) => x && !/undefined|NaN|\{\d\}/.test(x)),
          `${at} ${keys}`,
        ).toBe(true);
      }
    }));
  it('can all be engraved', () =>
    each((l, at) => {
      for (const s of l.flatMap((q) => [q.music, ...q.options.map((o) => o.music)])) {
        if (!s) continue;
        const xml = engrave(s);
        expect(xml, at).not.toMatch(/undefined|NaN/);
        expect(heads(xml), at).toBeGreaterThan(0);
      }
    }, 8));
  it('leave nothing in English for whoever reads Spanish', () => {
    each((l, at) => {
      for (const q of l)
        for (const s of [q.ask, q.why ?? '', ...q.options.map((o) => o.text ?? '')])
          expect(s, at).not.toMatch(
            /\b(the|of|with|and|which|what|major|minor|sharps?|flats?|note|second|third|fourth|fifth|sixth|seventh|rest)\b/i,
          );
    });
  });
  it('and no bank lacks its Spanish', () => {
    const bank = [
      ...TERMS.map((x) => x.means),
      ...MARKS.map((x) => x.means),
      ...FACTS.flatMap((x) => [x.ask, ...x.say, x.why]),
      ...INTERVALS.map((x) => x[2]),
      ...SUBJECTS.flatMap((s) => [s.name, s.says]),
      ...medals({
        sessions: [],
        states: {},
        card: () => undefined,
        exams: {},
        marks: [],
        stars: 0,
        units: [0, 3],
      }).flatMap((m) => [m.title, ...m.says]),
    ];
    expect([...new Set(bank)].filter((x) => !(x in ES))).toEqual([]);
  });
  it('of words never offer two that say nearly the same', () => {
    speak('en');
    const word = new Map(TERMS.map((x) => [x.means, x.word]));
    each((l, at) => {
      for (const q of l.filter((x) => x.topic === 'word')) {
        const kinds = q.options.map((o) => NEARLY[word.get(o.text!)!]).filter(Boolean);
        expect(new Set(kinds).size, `${at} ${q.options.map((o) => o.text)}`).toBe(kinds.length);
      }
    });
  });
  it('of positions never offer a note with the same fingers', () =>
    each((l) => {
      for (const q of l.filter((x) => x.kind === 'place' && x.midi === 62))
        expect(q.options.map((o) => o.text)).not.toContain('n74');
    }));
  it('go on for as long as one practises, without repeating the last one', () => {
    const d = dice(5);
    let q: Question | undefined;
    for (let i = 0; i < 200; i++) {
      const x = another(THEORY, 3, ABOUT, q, d);
      if (q) expect([x.ask, x.music]).not.toEqual([q.ask, q.music]);
      q = x;
    }
  });
  it('are marked', () => {
    const q = { kind: 'pick', right: 2 } as Question;
    expect(answered(q, {})).toBe(false);
    expect(isRight(q, { pick: 2 })).toBe(true);
    expect(isRight(q, { pick: 1 })).toBe(false);
  });
});

describe('an exam that a teacher brings', () => {
  const x = brought(
    {
      id: 'tunes',
      title: 'Tunes',
      says: 'Some',
      level: 2,
      long: 5,
      questions: [
        ...Array.from({ length: 6 }, (_, i) => ({ ask: `Q${i}`, say: ['right', 'a', 'b', 'c', 'd'] })),
        { ask: 'Tune?', say: ['right', 'a'], music: 'G4 A4:0.5 r:0.5 | F#4:3', key: 1, bpm: 60 },
        { ask: 'Tune?', say: ['right', 'a'], music: 'C5', hear: true },
      ],
    },
    'aaaa',
    dice(3),
  );
  it('draws some of its questions, each time others, with the answers mixed', () => {
    expect([x.id, x.long, x.grade]).toEqual(['aaaa:tunes', 5, 2]);
    const times = Array.from({ length: 30 }, () => x.questions());
    for (const l of times) {
      expect(l).toHaveLength(5);
      expect(new Set(l.map((q) => q.topic)).size).toBe(5);
      for (const q of l) expect(q.options[q.right].text).toBe('right');
    }
    expect(new Set(times.map((l) => l.map((q) => q.ask).join())).size).toBeGreaterThan(10);
    expect(new Set(times.flat().map((q) => q.right)).size).toBe(4);
  });
  it('and its music is seen, or heard, or heard once it is answered', () => {
    const l = Array.from({ length: 60 }, () => x.another()),
      seen = l.find((q) => q.music)!,
      heard = l.find((q) => q.heard)!;
    expect(engrave(seen.music!)).toContain('<fifths>1</fifths>');
    expect(seen.after!.notes).toEqual([
      [0, 1, 67],
      [1, 0.5, 69],
      [2, 3, 66],
    ]);
    expect(heard.music).toBeUndefined();
    expect(heard.heard!.notes).toEqual([[0, 1, 72]]);
  });
});

describe('the mark of a work', () => {
  const h = (ok: number, wrong = 0, missing = 0, doubt = 0, rhythm?: [number, number]) =>
      ({ ok, wrong, missing, doubt, by: rhythm ? { rhythm } : {} }) as unknown as Hearing,
    s = (x: Partial<Session>, heard = h(100, 0, 0, 0, [100, 100])) =>
      ({
        piece: 'a',
        title: 'A',
        at: 1,
        completed: true,
        takes: [{ rate: 1, whole: true, heard }],
        ...x,
      }) as unknown as Session;
  it('is of the notes and of their moment, and less if it goes slowly', () => {
    expect(markOf(h(100, 0, 0, 0, [100, 100]), 1)!.mark).toBe(10);
    expect(markOf(h(100, 0, 0, 0, [100, 100]), 0.8)!.mark).toBe(9);
    expect(markOf(h(75, 25, 0, 0, [70, 100]), 1)).toMatchObject({ mark: 5, notes: 5, time: 5 });
    expect(markOf(h(40, 60), 1)!.mark).toBe(0);
  });
  it('does not exist where nothing can be said', () => {
    expect(markOf(undefined, 1)).toBeNull();
    expect(markOf(h(100), 0.7)).toBeNull();
    expect(markOf(h(8), 1)).toBeNull();
    expect(markOf(h(50, 0, 0, 50), 1)).toBeNull();
  });
  it('and doubts are nobody’s fault', () => expect(markOf(h(90, 0, 0, 30), 1)!.mark).toBe(10));
  it('is only of a work played whole and without the guide', () => {
    expect(markIn(s({}))!.mark).toBe(10);
    expect(markIn(s({ solo: true }))).toBeNull();
    expect(markIn(s({ completed: false }))).toBeNull();
    expect(markIn(s({ takes: [] }))).toBeNull();
  });
  it('and the best of each work is the one that stays', () => {
    const l = best([
      s({ at: 1 }, h(80, 20)),
      s({ at: 2 }),
      s({ at: 3 }, h(70, 30)),
      s({ piece: 'b', at: 4 }),
    ]);
    expect(l.map((x) => [x.piece, x.at, x.mark])).toEqual([
      ['b', 4, 10],
      ['a', 2, 10],
    ]);
  });
});

describe('the rhythms', () => {
  it('fill their bars, and those that are offered sound different', () => {
    for (const g of GRADES)
      for (let k = 0; k < 60; k++) {
        const d = dice(k * 31 + g),
          r = rhythm(g, 2, d),
          bar = (r.meter[0] * 4) / r.meter[1];
        for (const b of r.bars) expect(b.reduce((a, x) => a + x.d, 0)).toBeCloseTo(bar);
        expect(length(r)).toBeCloseTo(2 * bar);
        const l = decoys(r, g, 2, d).map((x) => onsets(x).join());
        expect(new Set([onsets(r).join(), ...l]).size, `${g} ${k}`).toBe(3);
        expect(soundOf(r, g).notes).toHaveLength(onsets(r).length);
      }
  });
  it('are judged without the delay of the loudspeaker, and not without mistakes', () => {
    const want = [0, 0.5, 0.75, 1, 1.5, 2];
    expect(
      tappedWell(
        judge(
          want,
          want.map((x) => x + 0.22),
          0.12,
        ),
      ),
    ).toBe(true);
    expect(tappedWell(judge(want, want, 0.1))).toBe(true);
    expect(tappedWell(judge(want, [0, 0.4, 0.8, 1.2, 1.6, 2], 0.1))).toBe(false);
    expect(tappedWell(judge(want, [], 0.1))).toBe(false);
    // Drumming all the time is no answer
    expect(
      tappedWell(
        judge(
          want,
          Array.from({ length: 24 }, (_, i) => i * 0.1),
          0.1,
        ),
      ),
    ).toBe(false);
  });
});

describe('a rhythm that is held', () => {
  const r: Rhythm = {
    meter: [4, 4],
    beat: 1,
    bars: [
      [{ d: 1 }, { d: 0.5 }, { d: 0.5 }, { d: 2, tie: true }],
      [{ d: 1 }, { d: 1, rest: true }, { d: 2 }],
    ],
  };
  const want = spans(r).map(([a, d]): [number, number] => [a * 0.75, d * 0.75]);
  it('knows how much each note lasts, with what is tied to it', () => {
    expect(spans(r)).toEqual([
      [0, 1],
      [1, 0.5],
      [1.5, 0.5],
      [2, 3],
      [6, 2],
    ]);
  });
  const done = (late: number, share: number) => {
    const got = want.map(([a, l]): [number, number] => [a + late, a + late + l * share]);
    return trace(
      want,
      got,
      judge(
        want.map((w) => w[0]),
        got.map((g) => g[0]),
        0.12,
      ),
      0.12,
    );
  };
  it('has to be held, and the quavers are too short to tell', () => {
    expect(done(0.2, 0.85)).toMatchObject({ long: 3, kept: 3, exact: true });
    expect(keptWell(done(0, 0.85))).toBe(true);
    const x = done(0, 0.2);
    expect(x).toMatchObject({ long: 3, kept: 0, exact: false });
    expect(keptWell(x)).toBe(false);
    expect(x.got[1].kept).toBeUndefined();
  });
  it('is only struck, if its length is not asked for: a short tap is as good as a long one', () => {
    const got = want.map(([at]): [number, number] => [at, at + 0.06]),
      j = judge(
        want.map((w) => w[0]),
        got.map((g) => g[0]),
        0.12,
      ),
      x = trace(want, got, j, 0.12, false);
    expect(x).toMatchObject({ long: 0, kept: 0, exact: true });
    expect(keptWell(x)).toBe(true);
    expect(x.got.every((g) => g.long === 0 && g.kept === undefined)).toBe(true);
  });
  it('is told when a tap comes too soon or too late, and it is not taken for one too many', () => {
    const l = new Live(want, 0.12);
    expect(l.down(0.75 - 0.25)).toMatchObject({ i: 1, far: true, exact: false });
    expect(l.how[1]).toBe('off');
    expect(l.streak).toBe(0);
    // And if it is touched again when it comes, that is what counts
    expect(l.down(0.75)).toMatchObject({ i: 1, far: false });
    // One that went by a moment ago can still be touched
    expect(l.pass(1.5 + 0.15)).toEqual([0, 2]);
    expect(l.down(1.5 + 0.16)).toMatchObject({ i: 3, far: true });
    // Far from everything there is nothing
    expect(l.down(3)).toBeNull();
    const x = judge([0, 1, 2, 3, 4], [0, 0.75, 2, 3.3, 4, 4.6], 0.12);
    expect(x).toMatchObject({ ok: 3, of: 5, rushed: 1, dragged: 1, extra: 1 });
    expect(x.astray).toEqual([-1, 1, -1, 3, -1]);
  });
  it('is told while it goes on', () => {
    const l = new Live(want, 0.12);
    expect(l.down(0.02)).toMatchObject({ i: 0, exact: true });
    expect(l.up(0.6)).toEqual({ i: 0, well: true, short: true });
    expect(l.down(0.45 + 0.1 + 0.28)).toMatchObject({ i: 1, exact: false });
    expect(l.streak).toBe(2);
    expect(l.up(0.9)).toBeNull();
    // Nobody played the next one, and then somebody came where there was nothing
    expect(l.pass(1.4)).toEqual([2]);
    expect(l.streak).toBe(0);
    expect(l.down(3)).toBeNull();
    expect(l.up(3.2)).toBeNull();
    // And it learns that this person is always late
    const late = new Live(want, 0.12);
    want.forEach(([a]) => late.down(a + 0.1));
    expect(late.shift).toBeGreaterThan(0.06);
  });
});

describe('a bar of music', () => {
  it('spells its notes', () => {
    for (const n of ['C4', 'F#5', 'Bb3', 'F##4', 'Ebb5']) expect(spell(parse(n))).toBe(n);
    expect(['C4', 'B#3', 'Cb4', 'A4'].map((n) => midiOf(parse(n)))).toEqual([60, 60, 59, 69]);
    expect(() => parse('H4')).toThrow();
  });
  it('writes only the accidentals that are needed', () => {
    const l = (s: string, fifths = 0) =>
      [
        ...engrave({ bars: [s.split(' ').map((n) => ({ n, d: 1 }))], fifths }).matchAll(
          /<accidental>(\S+?)</g,
        ),
      ].map((m) => m[1]);
    expect(l('F#4 F#4 F4')).toEqual(['sharp', 'natural']);
    expect(l('F#4 C5', 1)).toEqual([]);
    expect(l('F4', 1)).toEqual(['natural']);
  });
});

describe('the fingers', () => {
  const flute = [
      { notes: [62, 74], press: ['a', 'b', 'c'] },
      { notes: [64], press: ['a', 'b'] },
      { notes: [65], press: ['a'], half: ['b'] },
    ] as Position[],
    keys = [
      { notes: [60], press: ['c'] },
      { notes: [62], press: ['d'] },
    ] as Position[];
  it('say what sounds, whatever the order in which they are put', () => {
    expect(sounds(flute, { press: ['c', 'a', 'b'], half: [] }).map((x) => x.midi)).toEqual([62, 74]);
    expect(sounds(flute, { press: ['c'], half: [] })).toEqual([]);
  });
  it('go down, to the half where there is one, and up; and in a keyboard only one is down', () => {
    let h = touch({ press: [], half: [] }, 'b', flute);
    expect(h).toEqual({ press: ['b'], half: [] });
    h = touch(h, 'b', flute);
    expect(h).toEqual({ press: [], half: ['b'] });
    expect(touch(h, 'b', flute)).toEqual({ press: [], half: [] });
    expect(touch({ press: ['c'], half: [] }, 'd', keys)).toEqual({ press: ['d'], half: [] });
  });
  it('know what is nearest', () => {
    const n = nearest(flute, { press: ['a', 'c'], half: [] })!;
    expect(n.of.notes).toEqual([62, 74]);
    expect(n.changes).toEqual([{ id: 'b', from: 0, to: 1 }]);
  });
  it('and a wide board is cut without breaking anything', () => {
    const parts = [0, 30, 60, 90, 200].map((x) => ({ at: [x, 0, 28, 10], look: 'key' }));
    const c = cuts(parts, 240, 2);
    expect(c).toHaveLength(3);
    expect(parts.some((p) => p.at[0] < c[1] - 1 && p.at[0] + 28 > c[1] + 1)).toBe(false);
    expect(cuts(parts, 240, 1)).toEqual([0, 240]);
    expect(cuts(parts, 230, 1, 5)).toEqual([5, 230]);
  });
});

describe('the marks', () => {
  it('keep the day it was passed and the best of all the tries', () => {
    const a = marked(undefined, 6, 10, 1);
    expect(passed(a)).toBe(false);
    const b = marked(a, 8, 10, 2),
      c = marked(b, 10, 10, 3),
      d = marked(c, 3, 10, 4);
    expect([b.at, c.at, d.at]).toEqual([2, 2, 2]);
    expect(honours(b)).toBe(false);
    expect(d).toEqual({ at: 2, best: 10, of: 10, tries: 4 });
    expect(honours(d)).toBe(true);
    expect(enough(10)).toBe(8);
  });
  it('make a diploma of all the subjects of a grade', () => {
    const r = Object.fromEntries(
      ['reading', 'rhythm', 'theory'].map((s) => [`${s}.1`, { at: 1, best: 9, of: 10, tries: 1 }]),
    );
    expect(whole(r, 1)).toBe(true);
    expect(whole(r, 1, 'flute')).toBe(false);
    r[examId(POSITIONS, 1, 'flute')] = { at: 1, best: 9, of: 10, tries: 1 };
    expect(whole(r, 1, 'flute')).toBe(true);
    expect(whole(r, 1, 'recorder')).toBe(false);
  });
  it('and of two copies nothing is lost', () =>
    expect(
      joined(
        { 'theory.1': { at: 5, best: 8, of: 10, tries: 2 }, 'theory.2': { best: 4, of: 10, tries: 1 } },
        { 'theory.1': { at: 3, best: 10, of: 10, tries: 1 } },
      ),
    ).toEqual({
      'theory.1': { at: 3, best: 10, of: 10, tries: 2 },
      'theory.2': { best: 4, of: 10, tries: 1 },
    }));
});

describe('the medals', () => {
  const st = (piece: string, x: Partial<PieceState> = {}) =>
      ({ piece, completed: 1, clean: 0, ...x }) as PieceState,
    card = (id: string) => ({ composer: id < 'c' ? 'Johann Sebastian Bach' : 'W. A. Mozart', subtitle: '' }),
    day = 864e5,
    have = (l: Medal[], id: string) => l.find((m) => m.id === id)!.have;
  const l = medals({
    states: { a: st('a', { clean: 1 }), c: st('c'), d: st('d', { completed: 0 }) },
    sessions: [0, 0, 1, 2].map(
      (d) => ({ at: 1e12 + d * day, seconds: 1800, piece: 'a', completed: true, accuracy: 0.97 }) as Session,
    ),
    card,
    exams: { 'theory.1': { at: 1, best: 10, of: 10, tries: 1 }, 'theory.2': { best: 2, of: 10, tries: 1 } },
    stars: 4,
    marks: [4.9, 5, 9.2],
    units: [2, 13],
  });
  it('count what was really done', () => {
    expect(
      ['works', 'clean', 'days', 'hours', 'units', 'exams', 'honours', 'people', 'stage', 'game'].map((x) =>
        have(l, x),
      ),
    ).toEqual([2, 1, 3, 2, 2, 1, 1, 2, 2, 4]);
    expect(l.find((m) => m.id === 'units')!.steps).toEqual([1, 5, 13]);
  });
  it('are won once and never lost', () => {
    const news = fresh(l, { 'works.1': 5 }).map((x) => `${x.medal.id}.${x.step}`);
    expect(news).toContain('days.3');
    expect(news).not.toContain('works.1');
    const m = { ...l[0], have: 0 };
    expect(height(m, { 'works.1': 5 })).toEqual({ at: 0, step: 1, next: 5 });
    expect(height(m, {})).toEqual({ at: -1, step: undefined, next: 1 });
  });
});
