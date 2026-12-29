import { computed, ref } from 'vue';
import { isDrill } from './drills';
import { SIDE, memory, offers } from './coach';
import { t } from './i18n';
import { canRecord } from '../audio/hark';
import { due } from './look';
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
import { asks, rough, type Skill } from './skills';
import { asked as traitsOf, kids, saveTutor, sessions } from './state';
import type { PieceCard } from './types';
import { card, course, exerciseOf, goals, growth, rungOf, threads, unit } from './teacher';
import { OURS_ID, teacherId } from './teachers';
import { dayNo, verdict } from './tutor';

/** Progress of one's own, beside the course: what the teacher proposes to look after, when a step is over, and what the student answers. The rules
 *  are in core/growth.ts, and the class of each day takes them in core/teacher.ts. See docs/design/growth.md. */
export const today = () => dayNo(Date.now());
const keep = (g: typeof growth.value) => saveTutor({ growth: g, today: undefined });
/** What was played with this teacher, exercises too */
export const played = computed(() =>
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
/** Each month, the same three things recorded again (core/looks.ts) */
export const wantsLooks = computed(() => growth.value.looks !== false);
export const setLooks = (on: boolean) => keep({ ...growth.value, looks: on });
export const looking = computed(
  () => grows.value && wantsLooks.value && canRecord() && due(growth.value.looked, today(), met.value),
);
/** What there is to talk about at the end of a class, if there is something */
export const talk = computed<{ title: string; says: string } | null>(() => {
  if (!grows.value) return null;
  const done = wantsGoals.value && lines.value.find((x) => x.ripe);
  if (done) return { title: t('Is it there already?'), says: done.step!.title };
  if (looking.value)
    return {
      title: t('Shall we look back?'),
      says: t('Three things recorded, to hear how you play now and how you played before.'),
    };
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
/** A day without a class: ten minutes of what is looked after, and a piece that one knows. Nobody is reminded of it, and nothing is owed. */
export const idle = computed(() => {
  if (!grows.value || !wantsGoals.value) return [];
  const l = goals.value.flatMap(({ thread, step }) => {
      const piece = exerciseOf(step);
      return piece ? [{ piece, title: step.title, says: thread.title }] : [];
    }),
    friend = l.length ? offers.value.find((o) => o.slot === 'friend')?.piece : undefined,
    c = friend && card(friend);
  return c ? [...l, { piece: c.id, title: c.title, says: t('One that you know, to finish') }] : l;
});
/** Of these works, those that ask most for what is looked after go first, and say why */
export function towards(l: PieceCard[]): { card: PieceCard; says: string }[] {
  const says = new Map<string, string>();
  if (wantsGoals.value && !kids.value && l.length > 1)
    for (const { thread, step } of goals.value) {
      for (const c of l)
        if (step.practice.includes(c.id))
          says.set(c.id, t('It asks for “{0}”: good for what we work on.', step.title));
      for (const side of (thread.sides ?? []) as Skill[]) {
        const weigh = (c: PieceCard) => asks(traitsOf.value[c.id] ?? rough(c))[side],
          mean = l.reduce((a, c) => a + weigh(c), 0) / l.length,
          most = [...l].sort((a, b) => weigh(b) - weigh(a))[0];
        // It has to stand out among them
        if (weigh(most) > mean + 0.4 && !says.has(most.id))
          says.set(most.id, t('It asks for {0}: good for what we work on.', t(SIDE[side])));
      }
    }
  return l.map((c) => ({ card: c, says: says.get(c.id) ?? '' })).sort((a, b) => +!!b.says - +!!a.says);
}
/* What one answers */
export const lookAfter = (x: Thread) => keep(aimAt(growth.value, x.id, today()));
export const leaveIt = (x: Thread) => keep(drop(growth.value, x.id, today()));
export const itIsThere = (x: Thread, r: Rung) => keep(move(growth.value, x, r, 1, today()));
export const goBack = (x: Thread, r: Rung) => keep(move(growth.value, x, r, -1, today()));
export const itIsNot = (x: Thread, r: Rung) => keep(notYet(growth.value, x, r, today()));
