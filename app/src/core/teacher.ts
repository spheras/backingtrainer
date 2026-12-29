import { computed, ref, shallowRef, watch } from 'vue';
import { NOTES as NAMES } from '../audio/pitch';
import { sights, type Sight } from './brief';
import { drillCard, exists } from './exercises';
import { isDrill, read } from './drills';
import { lang, t, tone } from './i18n';
import {
  cardOf,
  declare,
  level,
  memory,
  mine,
  offers,
  past,
  placed,
  proposal,
  reason,
  SIDE,
  speedOf,
  tutoring,
} from './coach';
import { fate, lagging, M, passage, recall, remember, speed, type Lesson, type Place } from './memory';
import type { Skill } from './skills';
import {
  current,
  decide,
  enough,
  freshest,
  handed,
  homework,
  mastered,
  plan,
  progress,
  study,
  type Kind,
  type Order,
  type Parts,
  type Step,
  type Task,
  type Turn,
} from './lesson';
import { G, going, NONE, stepOf, type Growth, type Rung, type Thread } from './growth';
import { drawer, hasIn, made, ofTheDay, strandsOn, told as timesOf } from './teaching';
import { follow, kids, pieces, profile, saveTutor, sessions, stateOf, states, tutorPrefs } from './state';
import {
  instrument,
  OURS_ID,
  phrase,
  teacher,
  teacherId,
  teachers,
  type Teacher,
  type Unit,
} from './teachers';
import { known as learntNotes, learnt, leftIn, lessonOf, lessons, log } from './notes';
import { grown } from './child';
import { dayNo } from './tutor';
import { hardest } from './practice';
import type { PieceCard, PieceInfo, Rating, Session, Today } from './types';
import { pieceInfo, pieceScore } from './content';
import { notesIn } from './workshop';
import { calendar, DAYS, goal, monday, stage, type Bars, type Stage, type Week } from './week';

/** The class: that of today, where the course goes, and what is said. Who gives it, and how, comes from the library of the teacher at hand
 *  (core/teachers.ts); the rules are in core/lesson.ts, and what is worth playing, in core/tutor.ts. */

export const NAME = computed(() => teacher.value?.name ?? '');
/** What will be taught here as soon as it has a teacher */
export const SUBJECTS = [
  { id: 'recorder', name: 'Recorder' },
  { id: 'melodica', name: 'Melodica' },
  { id: 'sax', name: 'Saxophone' },
];
/** What is taught: the instruments of the teachers there are */
export const taught = computed(() => [
  ...new Map(teachers.value.map((x) => [x.instrument.id, { ...x.instrument, by: x.id }])).values(),
]);
export const waiting = computed(() => SUBJECTS.filter((x) => !taught.value.some((y) => y.id === x.id)));
/** Who receives whoever arrives: the head of the academy */
export const HEAD = 'Maestro Tutti';
const day = () => dayNo(Date.now());
/** Children have a class of their own (core/nursery.ts), and whoever prefers to go alone, the library. Until the teacher has been brought, one goes alone too. */
export const hired = computed(
  () => !!profile.value && tutoring.value && (!!teacher.value || !!enrolled.value.length),
);
/* ── With whom ───────────────────────────────────────── */
export const known = (x: Teacher) =>
  x.id === teacherId.value ? tutorPrefs.value : tutorPrefs.value.others?.[x.id];
/** One may be enrolled with as many teachers as one likes: those who know how much time there is, and were not dismissed */
export const enrolled = computed(() =>
  teachers.value.filter((x) => {
    const k = known(x);
    return !!k && !k.off && !!k.minutes;
  }),
);
/** Whose class one is in: null, before choosing; nobody's (''), in the hall */
const inside = ref<string | null>(null);
watch(
  () => profile.value?.id,
  () => {
    inside.value = desk.value = null;
  },
  { flush: 'sync' },
);
/** The hall, to choose a class. With only one there is nothing to choose: one goes straight in, until one leaves. */
export const hall = computed(
  () =>
    hired.value &&
    !kids.value &&
    (!teacher.value ||
      (inside.value === null ? enrolled.value.length > 1 : inside.value !== teacherId.value)),
);
/** Into the class of one of them. Somebody new will introduce themselves first. */
export async function attend(x: Teacher) {
  await follow(x);
  if (tutorPrefs.value.off) await saveTutor({ off: false });
  inside.value = x.id;
}
/** Enrolled: how much time there is for this class, and the level, which is not the same with every instrument */
export async function enrol(x: Teacher, said: { minutes: number; began: number }) {
  await follow(x);
  await saveTutor({ off: false, ...said });
  inside.value = x.id;
}
export const leaveClass = () => (inside.value = '');
/** At the desk of the head of the academy, in the hall: to enrol, or to leave a class (which one, if it is known) */
export const desk = ref<{ to: 'in' | 'out'; who?: string } | null>(null);
/** Off the list. The course waits, in case they come back. Without any other, one goes alone. */
export async function leaveFor(x: Teacher) {
  const id = teacherId.value,
    to = enrolled.value.find((e) => e.id !== x.id && (x.id === id || e.id === id));
  if (x.id !== id) await follow(x);
  await saveTutor({ off: true });
  if (to) await follow(to);
  inside.value = '';
}
/** How things are with one of them, seen from the hall */
export function standing(x: Teacher) {
  const k = known(x),
    now = day();
  return {
    free: k?.free === now,
    done: k?.today?.day === now && !!k.today.given,
    owed: (k?.tasks ?? []).some((h) => !handed(h, sessions.value, x.rules)),
    last: sessions.value.filter((s) => (s.teacher ?? OURS_ID) === x.id).at(-1)?.at,
  };
}
/** Given the day off, the teacher is not seen until the next day, unless one calls */
export const resting = computed(() => hired.value && !kids.value && tutorPrefs.value.free === day());
/** Whoever was here before the teacher, or filled in the form, has not been introduced yet */
export const stranger = computed(
  () => hired.value && !kids.value && !!teacher.value && !tutorPrefs.value.minutes,
);
export const teaching = computed(() => hired.value && !!teacher.value && !stranger.value && !resting.value);
export const rest = () => saveTutor({ free: day() });
export const call = () => saveTutor({ free: undefined });
const cards = computed(() => new Map(pieces.value.map((p) => [p.id, p])));
export const card = (id: string): PieceCard | null => cards.value.get(id) ?? drillCard(id);
const there = (id: string) => cards.value.has(id);

