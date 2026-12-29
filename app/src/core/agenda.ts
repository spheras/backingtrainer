import { computed } from 'vue';
import { isDrill } from './drills';
import { asked, talk } from './goals';
import { proposed } from './honours';
import { due, titled } from './examiner';
import { lang, t } from './i18n';
import type { Step, Task } from './lesson';
import { learnt, leftIn, lessons } from './notes';
import { kids, patchState, sessions, tutorPrefs } from './state';
import {
  card,
  coming,
  days,
  done,
  greeting,
  lesson,
  left,
  listening,
  measure,
  minutes,
  minutesOf,
  NAME,
  nth,
  ofWeek,
  onDay,
  pace,
  partOf,
  pitch,
  reach,
  remembered,
  settle,
  skip,
  swapLesson,
  task,
  tasks,
  teaching,
  today,
  trialId,
  unit,
  unskip,
  wanted,
  week,
  weekday,
  why,
  work,
  worked,
} from './teacher';
import { phrase, teacher, type Lesson } from './teachers';
import { ahead, type Classes, type Plan } from './remind';
import { dayNo } from './tutor';
import { rungs, type Ladder } from './ladder';
import {
  begun as begunTheory,
  chapter,
  chapters,
  heldToday,
  nextLesson,
  timeOf,
  titleOf,
  TIMES,
  wanting,
} from './theory';
import './reads';
import { climbOf, practice, trainedToday } from './training';
import { go, swap, type Route } from './nav';

/** What is done in class today, in order and in one list, whatever each thing is: homework of another day, a lesson, the steps with music, and an
 *  exam if there is one to propose. The page of the class shows it, and its one button goes through it. */
