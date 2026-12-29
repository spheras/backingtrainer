import { question, type Written } from './brought';
import { SUBJECTS, keyIn, type Exam } from './index';
import { Luck, type About, type Grade, type Make, type Question } from './question';
import type { Dice } from '../echo';

/**
 * The test of a topic of the class of reading and theory: how one knows, and the app too, that what comes next can be built on it. Some of its
 * questions are written by a rule, and the others are drawn from its own bank. It is data of the course (docs/design/theory.md). Pure.
 */
export interface Rule {
  subject: string;
  /** which kind of question: `by`, in the subject */ kind: string;
  grade: Grade;
  many: number;
  /** for reading: from this note to that one, and not as far as the grade goes */ notes?: [string, string];
}
export interface Test {
  /** how many are asked */ long: number;
  rules?: Rule[];
  questions?: Written[];
}
const makeOf = (x: Rule): Make | undefined => SUBJECTS.find((s) => s.id === x.subject)?.by[x.kind];

export function sitting(
  of: { id: string; title: string; says: string; grade: Grade; test: Test },
  about: () => About,
  dice: Dice = Math.random,
): Exam {
  const r = new Luck(dice),
    { test, id, title, says, grade } = of,
    rules = test.rules ?? [],
    bank = test.questions ?? [];
  const write = (x: Rule, seen: Set<string>): Question | null => {
    r.span = x.notes;
    for (let k = 0; k < 60; k++) {
      const q = makeOf(x)?.(x.grade, r, about());
      if (q && !seen.has(keyIn(q))) return q;
    }
    return null;
  };
  return {
    id: `topic.${id}`,
    topic: id,
    title,
    says,
    grade,
    long: test.long,
    questions() {
      const seen = new Set<string>(),
        out: Question[] = [];
      for (const x of rules)
        for (let i = 0; i < x.many; i++) {
          const q = write(x, seen);
          if (q) out.push(q);
          if (q) seen.add(keyIn(q));
        }
      const own = r
        .mix(bank)
        .slice(0, test.long - out.length)
        .map((w) => question(w, r));
      return r.mix([...out, ...own]);
    },
    another(before) {
      const seen = new Set(before ? [keyIn(before)] : []),
        k = r.int(1, rules.reduce((a, x) => a + x.many, 0) + bank.length);
      let n = 0;
      for (const x of rules) if ((n += x.many) >= k) return write(x, seen) ?? write(x, new Set())!;
      const left = bank.filter((w) => w.ask + (w.music ?? '') !== before?.topic);
      return question(r.one(left.length ? left : bank), r);
    },
  };
}
