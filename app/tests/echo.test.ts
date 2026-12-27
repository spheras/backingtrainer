import { describe, expect, it } from 'vitest';
import { Echo, LONGEST, Notes, phrase, pool, pools, SHORTEST } from '../src/core/echo';

const dice = (seed: number) => () => {
  seed = (seed * 1103515245 + 12345) % 2147483648;
  return seed / 2147483648;
};
const TIMES = Array.from({ length: 200 }, (_, i) => dice(i + 1));

describe('the notes of a game', () => {
  it('are neighbours that are known, with a home among them', () => {
    expect(pools([83, 81, 79])).toEqual([{ home: 79, notes: [79, 81, 83] }]);
    const l = pools([60, 62, 64, 65, 67, 69, 70, 71, 72]);
    expect(l).toContainEqual({ home: 60, notes: [60, 62, 64, 65, 67] });
    expect(l).toContainEqual({ home: 65, notes: [65, 67, 69, 70, 72] });
    for (const { home, notes } of l) {
      expect(notes).toContain(home);
      expect(notes.length).toBeLessThan(6);
      notes.slice(1).forEach((n, i) => expect(n - notes[i]).toBeLessThan(3));
    }
  });
  it('are the ones there are, for whoever hardly knows any', () => {
    expect(pool([83])).toEqual({ home: 83, notes: [83] });
    expect(pool([83, 81])).toEqual({ home: 81, notes: [81, 83] });
  });
});

describe('what the teacher plays', () => {
  const g = { home: 79, notes: [79, 81, 83] };
  it('has the notes that were asked for, fills whole bars and uses nothing else', () => {
    for (let n = SHORTEST; n <= LONGEST; n++)
      for (const d of TIMES) {
        const l = phrase(g, n, n % 2 > 0, d);
        expect(l.length).toBe(n);
        expect(l.every((x) => g.notes.includes(x[2]))).toBe(true);
        const [q, len] = l[n - 1];
        expect((q + len) % 4).toBe(0);
        l.slice(1).forEach((x, i) => expect(x[0]).toBe(l[i][0] + l[i][1]));
        expect(new Set(l.map((x) => x[2])).size).toBeGreaterThan(1);
      }
  });
  it('comes to rest at home, or stays in the air if it is a question', () => {
    for (const d of TIMES) {
      expect(phrase(g, 5, false, d)[4][2]).toBe(79);
      expect(phrase(g, 5, true, d)[4][2]).not.toBe(79);
    }
  });
  it('is only rhythm, with a single note', () => {
    expect(phrase({ home: 83, notes: [83] }, 4).map((x) => x[2])).toEqual([83, 83, 83, 83]);
  });
});

/** Played in frames of 16 ms: [midi or silence, ms] */
function played(l: [number | null, number][]) {
  const out: [number, boolean][] = [],
    n = new Notes((m, _, held) => out.push([m, held]));
  let at = 0;
  for (const [m, ms] of l) for (const end = at + ms; at < end; at += 16) n.hear(m, at, 16);
  return out;
}
describe('what comes back', () => {
  const back = (want: number[], l: [number | null, number][]) => {
    const e = new Echo(want);
    for (const x of played(l)) e.hear(...x);
    return e;
  };
  it('tells the notes, and not what is passed through between them', () => {
    expect(
      played([
        [79, 300],
        [80, 50],
        [81, 300],
      ]),
    ).toEqual([
      [79, false],
      [81, false],
    ]);
  });
  it('counts, in any octave', () => {
    const e = back(
      [79, 81, 83],
      [
        [67, 400],
        [69, 400],
        [71, 200],
      ],
    );
    expect([e.done, e.strays]).toEqual([true, 0]);
  });
  it('knows the same note twice, tongued or only held for longer', () => {
    expect(
      back(
        [79, 79, 81],
        [
          [79, 250],
          [null, 60],
          [79, 250],
          [81, 200],
        ],
      ).done,
    ).toBe(true);
    expect(
      back(
        [79, 79, 81],
        [
          [79, 700],
          [81, 200],
        ],
      ).done,
    ).toBe(true);
    expect(
      back(
        [79, 79, 81],
        [
          [79, 200],
          [81, 200],
        ],
      ).done,
    ).toBe(false);
  });
  it('waits while one looks for it, and says where it is', () => {
    const e = back(
      [79, 83, 81],
      [
        [79, 300],
        [81, 300],
      ],
    );
    expect([e.at, e.strays, e.off]).toEqual([1, 1, 2]);
    e.hear(83, false);
    e.hear(81, false);
    expect([e.done, e.strays]).toEqual([true, 1]);
    expect(
      back(
        [79, 81],
        [
          [79, 900],
          [84, 300],
        ],
      ).off,
    ).toBe(-3);
  });
});
