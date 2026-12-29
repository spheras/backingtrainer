import { computed } from 'vue';
import { marked, passed, type Exam, type Grade } from './exam';
import { t } from './i18n';
import { profile, saveProfile, saveTutor, sessions, tutorPrefs } from './state';
import { course, ready, trialId } from './teacher';
import type { Unit } from './teachers';
import { drawn, scored, TO_PASS } from './trial';

/** The exams of playing of the teacher at hand: one at the end of each year, in the unit that brings it (core/trial.ts) */
export const trials = computed(() => course.value.filter((u) => u.trial?.length));
export const trialIn = (id: string): Unit | undefined => trials.value.find((u) => trialId(u) === id);
export const resultIn = (u: Unit) => profile.value?.exams?.[trialId(u)];
export const titled = (u: Unit) => t('Exam of playing, course {0}', u.level);
/** The one that has been begun, if it is of this unit */
export const going = (u: Unit) => {
  const x = tutorPrefs.value.trial;
  return x?.unit === u.id && x.picks.length === u.trial!.length ? x : undefined;
};
export const standing = (u: Unit) => {
  const x = going(u);
  return x ? scored(u.trial!, x, sessions.value) : undefined;
};
/** The lots are drawn */
export const sit = (u: Unit) =>
  saveTutor({ trial: { unit: u.id, at: Date.now(), picks: drawn(u.trial!, (id) => ready(u, id)) } });
/** Everything has been played: it is written down, once. -> whether it is passed */
export async function close(u: Unit): Promise<boolean> {
  const s = standing(u),
    p = profile.value,
    x = going(u);
  if (!s?.whole || !p || !x) return false;
  const good = s.total >= TO_PASS;
  if (!x.closed) {
    await saveTutor({ trial: { ...x, closed: true } });
    await saveProfile({
      ...p,
      exams: {
        ...p.exams,
        [trialId(u)]: marked(resultIn(u), s.total, 100, Date.now(), good),
      },
    });
  }
  return good;
}
/** For its certificate */
export const asExam = (u: Unit): Exam => ({
  id: trialId(u),
  title: titled(u),
  says: u.aim,
  grade: u.level as Grade,
  long: u.trial!.length,
  played: true,
  questions: () => [],
  another: () => {
    throw new Error('It is not asked, it is played');
  },
});
/** Its turn: all the rest of the unit is done */
export const due = (u: Unit | null) => !!u?.trial?.length && !passed(resultIn(u));