/* ── The course ──────────────────────────────────────── */
export const course = computed<Unit[]>(() => {
  const real = (l: string[]) => l.filter(exists);
  return (teacher.value?.course ?? []).map((u) => ({
    ...u,
    sound: real(u.sound),
    technique: real(u.technique),
  }));
});
const rules = computed(() => teacher.value?.rules);
/** What the teacher says of a piece, if there is something */
const note = (id: string) => teacher.value?.notes[id];
/* With what each strand of the class is worked on (core/teaching.ts) */
/** The place that resists, note by note, once its score has been opened */
const stubborn = shallowRef<string[]>([]);
/** The notes of each unit up to this one, as they are written for the instrument. `now`: only those
 *  whose lesson has been given. */
const taughtBy = (u: Unit, now = false) =>
  course.value
    .slice(0, course.value.indexOf(u) + 1)
    .map((x) =>
      (x.lessons ?? [])
        .flatMap((id) => lessons.value.find((l) => l.id === id && (!now || learnt(l)))?.notes ?? [])
        .map((m) => m + (instrument.value.transpose ?? 0)),
    );
/** What whoever is learning has today to make exercises with: what is new, what is known, and what resists */
export const stock = () =>
  whereabouts.value
    ? hasIn(taughtBy(whereabouts.value, true), stubborn.value, day())
    : { new: [], known: [], hard: [] };
/** What there is today for a strand, in this unit */
const drillsOf = (u: Unit, strand: string, now = false) =>
  made(drawer(course.value, u, strand), hasIn(taughtBy(u, now), stubborn.value, day()), day()).filter((m) =>
    isDrill(m.id) ? exists(m.id) : there(m.id),
  );
/** Of the strands that this unit has of its own, those that have been played, up to four */
function warmed(u: Unit): [number, number] | undefined {
  const own = Object.keys(u.practice ?? {});
  if (!teacher.value?.plan || !own.length) return;
  const l = own.map((s) => drillsOf(u, s)).filter((x) => x.length),
    of = Math.min(4, l.length);
  return [Math.min(of, l.filter((x) => x.some((m) => timesOf(m, states).times > 0)).length), of];
}
export const progressOf = (u: Unit) => progress(u, past.value.lives, states, there, rules.value, warmed(u));
/** The strands of one of the classes of the week */
export const strandsOf = (n: number, u: Unit | null = unit.value) =>
  u && teacher.value?.plan ? strandsOn(teacher.value.plan, u, n) : [];
/** And with what each one is worked on today. The strand of a goal is in every class, and works on its step; what the unit has for it comes too,
 *  until it has been played once. */
const turns = computed<Turn[]>(() => {
  const u = unit.value,
    all = teacher.value?.plan?.strands ?? [],
    now = u ? strandsOf(Math.max(1, nth.value)) : [],
    own = goals.value;
  return all.flatMap(({ id, share, room }) => {
    const goal = own.find((g) => g.thread.strand === id),
      mine = goal && ofTheDay(exercisesOf(goal.step), states),
      l = u && now.some((s) => s.id === id) ? drillsOf(u, id, true) : [],
      piece = goal && l.some((m) => timesOf(m, states).times) ? undefined : ofTheDay(l, states);
    return [
      ...(mine
        ? [{ strand: id, piece: mine, share: (share ?? 1) * G.share, room: 0, thread: goal.thread.id }]
        : []),
      ...(piece && piece !== mine ? [{ strand: id, piece, share, room }] : []),
    ];
  });
});

