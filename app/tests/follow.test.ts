import { beforeEach, describe, expect, it } from 'vitest';
import { Follower, type Place, type Written } from '../src/audio/follow';
import { along, lead, type Lead, type Step } from '../src/core/trail';
import type { TimeMap } from '../src/core/time';

const SR = 12000,
  hz = (m: number) => 440 * 2 ** ((m - 69) / 12);
let seed = 1;
const rnd = () => {
  seed = (seed * 16807) % 2147483647;
  return seed / 2147483647 - 0.5;
};
beforeEach(() => {
  seed = 1;
});
/** Six bars of four crotchets that are not alike */
const TUNE = [67, 69, 71, 74, 76, 74, 72, 69, 71, 71, 67, 74, 79, 78, 74, 71, 72, 76, 74, 66, 69, 66, 67, 62],
  NOTES: Written[] = TUNE.map((midi, i) => ({ t0: i / 2, t1: i / 2 + 0.46, midi, bar: i % 4 === 0 }));
type Played = { midi: number; long?: number; note?: number };
const some = (a: number, b: number): Played[] => TUNE.slice(a, b).map((midi, k) => ({ midi, note: a + k }));
const rest = (long: number): Played => ({ midi: 0, long });

/** Plays it, and says where the mark was in the middle of each thing that was played */
function play(l: Played[], { cents = 0, noise = 0.002, from = 0, long = 0.42, notes = NOTES } = {}) {
  let n = Math.round(0.6 * SR);
  const at = l.map((p) => {
      const a = n;
      n += Math.round((p.long ?? long) * SR);
      return [a, n];
    }),
    x = new Float32Array(n + SR).map(() => noise * rnd());
  l.forEach((p, k) => {
    const [a, b] = at[k];
    if (!p.midi) return;
    for (let i = a; i < b; i++) {
      const w = (2 * Math.PI * hz(p.midi + cents / 100) * (i - a)) / SR,
        e = Math.min(1, (i - a) / 240, (b - i) / 360);
      x[i] += 0.12 * e * (Math.sin(w) + 0.5 * Math.sin(2 * w + 1) + 0.2 * Math.sin(3 * w + 2));
    }
  });
  return { ...listen(x, from, notes), at };
}
function listen(x: Float32Array, from = 0, notes = NOTES) {
  const f = new Follower(notes, SR),
    way: Place[] = [f.place];
  f.go(from);
  way[0] = f.place;
  for (let k = 0; k < x.length; k += 256) {
    const p = f.feed(x.subarray(k, k + 256), k / SR);
    if (p) way.push(p);
  }
  return { f, way, where: (s: number) => way.findLast((p) => p.at <= s)!.i };
}
/** The notes that were marked when each written one had been sounding for `after` seconds */
function marks(l: Played[], o?: Parameters<typeof play>[1], after = 0.2) {
  const r = play(l, o);
  return l.map((p, k) => (p.note === undefined ? null : r.where(r.at[k][0] / SR + after) - p.note));
}