export type Item = {
  key: string;
  title: string;
  says: string;
  minutes: number;
  done: boolean;
} & (
  | { is: 'task'; task: Task & { done: boolean } }
  | { is: 'lesson'; lesson: Lesson }
  | { is: 'step'; step: Step }
  | { is: 'exam'; id: string }
  | { is: 'growth' }
  | { is: 'theory'; to: Partial<Route> }
);
const EXAM = 5;
const cut = (s: string) => {
  // The first sentence is enough in a list; the rest is read when it is opened
  const i = s.search(/[.!?…](\s|$)/);
  return i > 0 && i < s.length - 1 ? s.slice(0, i + 1) : s;
};
export const homework = (h: Task & { done: boolean }): Item => ({
  is: 'task',
  key: `task ${h.piece}`,
  title: t('Homework: {0}', card(h.piece)?.title ?? ''),
  says: task(h),
  minutes: minutesOf.task,
  done: h.done,
  task: h,
});
/** The topics that the unit is built on, and which are not known yet */
export const lacking = computed(() =>
  wanting([...(unit.value?.needs ?? []), ...(lesson.value?.needs ?? [])]),
);
/** The time with the head of the academy: what the instrument is waiting for, a lesson of the course, or whole pages to read, in turns */
const theory = computed<Item[]>(() => {
  const minutes = today.value.theory;
  if (!minutes || !chapters.value.length) return [];
  const first = lacking.value[0],
    then = nextLesson.value,
    time = then && timeOf(then),
    day = dayNo(Date.now()),
    ladder: Ladder = (day >> 1) % 2 ? 'reading' : 'rhythm',
    pages = !!then && begunTheory.value && !first && day % 2 === 1,
    rung = climbOf(ladder).at;
  return [
    {
      is: 'theory',
      key: 'theory',
      title: t('With Maestro Tutti'),
      says: !begunTheory.value
        ? t('To read and to understand what you play: where do we begin?')
        : first
          ? t('First, what this unit is built on: {0}', first.title)
          : pages || !chapter.value
            ? t('Whole scores to read: {0}', t(rungs(ladder)[rung - 1].title))
            : time && time !== 'class'
              ? `${t(TIMES[time])}: ${titleOf(then!)}`
              : chapter.value.title,
      minutes,
      done: today.value.skip.includes('theory') || heldToday.value || trainedToday.value > 1,
      to: !begunTheory.value
        ? { theory: '' }
        : first
          ? { theory: `@${first.id}` }
          : pages || !then
            ? practice(ladder, rung)
            : { theory: then },
    },
  ];
});
export const agenda = computed<Item[]>(() => {
  const x = today.value,
    old = (x.tasks ?? []).flatMap((id): Item[] => {
      const h = tasks.value.find((y) => y.piece === id);
      return h ? [homework(h)] : [];
    }),
    learn = (x.lessons ?? []).flatMap((id): Item[] => {
      const l = lessons.value.find((y) => y.id === id);
      return l
        ? [
            {
              is: 'lesson',
              key: `lesson ${id}`,
              title: `${t(TIMES[l.is ?? 'class'])}: ${l.title}`,
              says: l.notes?.length ? l.notes.map(pitch).join(' · ') : t('What is new today'),
              minutes: minutesOf.lesson,
              done: learnt(l),
              lesson: l,
            },
          ]
        : [];
    }),
    steps = x.steps.map((s): Item => {
      const c = card(s.piece),
        part = partOf(s),
        slow = Math.round(pace(s.piece) * 100),
        speed = slow < 98 && !isDrill(s.piece) ? t('At {0}% of its speed.', slow) : '';
      return {
        is: 'step',
        key: `${s.kind} ${s.piece}`,
        title: part ? `${c?.title}, ${part}` : (c?.title ?? ''),
        says:
          s.kind === 'work'
            ? listening.value && s.piece === work.value
              ? t('Whole, and I listen to you.')
              : speed || cut(why(s))
            : cut(why(s)) || speed,
        minutes: s.minutes,
        done: done(s),
        step: s,
      };
    }),
    u = unit.value,
    // The one of the year comes before any other
    own = u && due(u) && worked(u) ? u : null,
    e = own
      ? { id: trialId(own), title: titled(own), says: t('You have done all of this course: play it for me.') }
      : proposed.value && {
          id: proposed.value.id,
          title: t('An exam? {0}', proposed.value.title),
          says: t('I think you are ready for it.'),
        };
  return [
    ...old,
    ...theory.value,
    ...learn,
    ...steps,
    // Besides the course: what we look after, and whether it is there already
    ...(talk.value
      ? [{ is: 'growth', key: 'growth', ...talk.value, minutes: 2, done: x.skip.includes('growth') } as Item]
      : []),
    ...(e
      ? [
          {
            is: 'exam',
            key: e.id,
            title: e.title,
            says: e.says,
            minutes: EXAM,
            done: false,
            id: e.id,
          } as Item,
        ]
      : []),
  ];
});
/** An exam is offered, and a class is over without it */
export const must = computed(() => agenda.value.filter((x) => x.is !== 'exam' && x.is !== 'growth'));
export const nextItem = computed(() => must.value.find((x) => !x.done) ?? null);
export const begun = computed(() => must.value.some((x) => x.done));
export const total = computed(() => must.value.reduce((a, x) => a + x.minutes, 0));

/** What comes after this one, for the end of a piece */
export const after = (piece: string) => {
  const l = must.value,
    is = (x: Item) =>
      (x.is === 'step' && x.step.piece === piece) || (x.is === 'task' && x.task.piece === piece),
    now = l.findIndex((x) => is(x) && !x.done),
    i = now < 0 ? l.findIndex(is) : now;
  return l.slice(i + 1).find((x) => !x.done && !is(x)) ?? l.find((x) => !x.done && !is(x)) ?? null;
};
/** To the stand, to the lesson or to whatever it is. `then`: in place of the page that is open. */
export async function start(x: Item, then = false) {
  await settle();
  const to = then ? swap : go;
  if (x.is === 'lesson')
    return to({ learn: x.lesson.id, lesson: true, piece: null, stand: false, loop: null });
  if (x.is === 'exam') return to({ exam: x.id });
  if (x.is === 'growth') {
    asked.value = true;
    return to({ piece: null, stand: false, loop: null, learn: null });
  }
  if (x.is === 'theory') return to({ ...x.to, piece: null, stand: false, loop: null, learn: null });
  const id = x.is === 'task' ? x.task.piece : x.step.piece,
    bars = x.is === 'task' ? x.task.bars : x.step.bars;
  void patchState(id, { rate: x.is === 'task' ? x.task.rate : pace(id) });
  return to({
    piece: id,
    stand: true,
    lesson: true,
    loop: bars ?? null,
    suite: false,
    flowing: false,
    learn: null,
  });
}
/** Not today; or, if it was passed over, today after all */
export async function pass(x: Item) {
  await settle();
  const what = x.is === 'step' ? x.step.piece : x.is;
  if (x.is === 'step' || x.is === 'theory' || x.is === 'growth') await (x.done ? unskip : skip)(what);
  if (x.is === 'lesson') await swapLesson(x.lesson.id);
}

