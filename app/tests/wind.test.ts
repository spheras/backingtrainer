import { describe, expect, it } from 'vitest';
import { Floor, likeness, passing, Round, same, stretches, tear, WAYS, type Scrap } from '../src/core/wind';

/** So many bars of three quarters, a quarter a second */
const bars = (n: number, beats = 3, up = 0) => [
  ...(up ? [{ q: 0, end: up }] : []),
  ...Array.from({ length: n }, (_, i) => ({ q: up + i * beats, end: up + (i + 1) * beats })),
];
const sec = (q: number) => q;
/** A scale that never says the same twice */
const tune = (n: number, from = 0) =>
  Array.from({ length: n }, (_, i): [number, number, number] => [from + i, 1, 60 + ((i * 7) % 23)]);
const [breeze, wind, gale, storm] = WAYS;
/** Dice that always say the same, one after another */
const dice = (...l: number[]) => {
  let k = 0;
  return () => l[k++ % l.length];
};
const page = (n = 24) => tear(bars(n), tune(n * 3), sec, breeze);

describe('the page is torn', () => {
  it('in pieces that last what they should', () => {
    const l = page();
    expect(l).toHaveLength(12);
    expect(l.every((s) => s.until - s.at === 6 && s.to - s.from === 1)).toBe(true);
  });
  it('with more bars if they go by quickly, and with four rather than three', () => {
    const quick = (q: number) => q * 0.4;
    expect(tear(bars(16), tune(48), quick, breeze)[0].to).toBe(3); // 1.2 s each bar: four, 4.8
    const few = Array.from({ length: 24 }, (_, i): [number, number, number] => [i * 3, 3, 60 + i]);
    expect(tear(bars(24), few, (q) => q * 0.55, breeze)[0].to).toBe(3); // three would do, and there is little to read
  });
  it('bar by bar in a storm, if the music is slow', () => {
    expect(tear(bars(8), tune(24), sec, storm)).toHaveLength(8);
    expect(tear(bars(8), tune(24), (q) => q / 2, storm)).toHaveLength(4);
  });
  it('but not so small that there is nothing to know them by', () => {
    // Two notes in each bar, as in a canon that begins slowly
    const slow = Array.from({ length: 16 }, (_, i): [number, number, number] => [i * 2, 2, 60 + i]);
    const l = tear(bars(8, 4), slow, sec, storm);
    expect(l).toHaveLength(4);
    expect(l.some((s) => s.given)).toBe(false);
  });
  it('and the notes before the first bar go with it, and what is left over with the last', () => {
    const l = tear(bars(9, 3, 1), tune(28), sec, breeze);
    expect([l[0].from, l[0].to]).toEqual([0, 2]);
    expect(l[l.length - 1].to).toBe(9);
    expect(l.every((s, i) => !i || s.from === l[i - 1].to + 1)).toBe(true);
  });
  it('and nobody is asked for a piece with hardly any notes', () => {
    const l = tear(bars(8), tune(18, 6), sec, breeze);
    expect(l.map((s) => s.given)).toEqual([true, false, false, false]);
    expect(new Round(l, breeze).asked).toBe(3);
  });
});

describe('two that sound the same', () => {
  /** A verse, and the same verse */
  const verse = tune(12),
    l = tear(bars(8), [...verse, ...verse.map(([q, d, m]) => [q + 12, d, m] as const)], sec, breeze);
  it('are the same for everybody', () => {
    expect(same(l[0], l[2])).toBe(true);
    expect(same(l[0], l[1])).toBe(false);
    expect(likeness(l[0], l[2])).toBeCloseTo(1);
  });
  it('and either of them is right', () => {
    const r = new Round(l, breeze);
    expect(r.touch(l[2], 1)).toEqual({ is: 'glued', at: 0, soon: true });
    expect(r.wrong).toBe(0);
    // The one that was left serves for the other place
    r.touch(l[1], 7);
    expect(r.touch(l[0], 13)).toMatchObject({ is: 'glued', at: 2 });
  });
  it('and they are never on the floor together, but for the two that come next', () => {
    const f = new Floor(new Round(l, wind), wind, []);
    f.fill();
    const on = [...f.on];
    expect(on.some((a, i) => on.some((b, j) => j > i && same(a, b)))).toBe(false);
  });
});

