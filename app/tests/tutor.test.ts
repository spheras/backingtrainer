import { describe, expect, it } from 'vitest';
import type { Traits } from '../src/core/skills';
import {
  chance,
  dayNo,
  gapOf,
  has,
  offer,
  replay,
  start,
  startRate,
  verdict,
  weak,
  type Candidate,
  type Now,
  type Past,
} from '../src/core/tutor';
import type { PieceCard, Session } from '../src/core/types';

const DAY = 864e5,
  T = new Date(2026, 2, 2, 18).getTime();
/** Greensleeves, as the build measures it */
const GREEN: Traits = {
  hi: 86,
  lo: 62,
  sig: 1,
  foreign: 0.185,
  nps: 5,
  kinds: 5,
  sync: 0.02,
  leap: 0.02,
  span: 90,
  notes: 150,
  points: 7.1,
};
const work = (id: string, level: number, x: Partial<PieceCard> = {}): Candidate => ({
  card: {
    id,
    level,
    title: id,
    composer: 'C' + (id.charCodeAt(id.length - 1) % 5),
    collection: 'Songs',
    keyName: 'G major',
    duration: 90,
    ...x,
  } as PieceCard,
  traits: {
    hi: 76 + level,
    lo: 64,
    sig: 1,
    foreign: 0.01,
    nps: 1.5 + level / 2,
    kinds: 3,
    sync: 0,
    leap: 0.01 * level,
    span: 40,
    notes: 100,
    points: [0, 1.4, 3, 5, 7.5, 10][level],
  },
});
const ALL = [1, 2, 3, 4, 5].flatMap((l) => Array.from({ length: 9 }, (_, i) => work(`p${l}${i}`, l))),
  of = (id: string) => ALL.find((c) => c.card.id === id);
const s = (piece: string, day: number, x: Partial<Session> = {}): Session => ({
  profile: 'a',
  piece,
  title: piece,
  at: T + day * DAY,
  seconds: 300,
  rate: 1,
  from: 0,
  to: 20,
  completed: true,
  solo: false,
  loops: 0,
  ...x,
});
const past = (l: Session[], level = 3, nudges: Parameters<typeof replay>[3] = [], sides = false) =>
  replay(l, of, level, nudges, sides);
const now = (p: Past, day: number, x: Partial<Now> = {}): Now => ({
  day: dayNo(T) + day,
  student: p.student,
  lives: p.lives,
  kids: false,
  season: false,
  ...x,
});

describe('how hard a work is for a student', () => {
  it('Greensleeves, for a newcomer that says Intermediate', () => {
    const st = start(3),
      g = gapOf(st, GREEN);
    expect([g.asks.whole, g.asks.high, g.asks.keys].map((x) => +x.toFixed(2))).toEqual([4.37, 3.6, 3.15]);
    expect([has(st, 'whole'), has(st, 'high'), has(st, 'keys')]).toEqual([3.7, 2, 2.32]);
    expect(g.hardest).toBe('high');
    expect(g.all).toBeCloseTo(1.45, 1);
    expect(chance(g.all)).toBeCloseTo(0.5, 1);
    // The speed is not the problem, so it is not the answer
    expect(chance(gapOf(st, GREEN, 0.6).all) - chance(g.all)).toBeLessThan(0.05);
    expect(startRate(st, GREEN)).toBeGreaterThan(0.75);
  });
  it('the more it has been played, the closer it is', () => {
    const at = (n: number) => gapOf(start(3), GREEN, 1, n).all;
    expect(at(0)).toBeGreaterThan(at(1));
    expect(at(1)).toBeGreaterThan(at(7));
    expect(at(1000)).toBeCloseTo(at(0) - 0.9, 5);
  });
});