/* ── Beside the course (core/growth.ts) ──────────────── */
export const growth = computed<Growth>(() => tutorPrefs.value.growth ?? NONE);
export const threads = computed<Thread[]>(() => (teacher.value?.plan && teacher.value.growth) || []);
/** The unit that one is in, or the last one once the course is over: the sound goes on */
const whereabouts = computed(() => unit.value ?? course.value.at(-1));
export const rungOf = (x: Thread): Rung | null =>
  whereabouts.value ? stepOf(x, growth.value, course.value, whereabouts.value.id) : null;
/** What there is today to work on a step with */
const exercisesOf = (r: Rung) =>
  whereabouts.value
    ? made(r.practice, hasIn(taughtBy(whereabouts.value, true), stubborn.value, day()), day()).filter((m) =>
        isDrill(m.id) ? exists(m.id) : there(m.id),
      )
    : [];
export const exerciseOf = (r: Rung) => ofTheDay(exercisesOf(r), states);
/** The threads that are looked after these weeks */
export const goals = computed(() =>
  going(growth.value, day(), (id) => threads.value.some((x) => x.id === id)).flatMap((g) => {
    const thread = threads.value.find((x) => x.id === g.thread)!,
      step = rungOf(thread);
    return step ? [{ thread, step, since: g.since }] : [];
  }),
);
/** What a step is called, and what it is for */
export const strandOf = (s: Step) =>
  s.strand ? teacher.value?.plan?.strands.find((x) => x.id === s.strand) : undefined;
export const labelOf = (s: Step) => strandOf(s)?.title ?? t(KINDS[s.kind]);
/** The exam of playing that closes a unit, among the results of the student */
export const trialId = (u: Unit) => `play-${teacherId.value}.${u.id}`;
/** One of its exercises with the notes of today, if it can be made */
export const ready = (u: Unit, id: string): string | null =>
  made([id], hasIn(taughtBy(u), stubborn.value, day()), day()).find((m) =>
    isDrill(m.id) ? exists(m.id) : there(m.id),
  )?.id ?? null;
/** All that is practised in it is done; if it has an exam, that is what is left. One without music yet, as the first of all, is its lessons. */
export const worked = (u: Unit) =>
  progressOf(u).whole && (u.studies.length + u.works.length > 0 || !leftIn(u).length);
export const over = (u: Unit) =>
  log.value.known.includes(u.id) ||
  (kids.value
    ? grown(u, leftIn(u).length, there, (id) => stateOf(id).stars)
    : worked(u) && (!u.trial?.length || !!profile.value?.exams?.[trialId(u)]?.at));
export const unit = computed(() =>
  course.value.length ? current(course.value, log.value.from, over) : null,
);
/** In which course one is with this teacher, and how far into it */
export const seat = computed(() => {
  const u = unit.value,
    mates = course.value.filter((x) => x.level === u?.level);
  return (
    u && {
      n: u.level,
      title: u.title,
      i: mates.findIndex((x) => x.id === u.id) + 1,
      of: mates.length,
    }
  );
});
export const following = computed(() => {
  const i = course.value.findIndex((u) => u.id === unit.value?.id);
  return i < 0 ? null : (course.value.slice(i + 1).find((u) => !over(u)) ?? null);
});
/** What was before the first unit, and was never played here */
export const before = (u: Unit) =>
  course.value.indexOf(u) < course.value.findIndex((x) => x.id === log.value.from);
export const worksOf = (u: Unit) => u.works.flatMap((id) => cards.value.get(id) ?? []);
export const knows = (id: string) => mastered(id, past.value.lives, states, rules.value?.clean);
const keep = (x: Partial<NonNullable<typeof tutorPrefs.value.course>>) =>
  saveTutor({ course: { ...log.value, ...x }, today: undefined });
/** From this unit on: what comes before is taken as known */
export const goTo = (u: Unit) =>
  keep({ from: u.id, known: log.value.known.filter((x) => x !== u.id), work: undefined });
export const pass = (u: Unit) => keep({ known: [...log.value.known, u.id], work: undefined });
/** One step along the course, and the level with it */
export async function harder(by: 1 | -1) {
  const l = course.value,
    i = l.findIndex((u) => u.id === unit.value?.id),
    to = l[(i < 0 ? l.length : i) + by];
  await declare(Math.min(5, Math.max(1, to?.level ?? level.value + by)));
  if (to) await goTo(to);
  else await saveTutor({ today: undefined });
}

/** The lesson about the instrument that comes first in this unit, if there is one left */
export const lesson = computed(() => (unit.value ? lessonOf(unit.value) : undefined));

