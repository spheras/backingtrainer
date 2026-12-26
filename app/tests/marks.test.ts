import { describe, expect, it } from 'vitest';
import type { Mark, MarkSheet } from '../src/core/types';
import {
  Past,
  align,
  along,
  apply,
  basisOf,
  blank,
  carry,
  fingerings,
  inOrder,
  live,
  merge,
  nearest,
} from '../src/core/marks';
import { stamp, write } from '../src/core/strokes';
import { checkBackup } from '../src/core/db';

type Note = [number, number];
/** A tune that does not repeat itself, in quarters and eighths */
const tune = (n: number): Note[] => {
  let q = 0,
    s = 5;
  return Array.from({ length: n }, () => {
    s = (s * 48271) % 2147483647;
    const x: Note = [q, 62 + (s % 19)];
    q += s % 3 ? 0.5 : 1;
    return x;
  });
};
const mark = (id: string, at: Note, x: Partial<Mark> = {}): Mark => ({
  id,
  kind: 'breath',
  at: { q: at[0], midi: at[1] },
  color: 'graphite',
  when: 1,
  ...x,
});
const sheet = (basis: Note[], ...marks: MarkSheet['marks']): MarkSheet => ({
  ...blank('ana', 'x', 1, basis),
  marks,
});
const alive = (s: MarkSheet) => s.marks.filter(live);

describe('where a mark hangs', () => {
  const p = {
    notes: [
      [0, 1, 74],
      [1, 1, 76],
      [1, 1, 72],
      [2.3333333, 0.33, 70],
    ] as [number, number, number][],
    events: [
      { q: 0, rest: false },
      { q: 3, rest: true },
    ],
  };
  it('counts the notes as they sound, also the rests and each note of a chord', () =>
    expect(basisOf(p, 0)).toEqual([
      [0, 74],
      [1, 72],
      [1, 76],
      [2.333, 70],
      [3, 0],
    ]));
  it('is the same for an instrument that reads another pitch', () =>
    expect(
      basisOf({ ...p, notes: p.notes.map(([q, d, m]) => [q, d, m + 9] as [number, number, number]) }, 9),
    ).toEqual(basisOf(p, 0)));
  it('goes to the nearest note of its line, also to a grace note', () => {
    const l = [
      { q: 0, x: 10, s: 0 },
      { q: 0.95, x: 41, s: 0 },
      { q: 1, x: 50, s: 0 },
      { q: 2, x: 12, s: 1 },
    ];
    expect([nearest(l, 14, 0), nearest(l, 43, 0), nearest(l, 90, 0), nearest(l, 90, 1)]).toEqual([
      0, 1, 2, 3,
    ]);
    expect(nearest(l, 14, 7)).toBe(-1);
    expect(along(l, { q: 0, midi: 1 }, 1, [])).toBe(1);
    expect(along(l, { q: 0, midi: 1 }, 1, [0.95, 1])).toBe(3);
    expect(along(l, { q: 0, midi: 1 }, -1, [])).toBeNull();
  });
  it('offers three fingerings for B flat and two for F sharp', () => {
    expect([70, 82, 94, 66, 60].map((m) => fingerings(m).length)).toEqual([3, 3, 0, 2, 0]);
  });
  it('puts the fingerings by the staff and the breaths on top', () =>
    expect(
      inOrder([
        mark('a', [1, 70]),
        mark('b', [2, 70], { kind: 'finger' }),
        mark('c', [1, 70], { kind: 'look' }),
      ]).map((m) => m.id),
    ).toEqual(['b', 'c', 'a']));
});