describe('the past, told again', () => {
  it('without sessions, the level that was said', () => {
    for (const n of [1, 2, 3, 4, 5]) expect(past([], n)).toMatchObject({ level: n, lives: {}, steps: [] });
  });
  const l = [
    s('p30', 0, { rating: 'some', rate: 0.8 }),
    s('p31', 1, { accuracy: 0.97 }),
    s('p32', 2, { accuracy: 0.6 }),
  ];
  it('always the same, in whatever order it comes; and nothing is left of what is deleted', () => {
    expect(past([...l].reverse())).toEqual(past(l));
    expect(past(l)).not.toEqual(past(l.slice(1)));
    expect(past([])).toEqual(past([]));
    expect(past([]).student).toEqual(start(3));
  });
  it('what does not count teaches nothing: somebody else playing, music without the app', () => {
    const none = past([]).student;
    expect(past(l.map((x) => ({ ...x, skip: true }))).student).toEqual(none);
    expect(past(l.map((x) => ({ ...x, manual: true }))).student).toEqual(none);
    expect(past([s('gone', 0, { accuracy: 1 })]).student).toEqual(none);
  });
  it('clean at sight goes up, wrong goes down, and an easy work proves little', () => {
    const v = (x: Session, level = 3) => past([x], level).student.whole.v;
    expect(v(s('p40', 0, { accuracy: 0.97 }))).toBeGreaterThan(3.7);
    expect(v(s('p30', 0, { accuracy: 0.4 }))).toBeLessThan(3.7);
    expect(v(s('p10', 0, { accuracy: 1 }), 4)).toBeCloseTo(4.9, 1);
    expect(v(s('p40', 0, { rating: 'clean' }))).toBeGreaterThan(3.7);
  });
  it('when the player corrects the microphone, the player is right', () => {
    const x = s('p30', 0, { accuracy: 0.6, rating: 'lost' });
    expect(verdict(x)).toMatchObject({ right: 0.6 });
    expect(verdict({ ...x, rating: 'clean', edited: T })).toEqual({ right: 0.96, said: 'clean' });
  });
  it('two clean days, and it is learnt; it goes on being it', () => {
    const c = (d: number) => s('p30', d, { rating: 'clean' });
    expect(past([c(0), { ...c(0), at: T + 36e5 }]).lives.p30.now).toBe('working');
    const p = past([c(0), c(1)]);
    expect(p.lives.p30.now).toBe('learnt');
    expect(p.steps.at(-1)!.learnt).toEqual(['p30']);
    expect(past([c(0), c(1), s('p30', 9, { rating: 'lost' })]).lives.p30).toMatchObject({
      now: 'learnt',
      every: 2,
    });
  });
  it('without getting anywhere, it rests for a while', () => {
    const p = past([0, 1, 2, 3, 4, 5].map((d) => s('p40', d, { accuracy: 0.8, rate: 0.8 })));
    expect(p.lives.p40.until).toBe(dayNo(T) + 15);
    expect(offer(ALL, now(p, 6)).some((o) => o.piece === 'p40')).toBe(false);
    expect(offer(ALL, now(p, 15)).find((o) => o.piece === 'p40')?.why).toBe('back-to');
  });
  it('“too easy” is half a step, and another level said later does not rewrite the past', () => {
    expect(past([], 3, [{ at: T, by: 0.5 }]).student.whole.v).toBeCloseTo(4.2, 5);
    const p = past([s('p30', 0, { rating: 'some' })], 3, [{ at: T + DAY, to: 5 }]);
    expect(p.level).toBe(5);
    expect(p.steps[0].v).toBe(3.7);
  });
  it('the sides, only from the microphone, and against each other', () => {
    const by = (high: number) => ({
        high: [high, 20] as [number, number],
        fingers: [19, 20] as [number, number],
        leaps: [19, 20] as [number, number],
      }),
      l = (high: number) =>
        Array.from({ length: 8 }, (_, d) =>
          s(`p3${d}`, d, {
            accuracy: 0.8,
            takes: [
              {
                rate: 1,
                from: 0,
                to: 20,
                whole: true,
                at: T,
                heard: { ok: 80, wrong: 20, missing: 0, doubt: 0, by: by(high) },
              },
            ],
          }),
        );
    expect(weak(past(l(9), 3, [], true).student)).toBe('high');
    expect(weak(past(l(19), 3, [], true).student)).toBe(null);
    expect(weak(past(l(9)).student)).toBe(null);
    const said = l(9).map((x) => ({ ...x, accuracy: undefined, takes: undefined, rating: 'lost' as const }));
    expect(weak(past(said, 3, [], true).student)).toBe(null);
  });
});