/* ── Today ───────────────────────────────────────────── */
export const minutes = computed(() => tutorPrefs.value.minutes ?? 30);
export const setMinutes = (n: number) => saveTutor({ minutes: n, today: undefined });
/** Whether a work can be read with the theory that is known: core/reads.ts says it, which knows of it */
export const legible = shallowRef<(id: string) => boolean>(() => true);
/** Whoever has not been taught three notes yet gets no tune: with only the head of the flute in the hands, a carol is a joke. */
const readyFor = (id: string) => {
  const u = unit.value;
  if (!u || learntNotes.value.size > 2 || !lessons.value.some((x) => x.notes?.length)) return true;
  // Too few for a tune: only what the unit itself asks for, once its notes are there
  return [...u.works, ...u.studies].includes(id) && !leftIn(u).some((x) => x.notes?.length);
};
/** The work of the class: the one chosen, the one being studied, the one of the unit, or what the tutor would propose */
export const work = computed<string | undefined>(() => {
  const mine = log.value.work,
    u = unit.value;
  if (mine && there(mine) && !knows(mine)) return mine;
  const on = u?.works.find((id) => there(id) && past.value.lives[id]?.now === 'working' && !knows(id)),
    going = offers.value.find((o) => o.slot === 'work')?.piece;
  return (
    on ??
    going ??
    // First, those that can be read with what has been learnt
    u?.works.find((id) => there(id) && readyFor(id) && !knows(id) && legible.value(id)) ??
    u?.works.find((id) => there(id) && readyFor(id) && !knows(id)) ??
    offers.value.find((o) => o.slot === 'new' && readyFor(o.piece))?.piece
  );
});
export const takeUp = (piece: string) => keep({ work: piece });
/** Without a course, the exercises are those of the path (core/exercises.ts) */
const HELPS: Partial<Record<Skill, string[]>> = {
  high: ['octaves', 'swell', 'long'],
  low: ['octaves', 'swell', 'long'],
  keys: ['scale', 'arpeggio'],
  fingers: ['scale', 'broken'],
  leaps: ['arpeggio', 'broken', 'octaves'],
  stamina: ['long', 'swell'],
};
/** Of the exercises of the unit, those that help with what costs most, if there are any */
const apt = (l: string[]) => {
  const kinds = HELPS[lagging(memory.value)!] ?? [],
    some = l.filter((id) => kinds.includes(read(id)?.kind ?? ''));
  return some.length ? some : l;
};
const parts = computed<Parts & { place?: Place }>(() => {
  const u = unit.value,
    w = work.value,
    friend = offers.value.find((o) => o.slot === 'friend')?.piece,
    s = u ? study(u, past.value.lives, states, (id) => there(id) && readyFor(id), rules.value) : undefined,
    // Somewhere else that resisted: what resists in the work or in the study is seen to there
    place =
      recall(memory.value.places, day(), (id) => there(id) && id !== w && id !== s && id !== friend) ??
      undefined;
  return {
    place,
    recall: place?.piece,
    sound: u ? freshest(apt(u.sound), states) : 'x.long.G.major.1.tongued',
    technique: u ? freshest(apt(u.technique), states) : 'x.scale.G.major.1.legato',
    study: s !== w ? s : undefined,
    work: w,
    friend: friend !== w && friend !== s ? friend : undefined,
  };
});
/* ── The week ────────────────────────────────────────── */
export const wanted = computed(() => tutorPrefs.value.days ?? DAYS);
export const setDays = (days: number[]) => saveTutor({ days, today: undefined });
/** This one. The first one there is begins today, whatever day it is: nobody signs up to be told to come back tomorrow. */
export const week = computed<Week>(() => {
  const w = tutorPrefs.value.week,
    from = monday(day());
  return w?.from === from
    ? w
    : w
      ? { from, since: from, held: [] }
      : { from, since: day(), held: [], more: [day()] };
});
export const days = computed(() => calendar(day(), wanted.value, week.value, tutorPrefs.value.free));
/** Those with a class, held or to come; and which one is that of today, if there is one */
const classes = computed(() => days.value.filter((d) => d.is !== 'rest')),
  here = computed(() => classes.value.findIndex((d) => d.day === day()));
export const onDay = computed(() => here.value >= 0);
export const nth = computed(() => here.value + 1);
export const ofWeek = computed(() => classes.value.length);
/** The first one there is after today, if it is this week */
export const coming = computed(() => classes.value.find((d) => d.day > day())?.day);
/** The name of a day (see dayNo): “Sunday” */
export const weekday = (day: number, how: 'long' | 'short' = 'long') =>
  new Date(1970, 0, 1 + day, 12).toLocaleDateString(lang.value, { weekday: how });
/** On a day without a class, one more */
export const oneMore = () =>
  saveTutor({ week: { ...week.value, more: [...(week.value.more ?? []), day()] }, free: undefined });