describe('a score that was corrected', () => {
  const a = tune(400);
  it('stays the same if nothing changed', () => expect(align(a, a)).toEqual(a.map((_, i) => i)));
  it('one bar more at the beginning', () => {
    const b: Note[] = [[0, a[0][1]], [1, a[1][1]], [2, 60], [3, 61], ...a.map(([q, m]): Note => [q + 4, m])];
    expect(align(a, b)).toEqual(a.map((_, i) => i + 4));
  });
  it('a note that was split keeps its marks on the first half', () => {
    const i = a.findIndex(([q], k) => k > 100 && a[k + 1][0] - q === 1),
      b: Note[] = [...a.slice(0, i + 1), [a[i][0] + 0.5, a[i][1]], ...a.slice(i + 1)];
    expect(align(a, b)).toEqual(a.map((_, k) => (k <= i ? k : k + 1)));
  });
  it('notes taken out and pitches put right', () => {
    const b = a.filter((_, k) => k !== 50 && k !== 300).map(([q, m], k): Note => [q, k === 200 ? m + 1 : m]),
      to = align(a, b);
    expect(to[50]).toBe(-1);
    expect(to[300]).toBe(-1);
    expect([to[49], to[51], to[201], to[299], to[399]]).toEqual([49, 50, 200, 298, 397]);
  });
  it('a bit of everything: hardly any mark ends on another note, and none is lost', () => {
    const b: (Note & { from?: number })[] = [
      [0, 60],
      [1, 62],
      [2, 64],
      [3, 65],
    ];
    a.forEach(([q, m], k) => {
      if (k % 131 === 130) return;
      const n: Note & { from?: number } = [q + 4, k % 20 === 19 ? m + 1 : m];
      n.from = k;
      b.push(n);
      if (k % 27 === 26) b.push([q + 4.25, n[1]]);
    });
    const want = new Map(b.flatMap((n, j) => (n.from === undefined ? [] : [[n.from, j]]))),
      to = align(a, b);
    expect(to.filter((j, i) => j !== (want.get(i) ?? -1)).length).toBeLessThanOrEqual(4);
    const s = sheet(a, ...a.map((n, i) => mark('m' + i, n))),
      now = alive(carry(s, b));
    expect(now.length).toBe(400);
    expect(now.every((m) => b.some((n) => n[0] === m.at.q && n[1] === m.at.midi))).toBe(true);
  });
  it('asks to look at what lost its note, and at a fingering whose note is another', () => {
    const b = a.filter((_, k) => k !== 50).map(([q, m], k): Note => [q, k === 9 ? m + 1 : m]),
      s = sheet(
        a,
        mark('lost', a[50]),
        mark('breath', a[9]),
        mark('finger', a[9], { kind: 'finger', text: 'thumb' }),
        { id: 'old', when: 3, gone: true },
      ),
      now = carry(s, b),
      of = Object.fromEntries(alive(now).map((m) => [m.id, m]));
    expect(of.lost.check).toBe(true);
    expect([a[49][0], a[51][0]]).toContain(of.lost.at.q);
    expect(of.breath).toMatchObject({ at: { q: a[9][0], midi: a[9][1] + 1 } });
    expect(of.breath.check).toBeUndefined();
    expect(of.finger.check).toBe(true);
    expect(now.marks.length).toBe(4);
    expect(carry(now, b)).toBe(now);
  });
  it('is quick with the longest piece', () => {
    const l = tune(1400),
      t = performance.now();
    align(l, [[0, 60], ...l.map(([q, m]): Note => [q + 1, m]).filter((_, i) => i % 90 !== 5)]);
    expect(performance.now() - t).toBeLessThan(1500);
  });
});

