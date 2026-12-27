import { computed, shallowRef } from 'vue';
import { passed, SUBJECTS, type Grade } from './exam';
import { ofGrade, resultOf } from './honours';
import { lang } from './i18n';
import { kids, profile, saveProfile, tutorPrefs } from './state';
import type { Studied } from './studied';
import { pageIn, type Lesson } from './teachers';
import { dayNo } from './tutor';

/**
 * The class of reading and theory of the head of the academy, which is there for everybody, with a teacher or without one (docs/design/theory.md).
 * Its course is data of the app itself, and what is done is kept with the student, whoever their teacher is.
 */
export interface Chapter {
  id: string;
  grade: Grade;
  title: string;
  aim: string;
  lessons: string[];
  /** what is practised in it without an end */ drill?: { subject: string; grade: Grade };
}
interface Book {
  units: Chapter[];
  lessons: Lesson[];
}
/* ── The book: it is only brought when somebody goes to this class ── */
const book = shallowRef<{ course: Book; es: Record<string, string> }>();
let coming: Promise<void> | undefined;
export const openBook = () =>
  (coming ??= Promise.all([import('./academy/course.json'), import('./academy/es.json')]).then(
    ([c, es]) => {
      book.value = { course: c.default as unknown as Book, es: es.default };
    },
    (e) => {
      coming = undefined; // without a connection the first time: next time it may be there
      throw e;
    },
  ));
const x = computed(() => {
  const es = lang.value === 'es' ? book.value?.es : undefined;
  return (s: string) => (es && Object.hasOwn(es, s) ? es[s] : s);
});
export const chapters = computed<Chapter[]>(() =>
  (book.value?.course.units ?? []).map((u) => ({ ...u, title: x.value(u.title), aim: x.value(u.aim) })),
);
const all = computed(() => new Map(book.value?.course.lessons.map((l) => [l.id, l])));
export const titleOf = (id: string) => x.value(all.value.get(id)?.title ?? id);
export function lessonFor(id: string): Lesson | undefined {
  const l = all.value.get(id);
  return l && { ...l, title: x.value(l.title), steps: l.steps?.map((p) => pageIn(p, x.value)) };
}

/* ── What one has done ── */
const mine = computed<Studied>(() => profile.value?.academy ?? { lessons: [] });
const done = computed(() => new Set(mine.value.lessons));
const keep = async (s: Partial<Studied>) => {
  if (profile.value) await saveProfile({ ...profile.value, academy: { ...mine.value, ...s } });
};
export const studied = (id: string) => done.value.has(id);
export const doneIn = (u: Chapter) => u.lessons.filter(studied).length;
export const over = (u: Chapter) => !!mine.value.known?.includes(u.id) || doneIn(u) === u.lessons.length;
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
export const learnt = (id: string) =>
  studied(id) ? undefined : keep({ lessons: [...mine.value.lessons, id] });
export const skipOver = (u: Chapter) => keep({ known: [...(mine.value.known ?? []), u.id] });
/** From the first unit of a grade, or from this one: it is gone over again if it was already known */
export function beginAt(to: Chapter | Grade) {
  const u = typeof to === 'number' ? chapters.value.find((c) => c.grade >= to) : to;
  return u && keep({ from: u.id, known: (mine.value.known ?? []).filter((id) => id !== u.id) });
}
/** With all the units of a grade over, it is time for its exams, one at a time */
export const due = computed(() => {
  const today = dayNo(Date.now());
  for (const g of [5, 4, 3, 2, 1] as Grade[]) {
    const l = chapters.value.filter((u) => u.grade === g);
    if (!l.length || !l.every(over)) continue;
    const e = SUBJECTS.filter((s) => !s.own)
      .map((s) => ofGrade(s, g))
      .find((e) => !passed(resultOf(e.id)) && (tutorPrefs.value.exams?.[e.id] ?? 0) <= today);
    if (e) return e;
  }
  return null;
});