/* ── The week, said ──────────────────────────────────── */
/** The day on which the week is closed */
export const last = computed(() => days.value.filter((d) => d.is !== 'rest').at(-1));
/** Whoever has several lessons waiting is not going for a work yet, but for the notes of the unit */
const learning = computed(() => !!unit.value && leftIn(unit.value).length > 3);
export const aim = computed<{ title: string; says: string } | null>(() => {
  const u = unit.value,
    c = work.value ? card(work.value) : null;
  if (u && (learning.value || !c)) return { title: u.title, says: u.aim };
  if (!c) return null;
  return {
    title:
      reach.value === null
        ? t('You play “{0}” whole, and I listen', c.title)
        : t('You get to bar {1} of “{0}”', c.title, reach.value + 1),
    says: u ? t('It is of your unit, “{0}”.', u.title) : '',
  };
});
/** On opening the class: what the week is for, and what today is. In the middle of it, and at its end, how it goes. */
export function opening(): string {
  const now = dayNo(Date.now()),
    c = work.value ? card(work.value) : null,
    d = days.value.find((x) => x.day === now);
  if (!onDay.value) {
    const l = tasks.value.filter((x) => !x.done);
    return [
      coming.value ? phrase('dayOff', weekday(coming.value)) : phrase('weekOver'),
      l.length ? phrase('meanwhile') : '',
    ]
      .filter(Boolean)
      .join(' ');
  }
  if (!sessions.value.length && !begun.value) return phrase('first');
  const x = nextItem.value,
    n = must.value.filter((y) => !y.done).length;
  if (begun.value && x)
    return x.is === 'lesson'
      ? phrase('lesson', x.lesson.title)
      : `${n === 1 ? phrase('one') : phrase('left', n)} ${phrase('now', x.title)}`;
  if (!x || !left.value || !today.value.steps.length) return greeting();
  const old = tasks.value.filter((x) => dayNo(x.at) < now),
    before = d?.moved
      ? phrase('moved')
      : old.length && old.every((x) => x.done)
        ? phrase('handed')
        : remembered(),
    s = today.value.steps.find((x) => x.kind === 'work'),
    part = s ? partOf(s) : '';
  if (learning.value || !c)
    return [before, unit.value ? `${phrase('unit', unit.value.title)} ${unit.value.aim}` : phrase('calm')]
      .filter(Boolean)
      .join(' ');
  return [
    before,
    listening.value ? phrase('weekWhole', c.title) : phrase(nth.value > 1 ? 'weekOn' : 'week', c.title),
    !listening.value && part ? phrase('weekPart', part) : '',
    phrase('lead'),
  ]
    .filter(Boolean)
    .join(' ');
}
/** The classes as a calendar wants them, at the time that was said */
export const inCalendar = (): Classes => ({
  days: wanted.value,
  at: tutorPrefs.value.remind?.at ?? '18:00',
  minutes: minutes.value,
  title: t('{0}, with {1}', teacher.value?.instrument.title ?? '', NAME.value),
  notes: `Tutti Academy · ${location.origin}${location.pathname}`,
});
/** What the app needs to remind of them by itself, if that was asked for. The class of today is not in it once it has been given. */
export const plan = computed<Plan | null>(() =>
  tutorPrefs.value.remind?.app && teaching.value && !kids.value
    ? {
        title: t('Today you have a class with {0}', NAME.value),
        body: t('{0} minutes. Whenever you like.', minutes.value),
        days: ahead(
          days.value.filter((d) => d.is === 'class').map((d) => d.day),
          wanted.value,
          week.value.from,
        ),
      }
    : null,
);
/** Which class this is: “Tuesday · class 2 of 4” */
export const which = computed(() => {
  const now = dayNo(Date.now()),
    s = weekday(now),
    name = s[0].toLocaleUpperCase(lang.value) + s.slice(1);
  return onDay.value ? `${name} · ${t('class {0} of {1}', nth.value, ofWeek.value)}` : name;
});
/** Its bars have to be known to share it out */
export const prepare = () => (work.value ? measure(work.value) : undefined);
