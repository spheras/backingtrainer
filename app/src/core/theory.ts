import { computed, shallowRef } from 'vue';
import { marked, passed, questions, sitting, SUBJECTS, type Exam, type Grade, type Test } from './exam';
import { partId, PARTS, rungFor, type Part } from './exam/course';
import { Luck } from './exam/question';
import { aboutFor, resultOf, results } from './honours';
import { lang, t } from './i18n';
import { kids, profile, saveProfile, tutorPrefs } from './state';
import type { Studied } from './studied';
import { LADDERS, rungs, type Ladder } from './ladder';
import type { Route } from './nav';
import { studyId } from './studies';
import { pageIn, type Lesson, type Time } from './teachers';
import { climbOf, climbTo } from './training';
import { dayNo } from './tutor';

/**
 * The class of reading and theory of the head of the academy, which is there for everybody, with a teacher or without one (docs/design/theory.md).
 * Its courses are data of the app itself, and what is done is kept with the student, whoever their teacher is.
 *
 * A topic is built on others, its `needs`, and it is settled when its test is passed; one that has no test yet, when its lessons are over. Whoever
 * comes from outside is believed: they say in which course they are, and, when a topic needs something that was never seen here, whether they know
 * it. What they say once is kept, and not asked again. Nothing is closed: one may go in all the same.
 */
export interface Chapter {
  id: string;
  grade: Grade;
  title: string;
  aim: string;
  lessons: string[];
  /** the topics that it is built on */ needs?: string[];
  /** how one knows that it is known */ test?: Test;
  /** what is practised in it without an end */ drill?: { subject: string; grade: Grade };
  /** its number in the course: “2.6” */ number: string;
}
interface Book {
  units: Omit<Chapter, 'number'>[];
  lessons: Omit<Lesson, 'steps'>[];
  es: Record<string, string>;
}
interface Year {
  steps: Record<string, NonNullable<Lesson['steps']>>;
  questions: Record<string, NonNullable<Test['questions']>>;
  es: Record<string, string>;
}
/* ── The book: its contents are brought when somebody goes to this class, and each year when one of its lessons is opened (scripts/academy.ts) ── */
const book = shallowRef<Book>(),
  years = shallowRef<Partial<Record<number, Year>>>({});
const coming = new Map<number, Promise<void>>();
/** Without a connection the first time, it is asked for again the next one: it may be there */
const bring = <T>(n: number, from: () => Promise<{ default: unknown }>, put: (x: T) => void) => {
  let p = coming.get(n);
  if (!p) {
    p = from().then(
      (x) => put(x.default as T),
      (e) => {
        coming.delete(n);
        throw e;
      },
    );
    coming.set(n, p);
  }
  return p;
};
export const openBook = () =>
  bring<Book>(
    0,
    () => import('virtual:academy/theory'),
    (x) => (book.value = x),
  );
const YEARS: Record<Grade, () => Promise<{ default: unknown }>> = {
  1: () => import('virtual:academy/theory-1'),
  2: () => import('virtual:academy/theory-2'),
  3: () => import('virtual:academy/theory-3'),
  4: () => import('virtual:academy/theory-4'),
  5: () => import('virtual:academy/theory-5'),
};
/** The pages and the questions of a year */
export const openYear = async (g: Grade) => {
  await openBook();
  await bring<Year>(g, YEARS[g], (x) => (years.value = { ...years.value, [g]: x }));
};
export const opened = (g: Grade) => !!years.value[g];
/** The year of a lesson, or of the test of a topic: “topic.the-stave” */
export async function openFor(id: string) {
  await openBook();
  const u = topicOf(id) ?? topic(id.replace(/^topic\./, ''));
  if (u) await openYear(u.grade);
}
/** In the language of the student. A sentence that is not translated alike everywhere (“the first”, a line or a space) says where: “the-stave|The first” */
const x = computed(() => {
  const l =
      lang.value === 'es'
        ? [book.value, ...Object.values(years.value)].flatMap((y) => (y ? [y.es] : []))
        : [],
    find = (k: string) => l.find((es) => Object.hasOwn(es, k))?.[k];
  return (at: string) => (s: string) => (l.length && (find(`${at}|${s}`) ?? find(s))) || s;
});
export const chapters = computed<Chapter[]>(() =>
  (book.value?.units ?? []).map((u, _, l) => ({
    ...u,
    title: x.value(u.id)(u.title),
    aim: x.value(u.id)(u.aim),
    number: `${u.grade}.${l.filter((y) => y.grade === u.grade).indexOf(u) + 1}`,
  })),
);
export const topic = (id: string) => chapters.value.find((u) => u.id === id);
export const topicOf = (lesson: string) => chapters.value.find((u) => u.lessons.includes(lesson));
const all = computed(() => new Map(book.value?.lessons.map((l) => [l.id, l])));
export const titleOf = (id: string) => x.value(id)(all.value.get(id)?.title ?? id);
/** What a lesson is for. With `t` */
export const TIMES: Record<Time, string> = {
  class: 'Lesson',
  practice: 'Practice',
  homework: 'Homework',
  review: 'Review',
};
export const timeOf = (id: string): Time => all.value.get(id)?.is ?? 'class';
/** Without its pages, until its year is open */
export function lessonFor(id: string): Lesson | undefined {
  const l = all.value.get(id),
    say = x.value(id),
    u = topicOf(id),
    steps = u && years.value[u.grade]?.steps[id];
  return l && { ...l, title: say(l.title), steps: steps?.map((p) => pageIn(p, say)) };
}