describe('a time through the work', () => {
  it('what sounds is right, and nothing else', () => {
    const l = page(),
      r = new Round(l, breeze);
    expect(r.sounding(-1)).toBe(-1);
    expect(r.touch(l[1], 1)).toEqual({ is: 'wrong', stranger: false });
    expect(r.touch(l[0], 5)).toEqual({ is: 'glued', at: 0, soon: false });
    // The next one has not begun
    expect(r.touch(l[1], 5)).toEqual({ is: 'waiting' });
    expect(r.wrong).toBe(1);
    // but a finger that goes a hair before is right
    expect(r.touch(l[1], 5.7)).toMatchObject({ is: 'glued', at: 1 });
  });
  it('a piece can still be found while the next one begins, and then the wind takes it', () => {
    const l = page(),
      r = new Round(l, breeze);
    expect(r.open(7)).toEqual([0, 1]);
    expect(r.pass(7)).toEqual([]);
    expect(r.pass(6 + 6 * breeze.grace)).toEqual([0]);
    expect(r.touch(l[0], 11)).toMatchObject({ is: 'wrong' });
    expect(r.gaps[0]).toBe(0);
  });
  it('always gets to the end, and says what was found', () => {
    const l = page(),
      r = new Round(l, breeze);
    for (const s of l) if (s.i % 3) r.touch(s, s.at + 1);
    r.pass(Infinity);
    expect(r.glued + r.gaps.length).toBe(l.length);
    expect(r.share).toBeCloseTo(8 / 12);
    expect(r.longest).toBe(8);
  });
  it('touching everything is not finding it', () => {
    const l = page(),
      r = new Round(l, breeze);
    for (const s of l) {
      for (const x of l) if (x.i > s.i && x.i < s.i + 3) r.touch(x, s.at + 1);
      r.touch(s, s.at + 2);
    }
    expect(r.gaps).toEqual([]);
    expect(r.share).toBeLessThan(0.5);
  });
  it('and only the gaps are asked for the next time', () => {
    const l = page(),
      r = new Round(l, breeze, [3, 4]);
    expect(r.asked).toBe(2);
    expect(r.touch(l[0], 1)).toEqual({ is: 'waiting' });
    expect(r.touch(l[3], 19)).toMatchObject({ at: 3 });
  });
});

describe('the floor', () => {
  const all = (w: (typeof WAYS)[number], strangers: Scrap[] = []) => {
    const l = tear(bars(24), tune(72), sec, breeze),
      r = new Round(l, w),
      f = new Floor(r, w, strangers, dice(0.1, 0.7, 0.4, 0.95));
    return { l, r, f };
  };
  const others = tear(
    bars(12),
    tune(36).map(([q, d, m]) => [q, d, m + 1] as const),
    sec,
    breeze,
  );
  it('has the piece that sounds and the one that comes after, always, until the end', () => {
    for (const w of WAYS) {
      const { l, r, f } = all(w, passing(others, l0()));
      f.fill();
      for (const s of l) {
        expect(f.on.has(s), `${w.id} ${s.i}`).toBe(true);
        if (l[s.i + 1]) expect(f.on.has(l[s.i + 1])).toBe(true);
        expect(f.on.size).toBe(w.floor);
        const x = r.touch(s, s.at + 1);
        expect(x.is).toBe('glued');
        f.take(s);
        f.fill();
      }
      expect(f.on.size).toBe(0);
    }
  });
  it('is as easy as is said to begin with: there are no strangers while the work has pieces', () => {
    const { l, f } = all(breeze, others);
    f.fill();
    expect([...f.on].every((s) => l[s.i] === s)).toBe(true);
    // and the third one is of those that are least like the other two
    const third = [...f.on][2],
      alike = (s: Scrap) => Math.max(likeness(s, l[0]), likeness(s, l[1])),
      least = l.slice(2).map(alike);
    expect(least.filter((v) => v < alike(third)).length).toBeLessThan(3);
  });
  it('and without another work to take them from, it can be played all the same', () => {
    const { f } = all(gale);
    expect(f.fill().come).toHaveLength(gale.floor);
  });
  function l0() {
    return tear(bars(24), tune(72), sec, breeze);
  }
});

describe('pieces of another work', () => {
  it('are not twice as long as those of this one', () => {
    const l = page(),
      long = tear(
        bars(24, 3),
        tune(72, 0).map(([q, d, m]) => [q, d, m + 2] as const),
        sec,
        { bars: 4, secs: 0 },
      );
    expect(passing(long, l)).toEqual([]);
  });
  it('never sound like one of this', () => {
    const l = page();
    expect(passing(page(), l)).toEqual([]);
    const r = new Round(l, gale),
      other = tear(
        bars(4),
        tune(12)
          .reverse()
          .map(([, d, m], i) => [i, d, m] as const),
        sec,
        breeze,
      );
    expect(r.touch(other[0], 1)).toEqual({ is: 'wrong', stranger: true });
  });
});

describe('to try the gaps again', () => {
  it('one hears from the piece before to the one after', () => {
    expect(stretches([3], 12)).toEqual([[2, 4]]);
    expect(stretches([0, 11], 12)).toEqual([
      [0, 1],
      [10, 11],
    ]);
  });
  it('and gaps that are close go together', () => {
    expect(stretches([3, 4, 6], 12)).toEqual([[2, 7]]);
    expect(stretches([1, 9], 12)).toEqual([
      [0, 2],
      [8, 10],
    ]);
  });
});
