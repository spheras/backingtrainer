import { describe, expect, it } from 'vitest';
import course from '../src/core/academy/course.json';
import es from '../src/core/academy/es.json';
import { FACTS, MARKS, TERMS } from '../src/core/terms';

/** What can be watched by itself of “What is worth asking”, in docs/design/exams.md. Whether a question makes sense, only a reader can tell. */
const UNITS = new Map(course.units.map((u) => [u.id, u])),
  /** all that the class says up to a course, in one line */
  said = (g: number) => {
    const upTo = new Set(course.units.filter((u) => u.grade <= g).flatMap((u) => u.lessons));
    return JSON.stringify(course.lessons.filter((l) => upTo.has(l.id))).toLowerCase();
  };
interface Asked {
  ask: string;
  say: string[];
  music?: string;
  picture?: string;
}
/** Those that come alone, without a lesson around them */
const ALONE: [string, Asked][] = [
  ...FACTS.map((f): [string, Asked] => [f.from, f]),
  ...course.units.flatMap((u) =>
    ((u as { test?: { questions?: Asked[] } }).test?.questions ?? []).map((q): [string, Asked] => [u.id, q]),
  ),
];
describe('what is asked', () => {
  it('has been explained before, in that course or in another', () => {
    for (const f of FACTS) {
      expect(UNITS.has(f.from), `${f.ask} -> ${f.from}`).toBe(true);
      expect(UNITS.get(f.from)!.grade, f.ask).toBeLessThanOrEqual(f.g);
    }
    for (const x of TERMS)
      expect(said(x.g).includes(x.word.toLowerCase()), `${x.word}, course ${x.g}`).toBe(true);
  });
  it('is of the only clef that the instruments of the academy read', () => {
    expect(JSON.stringify([course.units, course.lessons, TERMS, FACTS, MARKS])).not.toMatch(
      /cello|bassoon|viola|\b(bass|alto|tenor|[CF]) clef/i,
    );
  });
  it('is understood without the lesson', () => {
    for (const [at, q] of ALONE) {
      // Something that wants, needs or changes, a sign that nobody says where it is, and what goes on from another question
      expect(q.ask, at).not.toMatch(/\b(needs?|wants?|home|changes?)\b|^(and|with (one|two|this|that))\b/i);
      if (!q.music && !q.picture) expect(q.ask, at).not.toMatch(/\b(this|these)\b/i);
      expect(q.say.join(' '), at).not.toMatch(/white key|black key/i);
    }
  });
  it('never is the name of a song', () => {
    expect(JSON.stringify(course)).not.toMatch(/(what|which) (song|tune|piece) (is|begins)/i);
  });
  it('is not empty of answers', () => {
    for (const [at, q] of ALONE) {
      expect(new Set(q.say).size, at).toBe(q.say.length);
      expect(q.say.length, at).toBeGreaterThan(1);
    }
  });
  it('in Spanish does not need anything either', () => {
    const alone = course.units.flatMap(
      (u) => (u as { test?: { questions?: Asked[] } }).test?.questions ?? [],
    );
    for (const q of alone)
      expect((es as Record<string, string>)[q.ask], q.ask).not.toMatch(/necesita|quiere|cambian?\b/i);
  });
});
