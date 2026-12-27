import { computed, watch } from 'vue';
import {
  brought,
  examId,
  GRADES,
  marked,
  passed,
  SUBJECTS,
  written,
  type About,
  type Exam,
  type Grade,
  type Result,
  type Results,
  type Subject,
} from './exam';
import { best } from './audition';
import { isDrill } from './drills';
import { apart, as } from './fingers';
import { byline } from './people';
import { cardOf } from './coach';
import { face } from './portraits';
import { style, STYLES } from './eras';
import { t } from './i18n';
import { fresh, medals, type Won } from './medals';
import { course, hired, pitch, progressOf } from './teacher';
import { lessons, ordered, positionsOf, range } from './notes';
import { go } from './nav';
import { starsIn } from './games';
import { pieces, profile, saveProfile, saveTutor, sessions, states, toast, tutorPrefs } from './state';
import { instrument, teacher } from './teachers';
import { dayNo } from './tutor';

/** The exams and the medals of the student at hand: what is asked, what is kept, and when they are proposed. The rules are in exam.ts and medals.ts. */
export const results = computed<Results>(() => profile.value?.exams ?? {});
/** Those there are: the one about the fingers needs a teacher who brings an instrument */
export const subjects = computed<Subject[]>(() => SUBJECTS.filter((s) => !s.own || range.value.length > 1));
/** In the instrument that is being learnt */
export const idOf = (s: Subject, g: number) => examId(s, g, instrument.value.id);
export const resultOf = (id: string): Result | undefined => results.value[id];
/** Those that the teacher at hand has written, in their library */
export const theirs = computed<Exam[]>(() => {
  const x = teacher.value;
  return (x?.exams ?? []).map((e) => brought(e, x!.id));
});
export const ofGrade = (s: Subject, g: Grade): Exam => written(s, g, () => aboutFor(g), instrument.value.id);
/** The one with that name, if it can be taken now */
export function examOf(id: string): Exam | null {
  for (const s of subjects.value) for (const g of GRADES) if (idOf(s, g) === id) return ofGrade(s, g);
  return theirs.value.find((x) => x.id === id) ?? null;
}

const FEW = 6;
/** The notes a student of this grade has been taught, and the whole instrument in the last one */
export function notesFor(g: Grade): number[] {
  const all = range.value.filter((n) => positionsOf(n).length);
  if (g === 5 || !lessons.value.some((l) => l.notes)) return all;
  const taught = new Set(
      (teacher.value?.course ?? []).filter((u) => u.level <= g).flatMap((u) => u.lessons ?? []),
    ),
    l = ordered.value.filter((x) => x.notes),
    own = new Set(l.filter((x) => taught.has(x.id)).flatMap((x) => x.notes!));
  for (const x of l) if (own.size < FEW) for (const n of x.notes!) own.add(n);
  return all.filter((n) => own.has(n));
}
export const aboutFor = (g: Grade): About => {
  const people: Record<string, Set<string>> = {};
  // Only those with a face in the app: names that one meets in it, and not once
  for (const c of pieces.value)
    if (face(c.composer) && STYLES.includes(style(c) as never))
      (people[style(c)] ??= new Set()).add(t(byline(c.composer)));
  delete people.Folk;
  return {
    notes: notesFor(g),
    call: pitch,
    alike: (a, b) => {
      const x = positionsOf(b)[0];
      return !!x && positionsOf(a).some((y) => !apart(as(x), as(y)).length);
    },
    people: Object.fromEntries(Object.entries(people).map(([k, v]) => [k, [...v]])),
  };
};
/** Writes down an exam. -> whether it has been passed now for the first time */
export async function keep({ id }: Exam, ok: number, of: number): Promise<boolean> {
  const old = results.value[id],
    now = marked(old, ok, of);
  if (profile.value) await saveProfile({ ...profile.value, exams: { ...results.value, [id]: now } });
  return !passed(old) && passed(now);
}

/* ── The teacher proposes one ── */
const WEEK = 7;
/** When half of the units of a level are over it is time for its exams: one at a time, and it can be left for next week */
export const proposed = computed<Exam | null>(() => {
  const today = dayNo(Date.now());
  for (const grade of [...GRADES].reverse()) {
    const l = course.value.filter((u) => u.level === grade);
    if (!l.length || l.filter((u) => progressOf(u).whole).length < l.length / 2) continue;
    const all = [
      ...subjects.value.map((s) => ofGrade(s, grade)),
      ...theirs.value.filter((x) => x.grade === grade),
    ];
    return all.find((x) => !passed(resultOf(x.id)) && (tutorPrefs.value.exams?.[x.id] ?? 0) <= today) ?? null;
  }
  return null;
});
export const putOff = (x: { id: string }) =>
  saveTutor({ exams: { ...tutorPrefs.value.exams, [x.id]: dayNo(Date.now()) + WEEK } });

/* ── The works, which are the best exam there is ── */
export const played = computed(() => best(sessions.value, (id) => !isDrill(id)));
export const markOfWork = (id: string) => played.value.find((x) => x.piece === id);

/* ── Medals ── */
export const won = computed<Won>(() => profile.value?.prizes ?? {});
export const all = computed(() =>
  medals({
    sessions: sessions.value,
    states,
    card: cardOf,
    // The tests of the topics, and the parts of the exam of a course, are not exams by themselves
    exams: Object.fromEntries(Object.entries(results.value).filter(([id]) => !/^(topic|course)\./.test(id))),
    stars: starsIn(profile.value?.games),
    marks: played.value.map((x) => x.mark),
    units: hired.value
      ? [course.value.filter((u) => progressOf(u).whole).length, course.value.length]
      : [0, 0],
  }),
);
export const openPrizes = () =>
  void go({ prizes: true, piece: null, stand: false, learn: null, game: null, exam: null });
/** Writes down the new ones and says so. What was already done the first time this looks is not news. */
export function award() {
  let busy = false;
  watch(
    () => (profile.value && pieces.value.length ? fresh(all.value, won.value) : null),
    async (l) => {
      const p = profile.value;
      if (!l || !p || busy || (!l.length && p.prizes)) return;
      busy = true;
      const now = Date.now(),
        news = !!p.prizes;
      await saveProfile({
        ...p,
        prizes: { ...p.prizes, ...Object.fromEntries(l.map((x) => [`${x.medal.id}.${x.step}`, now])) },
      }).finally(() => (busy = false));
      const best = l.at(-1);
      // A child in class has the sticker, and nothing to read over the notes of the game; the medals are all with the prizes
      if (news && best && !(p.kids && hired.value))
        toast(t('A new medal: {0}', t(best.medal.title)), t('See it'), openPrizes);
    },
    { immediate: true, flush: 'post' },
  );
}