describe('the score follows the player', () => {
  it('goes from note to note, also with two alike', () => {
    expect(marks(some(0, 24)).filter((d) => d !== 0)).toEqual([]);
  });
  it('does not mind being a third of a semitone low, nor another speed', () => {
    const slow = marks(some(0, 24), { cents: -35, long: 0.8 });
    expect(slow.slice(3).filter((d) => d !== 0)).toEqual([]);
  });
  it('waits for whoever stops, and goes on with them', () => {
    const l = [...some(0, 9), rest(90), ...some(9, 24)],
      r = play(l),
      stop = r.at[9][0] / SR;
    for (const s of [0.5, 2, 30, 89]) expect(r.where(stop + s)).toBe(8);
    expect(r.way.findLast((p) => p.at < stop + 3)!.quiet).toBe(true);
    expect(marks(l).filter((d) => d)).toEqual([]);
  });
  it('waits on a note that is held', () => {
    const r = play([...some(0, 4), { midi: TUNE[4], long: 5 }]);
    expect(r.where(r.at[4][0] / SR + 4.5)).toBe(4);
  });
  it('goes back with them, and finds them in a few notes', () => {
    const d = marks([...some(0, 15), rest(0.5), ...some(8, 24)]);
    expect(d.slice(0, 15).filter((x) => x)).toEqual([]);
    expect(d.slice(16 + 4).filter((x) => x)).toEqual([]);
  });
  it('finds them when they skip ahead', () => {
    const d = marks([...some(0, 6), rest(0.5), ...some(12, 24)]);
    expect(d.slice(7 + 5).filter((x) => x)).toEqual([]);
  });
  it('never goes far away by itself, whatever it hears', () => {
    const far = [60, 61, 63, 65, 68, 70, 73, 75, 77, 80, 82, 80, 77, 75, 73, 70],
      long = [...TUNE, ...TUNE, ...far].map((midi, i) => ({
        t0: i / 2,
        t1: i / 2 + 0.46,
        midi,
        bar: i % 4 === 0,
      })),
      l = [...some(0, 6), ...far.map((midi) => ({ midi }))],
      r = play(l, { notes: long });
    expect(Math.max(...r.way.map((p) => p.i))).toBeLessThan(6 + 4 * 6);
  });
  it('forgives a wrong note, one that is missing and one too many', () => {
    const wrong = some(0, 24);
    wrong[6] = { midi: 73, note: 6 };
    const lost = [...some(0, 13), ...some(14, 24)],
      more = [...some(0, 13), { midi: 77 }, ...some(13, 24)];
    for (const l of [wrong, lost, more]) {
      const d = marks(l);
      expect(d.filter((x) => x && Math.abs(x) > 1)).toEqual([]);
      expect(d.slice(16).filter((x) => x)).toEqual([]);
    }
  });
  it('stays where it is with silence and noise, and a row of knocks takes it one note at most', () => {
    const x = new Float32Array(SR * 20).map((_, i) => (i > SR * 8 ? 0.05 : 0.002) * rnd());
    expect(listen(x, 8).way.filter((p) => p.i !== 7)).toEqual([]);
    for (let s = 2; s < 8; s++) for (let i = 0; i < 300; i++) x[s * SR + i] += (1 - i / 300) * rnd();
    expect(listen(x, 8).way.filter((p) => p.i !== 7 && p.i !== 8)).toEqual([]);
  });
  it('starts where it is told', () => {
    expect(marks(some(12, 24), { from: 12 }).filter((d) => d)).toEqual([]);
    const r = play(some(0, 4));
    r.f.go(16);
    expect(r.f.place).toMatchObject({ i: 15, quiet: true });
  });
});

describe('the way through the score', () => {
  const map = { sec: (q: number) => q / 2 } as TimeMap,
    notes: Lead[] = lead(
      [
        [0, 1, 67],
        [1, 1, 69],
        [4, 0, 72], // a grace
        [4, 2, 71],
      ] as Parameters<typeof lead>[0],
      map,
      [
        { q: 0, end: 4 },
        { q: 4, end: 8 },
      ] as Parameters<typeof lead>[2],
    ),
    step = (t: number, i: number, quiet = false): Step => ({ t, on: t, i, pace: 1, quiet });
  it('takes the notes of the player, and which ones begin a bar', () => {
    expect(notes.map((n) => [n.t0, n.midi, n.bar])).toEqual([
      [0, 67, true],
      [0.5, 69, false],
      [2, 71, true],
    ]);
  });
  it('advances within a note and never gets to the next one', () => {
    const l = [step(10, 0)];
    let last = -1;
    for (let t = 10; t < 40; t += 0.05) {
      const x = along(l, t, notes);
      expect(x).toBeGreaterThanOrEqual(last);
      expect(x).toBeLessThan(0.5);
      last = x;
    }
  });
  it('goes into a rest only when nothing sounds', () => {
    expect(along([step(10, 1)], 30, notes)).toBeLessThan(1);
    const quiet = along([step(10, 1), { ...step(10.6, 1, true), on: 10 }], 30, notes);
    expect(quiet).toBeGreaterThan(1.5);
    expect(quiet).toBeLessThan(2);
  });
  it('waits at the note that has been chosen', () => {
    expect(along([{ ...step(10, 1, true), wait: 2 }], 90, notes)).toBe(2);
  });
});