/* ── What one has done ── */
const mine = computed<Studied>(() => profile.value?.academy ?? { lessons: [] });
const done = computed(() => new Set(mine.value.lessons));
const keep = async (s: Partial<Studied>) => {
  if (profile.value) await saveProfile({ ...profile.value, academy: { ...mine.value, ...s } });
};
export const studied = (id: string) => done.value.has(id);
export const doneIn = (u: Chapter) => u.lessons.filter(studied).length;
/** The test of a topic, as an exam that one takes, once its year is open */
export function testOf(id: string): Exam | null {
  const u = topic(id.replace(/^topic\./, ''));
  if (!u?.test || !years.value[u.grade] || !id.startsWith('topic.')) return null;
  const say = x.value(u.id),
    questions = years.value[u.grade]!.questions[u.id]?.map((q) => ({
      ...q,
      ask: say(q.ask),
      say: q.say.map(say),
      ...(q.why && { why: say(q.why) }),
    }));
  return sitting(
    { id: u.id, title: u.title, says: u.aim, grade: u.grade, test: { ...u.test, questions } },
    () => aboutFor(u.grade),
  );
}
/** What comes of its test */
export const markOf = (u: Chapter) => (u.test ? resultOf(`topic.${u.id}`) : undefined);
/** The exam of the whole course: all its parts */
export const proved = (g: number) => PARTS.every((p) => passed(resultOf(partId(g as Grade, p))));
/** With the exam of a course, that course and those before it are known, whatever lessons one has seen */
export const accredited = (g: number) => [1, 2, 3, 4, 5].some((x) => x >= g && proved(x));
/** Seen here, and passed: nobody has to say so */
export const settled = (u: Chapter) =>
  accredited(u.grade) || (u.test ? passed(markOf(u)) : doneIn(u) === u.lessons.length);
/** They said that they know it */
export const said = (u: Chapter) => !!mine.value.known?.includes(u.id);
/** What is built on it can come */
export const over = (u: Chapter) => settled(u) || said(u);
/** What is before the course where one began, and has not been asked about yet */
export const before = (u: Chapter) => {
  const l = chapters.value;
  return !over(u) && l.indexOf(u) < l.findIndex((y) => y.id === mine.value.from);
};
/** What a topic is built on, and is not settled */
export const missing = (u: Chapter): Chapter[] =>
  (u.needs ?? []).flatMap((id) => topic(id) ?? []).filter((y) => !over(y));
/** What is built on it */
export const opens = (u: Chapter): Chapter[] => chapters.value.filter((y) => y.needs?.includes(u.id));
/** What one says of how one reads, on arriving: a course each */
export const READS = [
  'I cannot read music yet',
  'I know the notes, but I read them slowly',
  'I read easy pieces',
  'I read well, and I want to understand what I play',
  'I know quite a lot: let us see the most difficult',
];
/** Whether it has been said where to begin. A child begins at the beginning, and is not asked. */
export const begun = computed(() => kids.value || !!mine.value.from || mine.value.lessons.length > 0);
/** The first unit left, from the one where one began on */
export const chapter = computed(() => {
  const l = chapters.value;
  return (
    l
      .slice(
        Math.max(
          0,
          l.findIndex((u) => u.id === mine.value.from),
        ),
      )
      .find((u) => !over(u)) ?? null
  );
});
export const nextLesson = computed(() => chapter.value?.lessons.find((id) => !studied(id)));
export async function learnt(id: string) {
  await keep({
    day: dayNo(Date.now()),
    ...(!studied(id) && { lessons: [...mine.value.lessons, id] }),
  });
  // Theory has an end: from then on, all the time is for the instrument
  const whole = begun.value && !chapter.value;
  if (whole !== !!mine.value.whole) await keep({ whole });
}
/** A lesson was finished today */
export const heldToday = computed(() => mine.value.day === dayNo(Date.now()));
/** Of these topics, which a teacher asks for, the ones that are not known yet */
export const wanting = (ids: string[] = []): Chapter[] =>
  ids.flatMap((id) => topic(id) ?? []).filter((u) => !over(u));
