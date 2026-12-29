import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import course from '../src/core/academy/course.json';
import { KINDS, MODES } from '../src/core/drills';
import { ES } from '../src/core/es';
import { headsOf } from '../src/core/doing';
import { bars } from '../src/core/exam';
import { rungsOf } from '../src/core/figures';
import {
  after,
  FIRST,
  higher,
  LADDERS,
  NEED,
  readingOf,
  rhythmOf,
  rungs,
  written,
  type Climb,
  type Ladder,
} from '../src/core/ladder';
import { studied, study, studyId, studyIn } from '../src/core/studies';
import type { Line } from '../src/core/teachers';

const each = LADDERS.flatMap((l) => rungs(l).map((r, i) => [l, i + 1, r] as [Ladder, number, typeof r])),
  asks = (l: Ladder, x: Line) => (l === 'rhythm' ? rhythmOf(x) : readingOf(x)!.rung),
  whole = (x: Line) => {
    const [n, u] = x.meter ?? [4, 4];
    return bars(x.music).every((b) => Math.abs(b.reduce((a, y) => a + y.d, 0) - (n * 4) / u) < 0.01);
  };
describe('the training', () => {
  it('has the steps that the library of a teacher may ask for', () => {
    const said = readFileSync('../tools/bt/library.py', 'utf8').match(
      /^RUNGS = \{"rhythm": (\d+), "reading": (\d+)\}/m,
    )!;
    expect([rungs('rhythm').length, rungs('reading').length]).toEqual([+said[1], +said[2]]);
  });
  it('and the exercises of the app that it may ask for', () => {
    const said = JSON.parse(
      readFileSync('../tools/bt/library.py', 'utf8').match(/^DRILLS = json\.loads\("""([^]*?)"""\)/m)![1],
    );
    expect(said.kinds).toEqual(
      Object.fromEntries(
        Object.entries(KINDS).map(([k, x]) => [k, [x.modes, x.spans, x.arts].map((l) => l.join(' '))]),
      ),
    );
    expect(said.keys).toEqual(
      Object.fromEntries(Object.entries(MODES).map(([k, x]) => [k, x.keys.join(' ')])),
    );
  });
  it('has for each rung a name in Spanish, and a topic that exists', () => {
    const topics = new Set(course.units.map((u) => u.id));
    for (const [, , r] of each) {
      expect(Object.hasOwn(ES, r.title), r.title).toBe(true);
      if (r.topic) expect(topics.has(r.topic), r.topic).toBe(true);
    }
  });
  it('writes pages of whole bars, with nothing in them that comes later', () => {
    for (const [l, n] of each)
      for (let k = 0; k < 25; k++) {
        const x = written(l, n);
        expect(whole(x), x.music).toBe(true);
        expect(asks(l, x), x.music).toBeLessThanOrEqual(n);
      }
  });
  it('writes the same study for the same name, for ever', () => {
    for (const [ladder, rung] of each) {
      const s = { ladder, rung, seed: 20814 };
      expect(studyIn(studyId(s))).toEqual(s);
      expect(studied(s)).toEqual(studied(s));
      const { xml, info } = study(s);
      expect(info.bars).toBe(16);
      expect(info.solo.length).toBeGreaterThan(12);
      expect(xml).not.toMatch(/undefined|NaN/);
    }
    expect(studied({ ladder: 'rhythm', rung: 4, seed: 7 }).music.slice(0, 60)).toBe(FIXED);
    for (const id of ['x.rhythm.0.1', 'x.rhythm.16.1', 'x.reading.3', 'x.scale.G.major.1.legato'])
      expect(studyIn(id)).toBeNull();
  });
  it('finds the head of a tied note where it was struck', () =>
    expect(headsOf({ music: 'G4:2~ | G4 A4' })).toEqual([0, 0, 1]));
  it('is climbed with many pages, and on several days', () => {
    const good = { ok: 20, of: 20, pace: 40 };
    let c: Climb & { up?: boolean } = FIRST;
    for (let i = 0; i < 20; i++) c = after('reading', c, good, 100);
    expect([c.at, c.days, c.today]).toEqual([1, 1, 20]);
    c = after('reading', c, { ok: 5, of: 20 }, 101);
    expect(c.days).toBe(1);
    c = after('reading', c, good, 101);
    expect(c.at).toBe(1);
    c = after('reading', c, good, 102);
    expect([c.at, c.clean, c.days, c.up]).toEqual([2, 0, 0, true]);
    expect(NEED.days).toBe(3);
    // Spelt, and not read
    expect(after('reading', FIRST, { ok: 20, of: 20, pace: 9 }, 1).clean).toBe(0);
    // Whoever knows it already goes up at once
    expect(after('rhythm', FIRST, { ok: 20, of: 20, extra: 0 }, 1, true).at).toBe(2);
    expect(after('rhythm', FIRST, { ok: 18, of: 20, extra: 0 }, 1, true).at).toBe(1);
    expect(higher({ ...FIRST, at: 3 }, { ...FIRST, clean: 5 })!.at).toBe(3);
  });
  it('knows what a whole work asks for', () => {
    const of = (x: Line, keyName = 'C major') => {
      const { info } = tune(x);
      return rungsOf({ ...info, keyName });
    };
    const many = (m: string) => ({ music: Array(4).fill(m).join(' | ') });
    expect(of(many('G4 A4 B4:2')).rhythm).toBe(1);
    expect(of(many('G4 A4 B4 r')).rhythm).toBe(3);
    expect(of(many('G4:1.5 A4:0.5 B4:0.5 A4:0.5 G4')).rhythm).toBe(5);
    expect(of(many('G4:0.5t A4:0.5t B4:0.5t G4 A4:2')).rhythm).toBe(14);
    expect(of(many('G4 A4 B4:2')).reading).toBe(1);
    expect(of(many('G4 A4 B4:2'), 'G major').reading).toBe(7);
    expect(of(many('G4 A#4 B4:2')).reading).toBe(6);
  });
});
const FIXED = 'G4:0.5 G4:0.5 r B4:0.5 C5:0.5 D5:0.5 C5:0.5 | B4:0.5 A4:0.5 ';
function tune(x: Line) {
  let q = 0;
  const solo: [number, number, number][] = [];
  for (const y of bars(x.music).flat()) {
    if (typeof y.n === 'string') {
      const m = /^([A-G])(#?)(\d)/.exec(y.n)!;
      solo.push([q, y.d, 'C D EF G A B'.indexOf(m[1]) + (m[2] ? 1 : 0) + 12 * (+m[3] + 1)]);
    }
    q += y.d;
  }
  return { info: { solo, meter: [4, 4] as [number, number], beat: 1 } };
}