/** How many bars a piece has is only known once it has been opened */
const length = shallowRef<Record<string, number>>({});
export const measured = (id: string, bars: number) => (length.value = { ...length.value, [id]: bars });
/** Looks for it beforehand, to share the work out among the classes of the week */
export async function measure(id: string) {
  const c = cards.value.get(id);
  if (!c || length.value[id]) return;
  const i = await pieceInfo(c).catch(() => null);
  if (i) measured(id, i.bars);
}
const readIn = (id: string) => {
  const l = sessions.value.filter((s) => s.piece === id);
  return (b: Bars) => l.some((s) => s.from <= b[0] && s.to >= b[1]);
};
/** What a class of this week does with the work: that of today, or one after it */
const stageOf = (id: string, n: number): Stage =>
  stage(n, ofWeek.value, length.value[id], !!stateOf(id).completed, readIn(id));
/** As far as the week goes with the work: a bar, or null if it is the whole of it */
export const reach = computed(() => {
  const id = work.value;
  if (!id) return null;
  const to = classes.value.filter((d) => d.day >= day() && d.is === 'class').length;
  return goal(Math.max(1, to), length.value[id], !!stateOf(id).completed, readIn(id));
});
/** The part of the work of today, if it is not all of it: “bars 1–16”, or “the first half” */
export function partOf(s: Step): string {
  if (s.kind !== 'work' || !s.bars) return '';
  const all = length.value[s.piece];
  if (s.bars[0] === 0 && all && s.bars[1] + 1 >= all * 0.4 && s.bars[1] + 1 <= all * 0.6)
    return t('the first half');
  if (all && s.bars[1] === all - 1 && s.bars[0] >= all * 0.4 && s.bars[0] <= all * 0.6)
    return t('the second half');
  return t('bars {0}–{1}', s.bars[0] + 1, s.bars[1] + 1);
}
export const listening = computed(
  () => !!work.value && onDay.value && stageOf(work.value, nth.value).do === 'listen',
);

/** With the notes of the place that resists, exercises are made too: they are looked for in its score, once somebody is in class */
watch(
  () =>
    teaching.value && teacher.value?.plan ? memory.value.places.find((p) => p.how === 'stuck') : undefined,
  async (p) => {
    const c = p && cards.value.get(p.piece),
      xml = c && (await pieceScore(c).catch(() => null));
    stubborn.value = xml ? notesIn(new TextDecoder().decode(xml), p.bars) : [];
  },
);

/** Lessons before the class: one, or some more for whoever begins and has several waiting. With nothing to play yet, the class is made of them;
 *  if there is, most of the time is for playing. */
const LESSON = 5,
  TASK = 3;
export const minutesOf = { lesson: LESSON, task: TASK };
const firstLessons = () => {
  const l = unit.value ? leftIn(unit.value) : [],
    n = !work.value
      ? Math.min(5, Math.floor((minutes.value - theory.value) / LESSON))
      : l.length > 3
        ? Math.floor(minutes.value / 20)
        : 1;
  return l.slice(0, Math.max(1, n)).map((x) => x.id);
};
/** Homework of another day that is still to be done */
const owed = () => tasks.value.filter((x) => !x.done && dayNo(x.at) < day()).map((x) => x.piece);
/** Everybody studies theory with the head of the academy, for as long as there is some left: a third of each class, unless one does not want it */
export const theory = computed(() =>
  tutorPrefs.value.theory === false || kids.value || profile.value?.academy?.whole
    ? 0
    : Math.min(15, Math.max(4, Math.round(minutes.value / 3))),
);
/** What was prepared this morning is what there is until tomorrow, whatever happens meanwhile */
export const today = computed<Today>(() => {
  const kept = tutorPrefs.value.today;
  if (kept?.day === day() && kept.steps.every((s) => card(s.piece))) return kept;
  const first = firstLessons(),
    old = owed(),
    // A class has the minutes that were said, with everything there is in it
    room = Math.max(8, minutes.value - theory.value - first.length * LESSON - old.length * TASK),
    now = work.value ? stageOf(work.value, Math.max(1, nth.value)) : null;
  return {
    day: day(),
    unit: unit.value?.id ?? null,
    lessons: first,
    tasks: old,
    ...(theory.value && { theory: theory.value }),
    steps: plan(room, parts.value, rules.value, turns.value).map((s) =>
      s.kind === 'recall'
        ? { ...s, bars: passage(parts.value.place!), rate: speed(parts.value.place!) }
        : s.kind === 'work' && now?.do === 'part'
          ? { ...s, bars: now.bars }
          : s,
    ),
    skip: [],
  };
});
export const settle = () =>
  tutorPrefs.value.today === today.value ? undefined : saveTutor({ today: today.value });
