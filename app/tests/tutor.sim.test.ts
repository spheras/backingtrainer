import { existsSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { measure } from '../scripts/traits';
import { nextRate } from '../src/core/practice';
import { SKILLS, type Skill, type Traits } from '../src/core/skills';
import {
  C,
  dayNo,
  gapOf,
  has,
  offer,
  replay,
  start,
  usual,
  weak,
  type Past,
  type Student,
} from '../src/core/tutor';
import { ratingFor } from '../src/core/verdict';
import type { Hearing, PieceCard, Session } from '../src/core/types';

/**
 * Four imaginary students against the real catalogue, for three months. It shows that the tutor is steady, and not that anybody learns:
 * they obey, and their difficulties are like those the tutor believes in. In the harsh world they are not quite, the microphone calls
 * 3 % of the right notes wrong, and some days are much worse than others.
 */
const DIR = 'public/content';
const DAY = 864e5,
  T0 = new Date(2026, 1, 2, 18).getTime();
interface Person {
  says: number;
  whole: number;
  off: Partial<Record<Skill, number>>;
  mic?: boolean;
  kids?: boolean;
  /** how kindly they judge themselves */ kind?: number;
  minutes: number;
  days: number[];
  away?: [number, number];
}
const PEOPLE: Record<string, Person> = {
  Ana: { says: 2, whole: 2.6, off: { high: -1 }, mic: true, minutes: 20, days: [1, 3, 5, 6] },
  Bruno: {
    says: 3,
    whole: 3.4,
    off: { keys: -0.8 },
    kind: 0.05,
    minutes: 30,
    days: [2, 4, 6],
    away: [30, 75],
  },
  Carla: { says: 3, whole: 5, off: { stamina: -1 }, mic: true, minutes: 45, days: [1, 2, 3, 4, 5] },
  Dani: { says: 1, whole: 1.6, off: {}, kids: true, minutes: 10, days: [1, 2, 3, 4, 5, 6] },
};
const WORLDS = { kind: { steep: C.steep, lie: 0, nerves: 0.2 }, harsh: { steep: 1, lie: 0.03, nerves: 0.4 } };

const index: PieceCard[] = existsSync(`${DIR}/index.json`)
    ? JSON.parse(readFileSync(`${DIR}/index.json`, 'utf8')).pieces
    : [],
  measured: Record<string, Traits> = index.length ? measure(DIR) : {},
  all = index.map((card) => ({ card, traits: measured[card.id] })),
  of = new Map(all.map((c) => [c.card.id, c]));

function run(name: string, n: number, world: keyof typeof WORLDS, sides: boolean) {
  const p = PEOPLE[name],
    W = WORLDS[world];
  let seed = n * 7919 + 13;
  const rnd = () => (seed = (Math.imul(seed, 1103515245) + 12345) >>> 0) / 2 ** 32,
    norm = () => Math.sqrt(-2 * Math.log(rnd() + 1e-9)) * Math.cos(2 * Math.PI * rnd()),
    right = (gap: number) => (1 - W.lie) / (1 + Math.exp(W.steep * gap - C.sure));
  const truth: Student = start(1);
  truth.whole.v = p.whole;
  for (const s of SKILLS) truth.side[s].d = (p.off[s] ?? 0) + 0.25 * norm();
  const sessions: Session[] = [],
    first: number[] = [],
    surprise: number[] = [],
    times: Record<string, number> = {};
  const now = (): Past =>
    replay(sessions, (id) => ({ traits: of.get(id)!.traits, kids: p.kids }), p.says, [], sides);
  for (let d = 0; d < 90; d++) {
    if (!p.days.includes(d % 7) || (p.away && d >= p.away[0] && d < p.away[1])) continue;
    const past = now();
    let clock = T0 + (11 * n + d) * DAY; // each one begins on another day: the proposals of a day are the same for everybody
    const play = (id: string, rate: number, slot: Session['slot']) => {
      const { card, traits } = of.get(id)!,
        nerves = W.nerves * norm(),
        g = gapOf(truth, traits, rate, times[id] ?? 0),
        y = Math.min(1, Math.max(0, right(g.all + nerves))),
        hit = (q: number, of: number) => Array.from({ length: of }, rnd).filter((x) => x < q).length;
      if (!times[id] && slot === 'work') first.push(y);
      const s: Session = {
        profile: 'x',
        piece: id,
        title: '',
        at: (clock += 1000 * (card.duration + 20)),
        seconds: card.duration / rate,
        rate,
        from: 0,
        to: 9,
        completed: true,
        solo: false,
        loops: 0,
        slot,
      };
      if (p.mic) {
        const ok = hit(y, traits.notes),
          few = Math.round(traits.notes * 0.12),
          by = Object.fromEntries(
            SKILLS.map((k) => [
              k,
              [hit(right(g.by[k] - 0.3 * Math.min(3, Math.log2(1 + (times[id] ?? 0))) + nerves), few), few],
            ]),
          ),
          heard: Hearing = { ok, wrong: traits.notes - ok, missing: 0, doubt: 0, by };
        s.accuracy = ok / traits.notes;
        s.takes = [{ rate, from: 0, to: 9, whole: true, at: s.at, heard }];
      } else if (!p.kids) {
        const z = y + p.kind! + 0.04 * norm();
        s.rating = z >= 0.95 ? 'clean' : z >= 0.75 ? 'some' : 'lost';
      }
      sessions.push(s);
      times[id] = (times[id] ?? 0) + 1;
      // Supposed: one learns from what is near
      const grow = (x: number) => 0.0025 * Math.exp(-(((x - 0.2) / 0.7) ** 2));
      const sides = SKILLS.map((k) => has(truth, k) + grow(g.by[k]));
      truth.whole.v += grow(g.by.whole);
      SKILLS.forEach((k, i) => (truth.side[k].d = sides[i] - usual(truth.whole.v, k)));
    };
    const o = offer(all, {
      day: dayNo(clock),
      student: past.student,
      lives: past.lives,
      kids: !!p.kids,
      season: false,
      focus: weak(past.student),
    });
    const work = o.find((x) => x.slot !== 'friend')!,
      begun = first.length,
      friend = o.find((x) => x.slot === 'friend'),
      one = of.get(work.piece)!.card.duration / 60 / work.rate + 0.4,
      turns = Math.max(1, Math.min(4, Math.floor((p.minutes * 0.7) / one)));
    let rate = work.rate;
    for (let i = 0; i < turns; i++) {
      play(work.piece, rate, 'work');
      const s = sessions.at(-1)!;
      rate = Math.min(
        1,
        nextRate(rate, s.rating ?? (s.accuracy === undefined ? 'clean' : ratingFor(s.accuracy))),
      );
    }
    if (first.length > begun) surprise.push(first.at(-1)! - work.chance);
    if (friend && p.minutes >= 20) play(friend.piece, 1, 'friend');
  }
  const past = now();
  return {
    error: Math.abs(past.student.whole.v - truth.whole.v),
    /** first tries that came out neither too well nor too badly */ zone: share(
      first,
      (y) => y >= 0.72 && y <= 0.95,
    ),
    /** what came out against what the tutor expected */ surprise: mean(surprise),
    weak: weak(past.student),
  };
}
const mean = (l: number[]) => l.reduce((a, b) => a + b, 0) / l.length,
  share = <T>(l: T[], f: (x: T) => boolean) => l.filter(f).length / l.length;

/** `sides`: with what the microphone says of each side, and without it, as in the app for now (core/coach.ts) */
const four = (name: string, world: keyof typeof WORLDS, sides: boolean) => {
  // With six of them, one unlucky student moved the mean more than a change of the tutor does
  const l = Array.from({ length: 12 }, (_, i) => run(name, i + 1, world, sides)),
    off = Object.keys(PEOPLE[name].off)[0];
  const r = {
    error: mean(l.map((x) => x.error)),
    zone: mean(l.map((x) => x.zone)),
    surprise: Math.abs(mean(l.map((x) => x.surprise))),
    found: share(l, (x) => !!x.weak && x.weak === off),
    silent: share(l, (x) => !x.weak),
  };
  if (process.env.TELL) console.log(name, world, sides, r);
  return r;
};
describe.skipIf(!index.length)('three months with four students', { timeout: 60_000 }, () => {
  for (const world of ['kind', 'harsh'] as const) {
    for (const name of ['Ana', 'Carla'])
      it(`${name}, in a ${world} world: hits the mark and finds the weak side`, () => {
        const r = four(name, world, true);
        expect(r.zone).toBeGreaterThan(0.75);
        expect(r.surprise).toBeLessThan(0.05);
        expect(r.found).toBeGreaterThan(0.7);
        // Carla said much less than she knows, and one side holds her back: with a bad microphone the tutor does not find it out by itself, and that is what “too easy” is for
        if (name === 'Ana' || world === 'kind') expect(r.error).toBeLessThan(0.8);
      });
    for (const name of ['Bruno', 'Dani'])
      it(`${name}, in a ${world} world: hits the mark, and names no side without a microphone`, () => {
        const r = four(name, world, true);
        expect(r.error).toBeLessThan(0.7);
        expect(r.zone).toBeGreaterThan(0.75);
        expect(r.surprise).toBeLessThan(0.1);
        expect(r.silent).toBe(1);
      });
    it(`by the level alone, in a ${world} world`, () => {
      const r = four('Ana', world, false);
      expect(r.zone).toBeGreaterThan(0.65);
      expect(r.surprise).toBeLessThan(0.1);
      expect(r.silent).toBe(1);
    });
  }
});
