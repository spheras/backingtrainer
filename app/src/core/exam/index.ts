import type { Dice } from '../echo';
import { t } from '../i18n';
import { READING } from './reading';
import { RHYTHM } from './beats';
import { THEORY } from './theory';
import { POSITIONS } from './positions';
import { Luck, NOBODY, type About, type Grade, type Make, type Question, type Subject } from './question';

/**
 * The exams (docs/design/exams.md). They are of two kinds: those of the academy, whose questions are written by a rule, so that none is ever the
 * same twice, and those that a teacher brings in their library, as data (brought.ts). The page is screens/Exam.vue, and what each student has done,
 * core/honours.ts. Pure.
 */
export * from './question';
export { soundOf } from './beats';
export { sitting, type Rule, type Test } from './topic';
export { bars } from '../music';
export { brought, question, sung, type Brought, type Written } from './brought';
/** A new subject goes here, and nowhere else */
export const SUBJECTS: Subject[] = [READING, RHYTHM, THEORY, POSITIONS];
export const LONG = 10,
  /** how many right ones pass it */ PASS = 8;

/** One exam that can be taken */
export interface Exam {
  /** for ever: the results hang from it */ id: string;
  title: string;
  says: string;
  grade?: Grade;
  subject?: Subject;
  /** how many are asked */ long: number;
  questions: () => Question[];
  /** one more, to practise */ another: (before?: Question) => Question;
  /** the topic of the class of theory that it closes (topic.ts): it has no certificate */ topic?: string;
  /** it is a part of the exam of a course (course.ts) */ part?: Grade;
  /** it is played, and not asked: marks out of a hundred (core/trial.ts) */ played?: boolean;
}

export const keyIn = (q: Question) => JSON.stringify([q.ask, q.music ?? q.heard ?? q.midi]);
/** The questions of an exam, mixed, none twice. Fewer, if there is not enough to ask about. */
export function questions(
  subject: Subject,
  grade: Grade,
  about: About = NOBODY,
  dice: Dice = Math.random,
  long = LONG,
) {
  const r = new Luck(dice),
    plan = subject.plan[grade],
    out: Question[] = [],
    seen = new Set<string>();
  const add = (make: Make) => {
    for (let k = 0; k < 40; k++) {
      const q = make(grade, r, about);
      if (!q || seen.has(keyIn(q))) continue;
      seen.add(keyIn(q));
      out.push(q);
      return true;
    }
    return false;
  };
  for (const [make, n] of plan) for (let i = 0; i < n && out.length < long; i++) add(make);
  for (let k = 0; out.length < long && k < 30; k++) add(r.one(plan)[0]);
  return r.mix(out);
}
/** One more, to practise: whatever comes, but not the same as the one before */
export function another(
  subject: Subject,
  grade: Grade,
  about: About,
  before?: Question,
  dice: Dice = Math.random,
  /** only these kinds */ only?: string[],
  /** from this note to that one */ notes?: [string, string],
): Question {
  const r = new Luck(dice),
    bag = only?.map((x) => subject.by[x]) ?? subject.plan[grade].flatMap(([m, n]) => Array<Make>(n).fill(m));
  r.span = notes;
  for (let k = 0; ; k++) {
    const q = r.one(bag)(grade, r, about);
    if (q && (k > 60 || !before || (keyIn(q) !== keyIn(before) && (!!only || q.topic !== before.topic))))
      return q;
    if (k > 400) throw new Error('nothing to ask');
  }
}

/* ── What is kept ── */
export interface Result {
  /** when it was passed; without it, it has only been tried */ at?: number;
  /** right ones, the best time */ best: number;
  of: number;
  tries: number;
}
export type Results = Record<string, Result>;
export const passed = (r?: Result) => !!r?.at;
export const honours = (r?: Result) => passed(r) && r!.best === r!.of;
export const enough = (of: number) => Math.ceil((of * PASS) / LONG);
/** The first pass is the date of the certificate; a better mark later goes into it too */
export function marked(
  old: Result | undefined,
  ok: number,
  of: number,
  now = Date.now(),
  good = ok >= enough(of),
): Result {
  const better = !old || ok / of > old.best / old.of;
  return {
    ...(old?.at ? { at: old.at } : good ? { at: now } : {}),
    best: better ? ok : old!.best,
    of: better ? of : old!.of,
    tries: (old?.tries ?? 0) + 1,
  };
}
/** Two copies of the same student: of each exam, the best of both, and the first date */
export function joined(a: Results = {}, b: Results = {}): Results {
  const out = { ...a };
  for (const [id, y] of Object.entries(b)) {
    const x = a[id];
    if (!x) out[id] = y;
    else {
      const top = y.best / y.of > x.best / x.of ? y : x,
        at = Math.min(x.at ?? Infinity, y.at ?? Infinity);
      out[id] = {
        ...(at < Infinity ? { at } : {}),
        best: top.best,
        of: top.of,
        tries: Math.max(x.tries, y.tries),
      };
    }
  }
  return out;
}
export const examId = (s: Subject, grade: number, instrument = '') =>
  `${s.id}${s.own ? `-${instrument}` : ''}.${grade}`;
/** All the subjects of a grade: its diploma. `instrument`: the one at hand, if there is one. */
export const whole = (r: Results, grade: number, instrument?: string) =>
  SUBJECTS.filter((s) => !s.own || instrument).every((s) => passed(r[examId(s, grade, instrument)]));
/** An exam of the academy */
export const written = (s: Subject, grade: Grade, about: () => About, instrument?: string): Exam => ({
  id: examId(s, grade, instrument),
  title: `${t(s.name)} · ${t('Grade {0}', grade)}`,
  says: t(s.says),
  grade,
  subject: s,
  long: LONG,
  questions: () => questions(s, grade, about()),
  another: (before) => another(s, grade, about(), before),
});