const played = computed(() => {
  const m = new Map<string, { seconds: number; finished: number; laps: number; last: Session }>();
  for (const s of sessions.value) {
    if (dayNo(s.at) !== day()) continue;
    const x = m.get(s.piece);
    m.set(s.piece, {
      seconds: (x?.seconds ?? 0) + s.seconds,
      finished: (x?.finished ?? 0) + +s.completed,
      laps: (x?.laps ?? 0) + s.loops,
      last: s,
    });
  }
  return m;
});
export const done = (s: Step) => {
  const p = played.value.get(s.piece);
  return today.value.skip.includes(s.piece) || (!!p && enough(s, p.seconds, p.finished, rules.value, p.laps));
};
export const next = computed(() => today.value.steps.find((s) => !done(s)) ?? null);
export const left = computed(() => today.value.steps.filter((s) => !done(s)).length);
/** `what`: a piece, or “theory” */
export const skip = (what: string) =>
  saveTutor({ today: { ...today.value, skip: [...today.value.skip, what] } });
export const unskip = (what: string) =>
  saveTutor({ today: { ...today.value, skip: today.value.skip.filter((x) => x !== what) } });
/** Half of a class is a class: what is written down on the week */
const half = computed(() => {
  const l = today.value.steps,
    all = l.reduce((a, s) => a + s.minutes, 0),
    got = l.reduce((a, s) => a + (played.value.has(s.piece) && done(s) ? s.minutes : 0), 0),
    know = (today.value.lessons ?? []).filter((id) => {
      const x = lessons.value.find((y) => y.id === id);
      return x && learnt(x);
    }).length;
  return (
    (got > 0 || (!all && know > 0)) &&
    got + know * LESSON >= (all + (today.value.lessons?.length ?? 0) * LESSON) / 2
  );
});
watch(
  () => teaching.value && !kids.value && half.value && !week.value.held.includes(day()),
  (yes) => yes && void saveTutor({ week: { ...week.value, held: [...week.value.held, day()] } }),
);
const gentle = (tempo: number, bpm = tempo) =>
  Math.min(1, Math.max(0.5, Math.round((tempo / bpm) * 20) / 20));
/** The speed to play it at: the one that suits, for what is studied; the last one, for the exercises */
export const pace = (piece: string) => {
  const s = today.value.steps.find((x) => x.piece === piece);
  if (s?.rate) return s.rate;
  // The exercises of a year have their speed, whatever they are: a scale of one octave goes slower in the first than in the last
  if (isDrill(piece) && unit.value?.tempo && !stateOf(piece).plays)
    return gentle(unit.value.tempo, card(piece)?.bpm);
  const p = isDrill(piece) ? null : proposal(piece);
  return p ? speedOf(p) : stateOf(piece).rate;
};

/* ── What is said ────────────────────────────────────── */
export const KINDS: Record<Kind, string> = {
  sound: 'Sound',
  technique: 'Technique',
  recall: 'Memory',
  study: 'Study',
  work: 'Work',
  friend: 'Review',
};
/* What is remembered */
/** The place that this step goes back to */
const placeOf = (s: Step) =>
  memory.value.places.find((p) => p.piece === s.piece && p.bars[0] <= s.bars![1] && p.bars[1] >= s.bars![0]);
/** Before going back to a place */
export function again(s: Step): string {
  const p = placeOf(s),
    at = placed(p ?? { piece: s.piece, bars: s.bars! });
  return phrase(p?.how === 'over' ? 'placeCheck' : 'placeAgain', at);
}
/** What became today of a place of this piece that used to resist, if it came out. `now`: what has been played and is not written down yet. */
export function news(piece: string, now?: Lesson): string {
  const all = mine.value.filter((s) => s.piece === piece),
    before = remember(
      all.filter((s) => dayNo(s.at) < day()),
      tutorPrefs.value.forgot,
    ),
    since: Lesson[] = [...all.filter((s) => dayNo(s.at) === day()), ...(now ? [now] : [])],
    p = before.places.find((x) => x.how !== 'over' && fate(x, since) === 'out');
  if (!p) return '';
  return phrase(p.clean + 1 >= M.settled ? 'placeOver' : 'placeOut', placed(p, true));
}
/** On arriving: something settled the last day, or how one of the sides goes. Not every day, or nobody would listen. */
export function remembered(): string {
  const { places, topics } = memory.value,
    then = Math.max(0, ...mine.value.map((s) => dayNo(s.at)).filter((d) => d < day())),
    won = places.find((p) => p.how === 'over' && p.last === then && p.clean === M.settled);
  if (won) return phrase('placeOver', placed(won));
  const l = topics.flatMap((x) =>
    x.how === 'good'
      ? []
      : [
          phrase(
            ({ over: 'topicOver', better: 'topicBetter', stuck: 'topicStuck' } as const)[x.how],
            t(SIDE[x.id]),
          ),
        ],
  );
  return l[day() % (2 * l.length)] ?? '';
}
/** Why this step: one sentence */
export function why(s: Step): string {
  const c = card(s.piece);
  if (s.kind === 'recall') return again(s);
  const g = s.thread ? goals.value.find((x) => x.thread.id === s.thread) : undefined;
  if (g) return `${t('Your goal of these weeks: {0}.', g.step.title)} ${g.step.aim}`;
  if (s.kind === 'sound' || s.kind === 'technique') return strandOf(s)?.why ?? c?.about ?? '';
  const p = proposal(s.piece);
  if (p && p.why !== 'reach') return reason(p);
  return note(s.piece) ?? (p ? reason(p) : '');
}
const SHARPS = ['F♯', 'C♯', 'G♯', 'D♯', 'A♯', 'E♯', 'B♯'],
  FLATS = ['B♭', 'E♭', 'A♭', 'D♭', 'G♭', 'C♭', 'F♭'];
