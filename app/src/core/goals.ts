import { computed, ref } from 'vue';
import { isDrill } from './drills';
import { SIDE, memory } from './coach';
import { t } from './i18n';
import {
  aimAt,
  beside,
  daysOn,
  drop,
  G,
  move,
  notYet,
  open,
  pick,
  propose,
  ripe,
  same,
  type Because,
  type Rung,
  type Thread,
} from './growth';
import { kids, saveTutor, sessions } from './state';
import { course, goals, growth, rungOf, threads, unit } from './teacher';
import { OURS_ID, teacherId } from './teachers';
import { dayNo, verdict } from './tutor';

/** Progress of one's own, beside the course: what the teacher proposes to look after, when a step is over, and what the student answers. The rules
 *  are in core/growth.ts, and the class of each day takes them in core/teacher.ts. See docs/design/growth.md. */
const today = () => dayNo(Date.now()),
  keep = (g: typeof growth.value) => saveTutor({ growth: g, today: undefined });
/** What was played with this teacher, exercises too */
const played = computed(() =>
  sessions.value.filter(
    (s) => s.piece && !s.skip && !s.manual && !s.unsure && (s.teacher ?? OURS_ID) === teacherId.value,
  ),
);
const worked = (r: Rung, since: number) =>
  daysOn(
    played.value,
    (p) => r.practice.some((id) => same(id, p)),
    (s) => verdict(s)?.right ?? null,
    since,
  );
export const lines = computed(() =>
  threads.value.map((thread) => {
    const step = rungOf(thread),
      spot = growth.value.at[thread.id],
      days = step ? worked(step, spot?.step === step.id ? spot.since : 0) : [];
    return {
      thread,
      step,
      n: step ? thread.steps.indexOf(step) + 1 : 0,
      of: thread.steps.length,
      over: !!spot?.over,
      days: Math.min(days.length, G.days),
      ripe: !!step && ripe(days, today(), spot),
      goal: goals.value.some((g) => g.thread.id === thread.id),
      /** the next one is waiting for the course */ closed:
        !!step &&
        !!beside(thread, step, 1) &&
        !!unit.value &&
        !open(beside(thread, step, 1)!, course.value, unit.value.id),
    };
  }),
);
/** Whether there is anything of this with this teacher. Children have it in their class, and nobody tells them. */
export const grows = computed(() => !kids.value && lines.value.some((x) => x.step || x.over));
export const wantsGoals = computed(() => growth.value.on !== false);
export const setGoals = (on: boolean) => keep({ ...growth.value, on });
/** What the teacher would look after, with the reason of each. Not before some days of class: nothing is known yet. */
export const proposals = computed(() => {
  const u = unit.value ?? course.value.at(-1);
  if (!u || !wantsGoals.value) return [];
  const last = Object.fromEntries(
    lines.value.map((x) => [
      x.thread.id,
      Math.max(0, ...x.thread.steps.flatMap((r) => worked(r, 0)).map((d) => d.day)) || undefined,
    ]),
  );
  return pick(
    propose(threads.value, growth.value, {
      course: course.value,
      unit: u.id,
      today: today(),
      topics: memory.value.topics,
      last,
    }),
    goals.value.map((g) => g.thread),
  );
});
/** Days on which something was played: before three of them there is nothing to go by */
const met = computed(
  () => new Set(played.value.filter((s) => !isDrill(s.piece)).map((s) => dayNo(s.at))).size,
);
/** What there is to talk about at the end of a class, if there is something */
export const talk = computed<{ title: string; says: string } | null>(() => {
  if (!grows.value || !wantsGoals.value) return null;
  const done = lines.value.find((x) => x.ripe);
  if (done) return { title: t('Is it there already?'), says: done.step!.title };
  return !goals.value.length && met.value > 2 && proposals.value.length
    ? {
        title: t('What shall we work on these weeks?'),
        says: t('Besides the course, what is never finished.'),
      }
    : null;
});
/** The class asks for the page of the goals (screens/Class.vue) */
export const asked = ref(false);

export const because = (b: Because): string => {
  switch (b.is) {
    case 'side':
      return t('It is what costs you most now: {0}.', t(SIDE[b.side]));
    case 'behind':
      return t('The course has gone on, and this was left behind.');
    case 'alone':
      return t('We have not touched it for {0} days.', b.days);
    case 'turn':
      return t('It is never finished, and it is its turn.');
  }
};
/* What one answers */
export const lookAfter = (x: Thread) => keep(aimAt(growth.value, x.id, today()));
export const leaveIt = (x: Thread) => keep(drop(growth.value, x.id, today()));
export const itIsThere = (x: Thread, r: Rung) => keep(move(growth.value, x, r, 1, today()));
export const goBack = (x: Thread, r: Rung) => keep(move(growth.value, x, r, -1, today()));
export const itIsNot = (x: Thread, r: Rung) => keep(notYet(growth.value, x, r, today()));