describe('what is proposed', () => {
  const clean = (id: string, d: number) => [s(id, d, { rating: 'clean' }), s(id, d + 1, { rating: 'clean' })];
  it('to a newcomer, three new works at their level, each with its reason', () => {
    const o = offer(ALL, now(past([]), 0));
    expect(o.map((x) => [x.slot, x.why])).toEqual(Array(3).fill(['new', 'begin']));
    expect(new Set(o.map((x) => x.piece)).size).toBe(3);
    for (const x of o) expect(Math.abs(of(x.piece)!.card.level - 3)).toBeLessThan(2);
  });
  it('later, something to go on with, something new and an old friend', () => {
    const p = past([...clean('p20', 0), s('p30', 8, { rating: 'some', rate: 0.8 })]),
      o = offer(ALL, now(p, 9));
    expect(o.map((x) => [x.slot, x.why])).toEqual([
      ['work', 'same'],
      ['new', expect.any(String)],
      ['friend', 'since'],
    ]);
    expect([o[0].piece, o[0].rate, o[2].piece]).toEqual(['p30', 0.8, 'p20']);
  });
  it('at most one old friend, and always a reason', () => {
    const p = past(['p20', 'p21', 'p22', 'p30'].flatMap((id, i) => clean(id, i * 2)));
    for (let d = 8; d < 80; d += 7) {
      const o = offer(ALL, now(p, d));
      expect(o.length).toBe(3);
      expect(o.filter((x) => x.slot === 'friend').length).toBeLessThan(2);
      for (const x of o) expect(x.why).toBeTruthy();
    }
  });
  it('never what was refused, put off, out of season, or not there any more', () => {
    const p = past([s('p30', 0, { rating: 'some' }), s('p99', 0, { completed: true, rating: 'some' })]),
      first = offer(ALL, now(p, 1)).map((o) => o.piece),
      n = now(p, 1, { no: new Set(first.slice(0, 2)), later: { [first[2]]: dayNo(T) + 9 } });
    const o = offer(ALL, n).map((x) => x.piece);
    expect(o.length).toBe(3);
    expect(o.filter((x) => first.includes(x) || x === 'p99')).toEqual([]);
    const carols = ALL.map((c) => ({ ...c, card: { ...c.card, collection: 'Christmas' } }));
    expect(offer(carols, now(past([]), 0))).toEqual([]);
    expect(offer(carols, now(past([]), 0, { season: true })).length).toBe(3);
  });
  it('children get the songs of children, and the others do not', () => {
    const mixed = ALL.map((c, i) => ({ ...c, card: { ...c.card, kids: i % 2 === 0 } }));
    for (const kids of [true, false])
      for (const o of offer(mixed, now(past([], 1), 0, { kids })))
        expect(mixed.find((c) => c.card.id === o.piece)!.card.kids).toBe(kids);
  });
  it('“another one” goes round those that suit, and comes back', () => {
    const n = now(past([]), 0),
      at = (k: number) => offer(ALL, n, { new: k })[0],
      many = at(0).others + 1;
    const base = offer(ALL, n).map((o) => o.piece),
      other = offer(ALL, n, { new: 1 }).map((o) => o.piece);
    expect(base).not.toContain(other[0]);
    expect(other.slice(1)).toEqual(base.slice(1)); // the others do not move
    expect(at(many).piece).toBe(at(0).piece);
  });
  it('after a time away, first something that is known', () => {
    const p = past(clean('p20', 0));
    expect(offer(ALL, now(p, 60), {}, true)[0]).toMatchObject({
      slot: 'friend',
      why: 'welcome',
      piece: 'p20',
    });
  });
  it('does not put two movements of a work side by side', () => {
    const sonata = [1, 2, 3].map((n) => work(`sonata-${n}`, 3)),
      o = offer([...sonata, work('x', 3), work('y', 3)], now(past([]), 0));
    expect(o.filter((x) => x.piece.startsWith('sonata')).length).toBe(1);
  });
  it('with an empty catalogue, nothing', () => expect(offer([], now(past([]), 0))).toEqual([]));
});