/** As it is written for the instrument at hand: G4 */
export const pitch = (midi: number) => {
  const m = midi + (instrument.value.transpose ?? 0);
  return tone(NAMES[m % 12]) + (Math.floor(m / 12) - 1);
};
function point(s: Sight): string {
  switch (s.k) {
    case 'bars':
      return s.bars[0] === s.bars[1] ? phrase('bar', s.bars[0]) : phrase('bars', ...s.bars);
    case 'signs':
      return phrase(
        'signs',
        (s.n > 0 ? SHARPS : FLATS)
          .slice(0, Math.abs(s.n))
          .map((x) => tone(x))
          .join(', '),
      );
    case 'top':
      return phrase('top', pitch(s.midi), s.bar);
    case 'low':
      return phrase('low', pitch(s.midi), s.bar);
    case 'breath':
      return phrase('breath', s.seconds, s.bar);
    case 'fast':
      return phrase('fast', s.bar);
  }
}
/** Before the first note: what we are going to do, and one thing to look at in this very score. A different one each time it is opened. */
export function briefing(
  info: PieceInfo,
  barOf: (q: number) => number,
  sec: (q: number) => number,
  lesson: boolean,
): string {
  const s = lesson ? today.value.steps.find((x) => x.piece === info.id) : undefined,
    st = stateOf(info.id),
    open = s && !played.value.get(info.id) ? (strandOf(s)?.why ?? phrase(s.kind)) : '',
    own = note(info.id);
  if (info.made) return `${open} ${info.about}`.trim();
  if (s?.kind === 'recall') return `${open} ${again(s)}`.trim();
  // What resists here is said every other time: there are more things in a score
  const p = memory.value.places.find((x) => x.piece === info.id && x.how === 'stuck');
  if (p && st.plays % 2 === 0) return `${open} ${phrase('placeStuck', placed(p, true), p.days)}`.trim();
  const l = [...(own ? [own] : []), ...sights(info, barOf, hardest(st.heat, info.bars), sec).map(point)];
  return `${open} ${l.length ? l[st.plays % l.length] : ''}`.trim();
}
/** After it: what comes now. Outside the class nobody is told what to do. */
export function verdict(s: Session, bars: number): Order {
  const p = played.value.get(s.piece),
    step = today.value.steps.find((x) => x.piece === s.piece);
  return decide(
    {
      rating: s.rating!,
      rate: s.rate,
      times: p?.finished ?? 1,
      seconds: p?.seconds ?? s.seconds,
      room: (step?.minutes ?? 10) * 60,
      hard: hardest(stateOf(s.piece).heat, bars),
      drill: isDrill(s.piece),
    },
    rules.value,
  );
}
const per = (x: number) => Math.round(x * 100);
export function order(o: Order, rating: Rating): string {
  if (o.do === 'on')
    return rating === 'clean'
      ? `${phrase('good')} ${phrase('on')}`
      : `${phrase('enough')} ${phrase('given')}`;
  if (o.do === 'bars')
    return o.bars[0] === o.bars[1]
      ? phrase('only', o.bars[0] + 1, per(o.rate))
      : phrase('some', o.bars[0] + 1, o.bars[1] + 1, per(o.rate));
  return o.why === 'faster'
    ? phrase('faster', per(o.rate))
    : o.why === 'same'
      ? phrase('same')
      : phrase('slower', per(o.rate));
}

/** The same, on a button. `next`: what comes after this in the class. */
export const command = (o: Order, next?: { title: string } | null) =>
  o.do === 'on'
    ? next
      ? t('Go on with the class: {0}', next.title)
      : t('Back to class')
    : o.do === 'again'
      ? t('Again at {0}%', per(o.rate))
      : o.bars[0] === o.bars[1]
        ? t('Repeat bar {0}', o.bars[0] + 1)
        : t('Repeat bars {0}–{1}', o.bars[0] + 1, o.bars[1] + 1);
export const SIGNS = { on: 'class', bars: 'loop', again: 'play' } as const;
/** One that is known already gives its place in the class to the next one of the unit */
export async function swapLesson(id: string) {
  await settle();
  const u = unit.value,
    has = today.value.lessons ?? [],
    to = u && leftIn(u).find((x) => x.id !== id && !has.includes(x.id));
  await saveTutor({
    lessons: [...(tutorPrefs.value.lessons ?? []), id],
    today: {
      ...today.value,
      lessons: [...has.filter((x) => x !== id), ...(to && has.includes(id) ? [to.id] : [])],
    },
  });
}

