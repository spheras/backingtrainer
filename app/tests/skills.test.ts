import { existsSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { measure } from '../scripts/traits';
import { attach, hearing, note } from '../src/core/heard';
import { asks, rough, SKILLS, tests, traits, type Tune } from '../src/core/skills';
import type { Hearing, PieceCard, Take } from '../src/core/types';

type Note = [quarter: number, quarters: number, midi: number];
/** At 60, so that a quarter is a second */
const tune = (solo: Note[], keyName = 'C major', beat = 1): Tune => ({
  solo,
  map: { q: [0, 400], t: [0, 400] },
  beat,
  keyName,
});
const scale = (n: number, d = 1): Note[] =>
  Array.from({ length: n }, (_, i) => [i * d, d, 60 + [0, 2, 4, 5, 7, 9, 11][i % 7]]);

describe('what a score asks for', () => {
  it('the ends of the voice, but for one note in a hundred', () => {
    const l = scale(200);
    l[50] = [50, 1, 96];
    expect(traits(tune(l), 3)).toMatchObject({ hi: 71, lo: 60, notes: 200, points: 3 });
    l[51] = [51, 1, 95];
    l[52] = [52, 1, 95];
    expect(traits(tune(l), 3).hi).toBe(95);
  });
  it('the signature, and the notes foreign to it', () => {
    expect(traits(tune(scale(70)), 1)).toMatchObject({ sig: 0, foreign: 0 });
    // The same notes in E♭: the E, the A and the B are foreign there
    expect(traits(tune(scale(70), 'E♭ major'), 1)).toMatchObject({ sig: 3, foreign: 0.429 });
    expect(traits(tune(scale(70), 'A minor'), 1).foreign).toBe(0);
  });
  it('the fast notes, in the time that they really last', () => {
    expect(traits(tune(scale(40, 0.25)), 1).nps).toBe(4);
    const t = tune(scale(40, 0.25));
    t.map = { q: [0, 400], t: [0, 200] };
    expect(traits(t, 1).nps).toBe(8);
  });
  it('the figures, and the notes held over the beat', () => {
    expect(traits(tune(scale(40)), 1)).toMatchObject({ kinds: 1, sync: 0 });
    const l: Note[] = Array.from({ length: 20 }, (_, i): Note[] => [
      [i * 2, 0.5, 60],
      [i * 2 + 0.5, 1, 62],
      [i * 2 + 1.5, 0.5, 64],
    ]).flat();
    expect(traits(tune(l), 1)).toMatchObject({ kinds: 2, sync: 0.333 });
  });
  it('the leaps over a fifth', () => {
    const l: Note[] = [60, 67, 60, 69, 60].map((m, i) => [i, 1, m]);
    expect(traits(tune(l), 1).leap).toBe(0.4);
  });
  it('the longest stretch without two seconds of rest', () => {
    const l = scale(30);
    expect(traits(tune(l), 1).span).toBe(30);
    // A beat of rest is only a breath; two are a rest
    expect(traits(tune(l.map(([q, d, m]) => [q > 9 ? q + 1 : q, d, m])), 1).span).toBe(31);
    expect(traits(tune(l.map(([q, d, m]) => [q > 9 ? q + 2 : q, d, m])), 1).span).toBe(20);
  });
  it('slower, the fingers rest and the breath does not', () => {
    const t = traits(tune(scale(60, 0.25)), 5),
      a = asks(t),
      b = asks(t, 0.7);
    expect(b.fingers).toBeLessThan(a.fingers);
    expect(b.whole).toBeLessThan(a.whole);
    expect(b.stamina).toBeGreaterThanOrEqual(a.stamina);
    expect([b.high, b.keys, b.leaps]).toEqual([a.high, a.keys, a.leaps]);
  });
});

const DIR = 'public/content';
describe.skipIf(!existsSync(`${DIR}/index.json`))('the catalogue', () => {
  const cards: PieceCard[] = existsSync(`${DIR}/index.json`)
      ? JSON.parse(readFileSync(`${DIR}/index.json`, 'utf8')).pieces
      : [],
    all = cards.length ? measure(DIR) : {};
  it('every piece has traits, and all of them are numbers', () => {
    for (const c of cards) {
      expect(all[c.id], c.id).toBeDefined();
      for (const s of ['whole', ...SKILLS] as const)
        expect(asks(all[c.id])[s], `${c.id} ${s}`).toBeGreaterThan(0);
      for (const s of SKILLS) expect(asks(rough(c))[s]).toBeGreaterThan(0);
    }
  });
  it('higher levels ask for more', () => {
    for (const s of ['whole', 'high', 'fingers', 'leaps'] as const) {
      const mean = [1, 2, 3, 4, 5].map((n) => {
        const l = cards.filter((c) => c.level === n).map((c) => asks(all[c.id])[s]);
        return l.reduce((a, x) => a + x, 0) / l.length;
      });
      expect(mean, s).toEqual([...mean].sort((a, b) => a - b));
    }
  });
});

describe('what the microphone found out', () => {
  // Eight low notes and two high ones, two bars of five
  const solo: Note[] = [60, 62, 64, 65, 67, 84, 60, 62, 64, 86].map((m, i) => [i, 1, m]),
    p = tune(solo),
    at = solo.map((n) => n[0]),
    report = (bad: number[], more = {}) =>
      ({
        ok: 10 - bad.length,
        wrong: bad.length,
        missing: 0,
        doubt: 0,
        deaf: false,
        lean: 0.0123,
        accuracy: 1 - bad.length / 10,
        notes: solo.map((_, i) => ({ v: bad.includes(i) ? 'wrong' : 'ok', off: 0.01 })),
        ...more,
      }) as never;
  const bar = (q: number) => Math.floor(q / 5);
  it('which side the mistakes were on, and in which bars', () => {
    expect(tests(p).high(5) && tests(p).high(9) && !tests(p).high(0)).toBe(true);
    const h = hearing(p, at, report([5, 9]), bar)!;
    expect(h).toMatchObject({ ok: 8, wrong: 2, bad: { 1: 2 }, lean: 0.012, spread: 0.01 });
    expect(h.by!.high).toEqual([0, 2]);
    expect(h.by!.leaps![1]).toBeGreaterThan(0);
    expect(h.by!.rhythm).toEqual([10, 10]);
    expect(h.cents).toBeUndefined();
  });
  it('says nothing of what it did not hear, nor of the notes in doubt', () => {
    expect(hearing(p, at, report([], { deaf: true }), bar)).toBeUndefined();
    const h = hearing(p, at, report([], { notes: solo.map(() => ({ v: 'doubt' })), doubt: 10, ok: 0 }), bar)!;
    expect(h.by).toBeUndefined();
    expect(h.bad).toBeUndefined();
  });
  it('keeps the tuning if this ear tells it', () => {
    const notes = solo.map((_, i) => ({ v: 'ok', cents: i === 0 ? 10 : i === 6 ? 14 : undefined }));
    expect(hearing(p, at, report([], { notes }), bar)!.cents).toEqual({ 60: [12, 2] });
    expect(hearing(p, at, report([], { notes }), bar, 442)!.cents).toEqual({ 60: [4, 2] }); // against the A that was chosen
  });
  it('laps alike are counted, and a verdict goes to one of them', () => {
    const l: Take[] = [],
      lap = (rate: number): Take => ({ rate, from: 0, to: 3, whole: false, at: 1 }),
      h = { ok: 1, wrong: 0, missing: 0, doubt: 0 } as Hearing;
    for (const r of [0.6, 0.6, 0.6, 0.7]) note(l, lap(r));
    expect(l.map((x) => [x.rate, x.n])).toEqual([
      [0.6, 3],
      [0.7, undefined],
    ]);
    attach(l, { rate: 0.6, from: 0 }, h);
    expect(l.map((x) => [x.rate, x.n, !!x.heard])).toEqual([
      [0.6, 2, false],
      [0.6, undefined, true],
      [0.7, undefined, false],
    ]);
    attach(l, { rate: 0.9, from: 0 }, h); // of a time through that was not written down
    expect(l.filter((x) => x.heard).length).toBe(1);
  });
  it('a very long visit does not grow for ever', () => {
    const l: Take[] = [];
    for (let i = 0; i < 90; i++) note(l, { rate: i / 100, from: 0, to: 3, whole: false, at: i });
    expect([l.length, l.at(-1)!.at]).toEqual([40, 89]);
  });
});