describe('two copies', () => {
  const b = tune(20);
  it('the newest of each mark wins, on both sides', () => {
    const x = sheet(b, mark('1', b[1], { when: 5 }), mark('2', b[2], { when: 1 })),
      y = sheet(b, mark('1', b[3], { when: 4 }), mark('2', b[4], { when: 2 }), mark('3', b[5]));
    for (const m of [merge(x, y), merge(y, x)])
      expect(Object.fromEntries(alive(m).map((k) => [k.id, k.at.q]))).toEqual({
        1: b[1][0],
        2: b[4][0],
        3: b[5][0],
      });
  });
  it('an old copy does not bring back what was rubbed out', () => {
    const old = sheet(b, mark('1', b[1]));
    expect(alive(merge(sheet(b, { id: '1', when: 9, gone: true }), old))).toEqual([]);
    expect(alive(merge(sheet(b, { id: '1', when: 0, gone: true }), old)).length).toBe(1);
  });
  it('from different versions of the score', () => {
    const later = b.map(([q, m]): Note => [q + 4, m]);
    expect(alive(merge(sheet(later), sheet(b, mark('1', b[7]))))[0].at.q).toBe(b[7][0] + 4);
  });
  it('a backup from before there were marks is still good, and a damaged one is not', () => {
    const c = { app: 'backingtrainer', version: 1, made: 0, profiles: [], states: [], sessions: [] };
    expect(checkBackup(c).marks).toBeUndefined();
    expect(checkBackup({ ...c, marks: [sheet(b)] }).marks!.length).toBe(1);
    expect(() => checkBackup({ ...c, marks: [{ key: 'a' }] })).toThrow();
    expect(() => checkBackup({ ...c, marks: {} })).toThrow();
  });
});

describe('undo', () => {
  it('goes back and forth, and a new change forgets what was undone', () => {
    const b = tune(9),
      past = new Past(),
      m = mark('1', b[1]),
      n = mark('1', b[2]);
    let s = sheet(b),
      now = 10;
    const go = (x: ReturnType<Past['undo']>) => (s = apply(s, x!, ++now));
    const does = (was: Mark | null, is: Mark | null) => {
      const x = [{ id: '1', was, is }];
      past.add(x);
      go(x);
    };
    does(null, m);
    does(m, n);
    does(n, null);
    expect(alive(s)).toEqual([]);
    go(past.undo());
    expect(alive(s)[0].at.q).toBe(b[2][0]);
    go(past.undo());
    expect(alive(s)[0].at.q).toBe(b[1][0]);
    go(past.redo());
    expect(alive(s)[0].at.q).toBe(b[2][0]);
    expect(past.can).toEqual([true, true]);
    does(n, m);
    expect(past.can).toEqual([true, false]);
    expect(past.redo()).toBeNull();
    expect(s.marks.length).toBe(1);
    expect(s.last).toBe(now);
  });
  it('a change is always later than the one before, whatever the clock says', () => {
    const b = tune(5),
      s = apply(sheet(b), [{ id: '1', was: null, is: mark('1', b[1]) }], 5000),
      now = apply(s, [{ id: '1', was: null, is: null }], 10);
    expect(alive(merge(now, s))).toEqual([]);
  });
  it('remembers a hundred changes', () => {
    const past = new Past();
    for (let i = 0; i < 130; i++) past.add([]);
    let n = 0;
    while (past.undo()) n++;
    expect(n).toBe(100);
  });
});

describe('the handwriting', () => {
  it('writes any word of the two languages, and always the same way', () => {
    const all =
      'abcdefghijklmnñopqrstuvwxyzáéíóúü ABCDEFGHIJKLMNÑOPQRSTUVWXYZÁÉÍÓÚ 0123456789 .,:;!¡?¿+-=/()’';
    for (const c of all) if (c !== ' ') expect(write(c, 2, 1)?.d, c).toBeTruthy();
    expect(write('¡relájate!', 2, 5)).toEqual(write('¡relájate!', 2, 5));
    expect(write(all, 2, 5)!.d).not.toMatch(/NaN|undefined/);
  });
  it('knows when it does not know a letter', () => expect(write('дыши', 2, 1)).toBeNull());
  it('every stamp stands on its foot', () => {
    for (const [kind, text] of [
      ['breath', '’'],
      ['breath', '(’)'],
      ['breath', 'N.B.'],
      ['sign', '♭'],
      ['dynamic', 'ff'],
      ['look', ''],
      ['star', ''],
      ['finger', '1+1'],
    ] as const) {
      const g = stamp({ kind }, text, 10, 3)!,
        y = [...g.d.matchAll(/-?[\d.]+ (-?[\d.]+)/g)].map((m) => +m[1]);
      expect(Math.max(...y), kind).toBeLessThan(4);
      expect(Math.min(...y), kind).toBeGreaterThan(-g.h - 4);
    }
  });
});