/* ── Homework ────────────────────────────────────────── */
export const tasks = computed(() =>
  (tutorPrefs.value.tasks ?? [])
    .filter((x) => card(x.piece))
    .map((x) => ({ ...x, done: handed(x, sessions.value, rules.value) })),
);
/** At the end of the class, once a day */
export async function assign() {
  if (today.value.given || left.value || !played.value.size) return;
  const l = homework(
    today.value.steps,
    Object.fromEntries([...played.value].map(([id, p]) => [id, p.last])),
    (id) => {
      const p = memory.value.places.find((x) => x.piece === id && x.how === 'stuck');
      return p ? passage(p) : hardest(stateOf(id).heat, length.value[id] ?? 1e4);
    },
    Date.now(),
    rules.value,
  );
  await saveTutor({ today: { ...today.value, given: true }, tasks: l });
}
export const task = (x: Task) =>
  x.bars
    ? x.bars[0] === x.bars[1]
      ? t('Bar {0}, at {1}%', x.bars[0] + 1, per(x.rate))
      : t('Bars {0} to {1}, at {2}%', x.bars[0] + 1, x.bars[1] + 1, per(x.rate))
    : t('Whole, at {0}%', per(x.rate));

/** What one says of oneself on arriving: from 1 to 5 */
export const STARTS = [
  'I am beginning: five or six notes',
  'Easy tunes, within an octave',
  'Whole pieces, with up to three sharps or flats',
  'Studies and sonatas, up to the high notes',
  'Concert repertoire',
];
/** How the app is used, a little every day */
export const TIPS = [
  'To stop, touch the score anywhere. Touch a bar and you will start from there.',
  'Is there a passage that resists? Touch Repeat, choose its first bar and its last, and it will go round and round.',
  'Slowing down does not change the pitch. Go down to a speed at which it comes out, and climb from there.',
  'You can ask for a guide that plays your part, and take it away when you no longer need it.',
  'If you let me listen to you, at the end I will tell you which notes did not come out, and you will be able to hear yourself.',
  'With the pencil you can write on the score, as on paper: a breath, a fingering, a circle.',
  'In Tuner you have a note that holds still: long notes over it are the best ear training there is.',
  'If a piece in the library appeals to you, open it and touch “Study it in class”: we will work on it together.',
];
const worth = (s: Session) =>
  s.accuracy !== undefined
    ? t('{0}% right at {1}% speed.', Math.floor(s.accuracy * 100), Math.round(s.rate * 100))
    : '';
/** On opening the class. Facts, and no reproaches: days without playing are not mentioned. */
export function greeting(): string {
  const n = next.value,
    u = unit.value,
    last = sessions.value.filter((s) => s.completed && !isDrill(s.piece)).at(-1),
    title = (id: string) => cardOf(id)?.title ?? card(id)?.title ?? '';
  // Once in the class, what matters is how the class goes
  if (lesson.value && left.value === today.value.steps.length) return phrase('lesson', lesson.value.title);
  if (!sessions.value.length) return phrase('first');
  if (!today.value.steps.length && !today.value.lessons?.length) return phrase('empty');
  const old = tasks.value.filter((x) => dayNo(x.at) < day());
  if (!n)
    return [
      phrase('over'),
      phrase(tasks.value.some((x) => !x.done) ? 'tasks' : 'rest'),
      coming.value ? phrase('until', weekday(coming.value)) : phrase('weekOver'),
    ].join(' ');
  if (left.value < today.value.steps.length)
    return `${left.value === 1 ? phrase('one') : phrase('left', left.value)} ${phrase('now', title(n.piece))}`;
  if (old.length)
    return old.every((x) => x.done)
      ? `${phrase('handed')} ${phrase('now', title(n.piece))}`
      : `${phrase('owed')} ${phrase('then')}`;
  const known = remembered();
  if (known) return `${known} ${phrase('now', title(n.piece))}`;
  if (u && progressOf(u).part === 0 && past.value.steps.length) return `${phrase('unit', u.title)} ${u.aim}`;
  if (last && dayNo(last.at) >= day() - 14)
    return `${phrase('last', last.title || title(last.piece))} ${worth(last)}`.trim();
  return `${phrase('back')} ${phrase('calm')}`;
}
/** What it was like, in a sentence, at the end of a piece */
export function remark(s: Session, heardWell: boolean): string {
  const r = s.rating;
  if (!r) return '';
  const wins = knows(s.piece) && r === 'clean';
  if (isDrill(s.piece)) return r === 'clean' ? phrase('neat') : phrase('again');
  if (wins) return phrase('learnt');
  if (r === 'clean') return s.rate < 0.98 ? phrase('clean') : phrase('quick');
  if (r === 'some') return heardWell ? phrase('slips') : phrase('nearly');
  return phrase('lost');
}