/** “I know this”, or “I do not, after all” */
export const say = (u: Chapter, know: boolean) =>
  keep({ known: [...(mine.value.known ?? []).filter((id) => id !== u.id), ...(know ? [u.id] : [])] });
/** From the first unit of a grade, or from this one: it is gone over again if it was already known */
export function beginAt(to: Chapter | Grade) {
  const u = typeof to === 'number' ? chapters.value.find((c) => c.grade >= to) : to;
  return u && keep({ from: u.id, known: (mine.value.known ?? []).filter((id) => id !== u.id) });
}
/** With all the topics of a course over, it is time for its exam */
export const due = computed<{ id: string; title: string } | null>(() => {
  const today = dayNo(Date.now());
  for (const g of [5, 4, 3, 2, 1] as Grade[]) {
    const l = chapters.value.filter((u) => u.grade === g),
      id = `course.${g}`;
    if (l.length && l.every(over) && !accredited(g) && (tutorPrefs.value.exams?.[id] ?? 0) <= today)
      return { id, title: courseTitle(g) };
  }
  return null;
});

/* ── The exam of a course (core/exam/course.ts) ── */
export const courseTitle = (g: Grade) => t('The exam of course {0}', g);
const courseOf = (id: string) => topic(id)?.grade;
export const topOf = (l: Ladder, g: Grade) => rungFor(l, g, courseOf);
/** How fast a rhythm has to go, against what is written */
export const SPEED: Record<Grade, number> = { 1: 0.7, 2: 0.75, 3: 0.8, 4: 0.9, 5: 1 };
/** How many are asked about the topics of a course: every one of them is asked about, and up to three times */
const ABOUT = 30;
/** Its questions: of its topics, and of reading, rhythm and theory, as those of any exam */
export function askedIn(g: Grade): Exam {
  const topics = chapters.value.filter((u) => u.grade === g && u.test),
    many = Math.max(topics.length, Math.min(ABOUT, topics.length * 3)),
    all = () => [
      // One of each, in the order of the course, and one more of those that the lot says
      ...new Luck(Math.random)
        .mix(topics.map((_, i) => Math.ceil((many - i) / topics.length)))
        .flatMap((n, i) => testOf(`topic.${topics[i].id}`)!.questions().slice(0, n)),
      ...SUBJECTS.filter((s) => !s.own).flatMap((s) =>
        questions(s, g, aboutFor(g), Math.random, s.id === 'theory' ? 10 : 6),
      ),
    ];
  return {
    id: partId(g, 'theory'),
    title: courseTitle(g),
    says: t('Everything that the course explains'),
    grade: g,
    part: g,
    long: 22 + many,
    questions: all,
    another: () => all()[0],
  };
}
/** The whole score that has to be read: another one each time */
export const sheetFor = (g: Grade, part: Part): Partial<Route> => {
  const hand = part.split('.')[0] as Ladder;
  return {
    train: `exam.${g}.${part}`,
    piece: studyId({ ladder: hand, rung: topOf(hand, g), seed: 1 + Math.floor(Math.random() * 999_998) }),
    stand: true,
    hand,
    loop: null,
  };
};
/** A part is handed in. With the last one the course is over, and the training goes on from there. Whether it was the last one. */
export async function handIn(g: Grade, part: Part, ok: number, of: number, good?: boolean): Promise<boolean> {
  const p = profile.value,
    id = partId(g, part),
    was = proved(g);
  if (!p) return false;
  await saveProfile({
    ...p,
    exams: { ...results.value, [id]: marked(results.value[id], ok, of, Date.now(), good) },
  });
  if (was || !proved(g)) return false;
  for (const l of LADDERS) {
    const next = Math.min(rungs(l).length, topOf(l, g) + 1);
    if (climbOf(l).at < next) await climbTo(l, next);
  }
  const first = chapters.value.find((u) => u.grade === g);
  if (!begun.value && first) await keep({ from: first.id });
  if (!chapter.value) await keep({ whole: true });
  return true;
}
