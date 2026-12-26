import { computed, shallowRef } from 'vue';
import { NOTES as NAMES } from '../audio/pitch';
import { sights, type Sight } from './brief';
import { COURSE, NOTES, type Unit } from './course';
import { drillCard } from './exercises';
import { isDrill } from './drills';
import { t, tone } from './i18n';
import { cardOf, declare, level, offers, past, proposal, reason, speedOf, tutoring } from './coach';
import {
  current,
  decide,
  enough,
  freshest,
  handed,
  homework,
  mastered,
  placed,
  plan,
  progress,
  study,
  type Kind,
  type Order,
  type Parts,
  type Step,
  type Task,
} from './lesson';
import { kids, pieces, profile, saveTutor, sessions, stateOf, states, tutorPrefs } from './state';
import { dayNo } from './tutor';
import { hardest } from './practice';
import type { PieceCard, PieceInfo, Rating, Session, Today } from './types';

/** The teacher in the app: the class of today, where the course goes, and what is said. The rules are in core/lesson.ts; what is worth playing, in core/tutor.ts. */

/** Who there is to choose from: each teacher has an instrument. For now she lives in the app; docs/design/teachers.md
 *  says how the next ones will come, each from a repository of their own. */
export const TEACHERS = [
  {
    id: 'aurelia',
    name: 'Aurelia',
    instrument: 'flute',
    says: 'A clear sound, short exercises and music worth playing.',
  },
];
export const NAME = TEACHERS[0].name;
/** What is taught here, and what will be, as soon as it has a teacher */
export const SUBJECTS = [
  { id: 'flute', name: 'Transverse flute' },
  { id: 'recorder', name: 'Recorder' },
  { id: 'melodica', name: 'Melodica' },
  { id: 'sax', name: 'Saxophone' },
].map((x) => ({ ...x, taught: TEACHERS.some((p) => p.instrument === x.id) }));
/** Who receives whoever arrives: the head of the academy */
export const HEAD = 'Maestro Tutti';
const day = () => dayNo(Date.now());
/** Children have their friends, and whoever prefers to go alone, the library */
export const hired = computed(() => !!profile.value && !kids.value && tutoring.value);
/** Given the day off, she is not seen until tomorrow, unless she is called */
export const resting = computed(() => hired.value && tutorPrefs.value.free === day());
/** Whoever was here before her, or filled in the form, has not been introduced yet */
export const stranger = computed(() => hired.value && !tutorPrefs.value.minutes);
export const teaching = computed(() => hired.value && !stranger.value && !resting.value);
export const rest = () => saveTutor({ free: day() });
export const call = () => saveTutor({ free: undefined });
export const dismiss = () => saveTutor({ off: true });
export const hire = () => saveTutor({ off: false, free: undefined });
const cards = computed(() => new Map(pieces.value.map((p) => [p.id, p])));
export const card = (id: string): PieceCard | null => cards.value.get(id) ?? drillCard(id);
const there = (id: string) => cards.value.has(id);

/* ── The course ──────────────────────────────────────── */
/** It is written for the flute: with another instrument there would be a class without it */
export const course = computed(() => (profile.value?.instrument === 'Flute' ? COURSE : []));
const log = computed(
  () =>
    tutorPrefs.value.course ?? {
      from: course.value.length ? placed(course.value, level.value) : '',
      known: [],
    },
);
export const progressOf = (u: Unit) => progress(u, past.value.lives, states, there);
export const over = (u: Unit) => log.value.known.includes(u.id) || progressOf(u).whole;
export const unit = computed(() =>
  course.value.length ? current(course.value, log.value.from, over) : null,
);
export const following = computed(() => {
  const i = course.value.findIndex((u) => u.id === unit.value?.id);
  return i < 0 ? null : (course.value.slice(i + 1).find((u) => !over(u)) ?? null);
});
/** What was before the first unit, and was never played here */
export const before = (u: Unit) =>
  course.value.indexOf(u) < course.value.findIndex((x) => x.id === log.value.from);
export const worksOf = (u: Unit) => u.works.flatMap((id) => cards.value.get(id) ?? []);
export const knows = (id: string) => mastered(id, past.value.lives, states);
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

/* ── Today ───────────────────────────────────────────── */
export const minutes = computed(() => tutorPrefs.value.minutes ?? 30);
export const setMinutes = (n: number) => saveTutor({ minutes: n, today: undefined });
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
    u?.works.find((id) => there(id) && !knows(id)) ??
    offers.value.find((o) => o.slot === 'new')?.piece
  );
});
export const takeUp = (piece: string) => keep({ work: piece });
/** Without a course, the exercises are those of the path (core/exercises.ts) */
const parts = computed<Parts>(() => {
  const u = unit.value,
    w = work.value,
    friend = offers.value.find((o) => o.slot === 'friend')?.piece,
    s = u ? study(u, past.value.lives, states, there) : undefined;
  return {
    sound: u ? freshest(u.sound, states) : 'x.long.G.major.1.tongued',
    technique: u ? freshest(u.technique, states) : 'x.scale.G.major.1.legato',
    study: s !== w ? s : undefined,
    work: w,
    friend: friend !== w && friend !== s ? friend : undefined,
  };
});
/** What was prepared this morning is what there is until tomorrow, whatever happens meanwhile */
export const today = computed<Today>(() => {
  const kept = tutorPrefs.value.today;
  return kept?.day === day() && kept.steps.every((s) => card(s.piece))
    ? kept
    : { day: day(), unit: unit.value?.id ?? null, steps: plan(minutes.value, parts.value), skip: [] };
});
export const settle = () =>
  tutorPrefs.value.today === today.value ? undefined : saveTutor({ today: today.value });
const played = computed(() => {
  const m = new Map<string, { seconds: number; finished: number; last: Session }>();
  for (const s of sessions.value) {
    if (dayNo(s.at) !== day()) continue;
    const x = m.get(s.piece);
    m.set(s.piece, {
      seconds: (x?.seconds ?? 0) + s.seconds,
      finished: (x?.finished ?? 0) + +s.completed,
      last: s,
    });
  }
  return m;
});
export const done = (s: Step) => {
  const p = played.value.get(s.piece);
  return today.value.skip.includes(s.piece) || (!!p && enough(s, p.seconds, p.finished));
};
export const next = computed(() => today.value.steps.find((s) => !done(s)) ?? null);
export const left = computed(() => today.value.steps.filter((s) => !done(s)).length);
export const skip = (s: Step) =>
  saveTutor({ today: { ...today.value, skip: [...today.value.skip, s.piece] } });
export const unskip = (s: Step) =>
  saveTutor({ today: { ...today.value, skip: today.value.skip.filter((x) => x !== s.piece) } });
/** The one after this in the class, for the end of a piece */
export const after = (piece: string) => {
  const l = today.value.steps,
    i = l.findIndex((s) => s.piece === piece);
  return l.slice(i + 1).find((s) => !done(s)) ?? l.find((s) => s.piece !== piece && !done(s)) ?? null;
};
/** The speed to play it at: the one that suits, for what is studied; the last one, for the exercises */
export const pace = (piece: string) => {
  const p = isDrill(piece) ? null : proposal(piece);
  return p ? speedOf(p) : stateOf(piece).rate;
};

/* ── What is said ────────────────────────────────────── */
export const KINDS: Record<Kind, string> = {
  sound: 'Sound',
  technique: 'Technique',
  study: 'Study',
  work: 'Work',
  friend: 'Review',
};
/** Why this step: one sentence */
export function why(s: Step): string {
  const c = card(s.piece);
  if (s.kind === 'sound' || s.kind === 'technique') return c?.about ?? '';
  const p = proposal(s.piece);
  if (p && p.why !== 'reach') return reason(p);
  return NOTES[s.piece] ? t(NOTES[s.piece]) : p ? reason(p) : '';
}
const SHARPS = ['F♯', 'C♯', 'G♯', 'D♯', 'A♯', 'E♯', 'B♯'],
  FLATS = ['B♭', 'E♭', 'A♭', 'D♭', 'G♭', 'C♭', 'F♭'];
const note = (midi: number) => {
  const m = midi + (profile.value?.transpose ?? 0);
  return tone(NAMES[m % 12]) + (Math.floor(m / 12) - 1);
};
function point(s: Sight): string {
  switch (s.k) {
    case 'bars':
      return s.bars[0] === s.bars[1]
        ? t('Bar {0} put up a fight last time: look at it before you begin.', s.bars[0])
        : t('Bars {0} to {1} put up a fight last time: look at them before you begin.', ...s.bars);
    case 'signs':
      return t(
        'Look at the key signature before you begin: {0}.',
        (s.n > 0 ? SHARPS : FLATS)
          .slice(0, Math.abs(s.n))
          .map((x) => tone(x))
          .join(', '),
      );
    case 'top':
      return t('The highest note is {0}, in bar {1}: have the air ready for it.', note(s.midi), s.bar);
    case 'low':
      return t('In bar {1} you go down to {0}: slow air, and do not push.', note(s.midi), s.bar);
    case 'breath':
      return t(
        'From bar {1} on there are {0} seconds without a rest: decide now where you will breathe.',
        s.seconds,
        s.bar,
      );
    case 'fast':
      return t('Where it runs is bar {0}: choose the speed for that one, and not for the first.', s.bar);
  }
}
const OPENING: Record<Kind, string> = {
  sound: 'We begin with the sound.',
  technique: 'Now, the fingers.',
  study: 'Time for the study.',
  work: 'And now, the work.',
  friend: 'And something you already know, to enjoy it.',
};
/** Before the first note: what we are going to do, and one thing to look at in this very score. A different one each time it is opened. */
export function briefing(
  info: PieceInfo,
  barOf: (q: number) => number,
  sec: (q: number) => number,
  lesson: boolean,
): string {
  const s = lesson ? today.value.steps.find((x) => x.piece === info.id) : undefined,
    st = stateOf(info.id),
    open = s && !played.value.get(info.id) ? t(OPENING[s.kind]) : '';
  if (info.made) return `${open} ${info.about}`.trim();
  const l = [
    ...(NOTES[info.id] ? [t(NOTES[info.id])] : []),
    ...sights(info, barOf, hardest(st.heat, info.bars), sec).map(point),
  ];
  return `${open} ${l.length ? l[st.plays % l.length] : ''}`.trim();
}
/** After it: what she decides. Outside the class nobody is told what to do. */
export function verdict(s: Session, bars: number): Order {
  const p = played.value.get(s.piece),
    step = today.value.steps.find((x) => x.piece === s.piece);
  return decide({
    rating: s.rating!,
    rate: s.rate,
    times: p?.finished ?? 1,
    seconds: p?.seconds ?? s.seconds,
    room: (step?.minutes ?? 10) * 60,
    hard: hardest(stateOf(s.piece).heat, bars),
    drill: isDrill(s.piece),
  });
}
const per = (x: number) => Math.round(x * 100);
export function order(o: Order, rating: Rating): string {
  if (o.do === 'on')
    return rating === 'clean'
      ? `${t('Very good: that is how it goes.')} ${t('We go on.')}`
      : `${t('Enough of this for today: tomorrow it will come out better.')} ${t('It goes into your homework.')}`;
  if (o.do === 'bars')
    return o.bars[0] === o.bars[1]
      ? t(
          'It gets stuck in bar {0}. Only that one, at {1}%, round and round until it comes out.',
          o.bars[0] + 1,
          per(o.rate),
        )
      : t(
          'It gets stuck between bars {0} and {1}. Only those, at {2}%, round and round until they come out.',
          o.bars[0] + 1,
          o.bars[1] + 1,
          per(o.rate),
        );
  return o.why === 'faster'
    ? t('Clean. Now a touch faster: at {0}%.', per(o.rate))
    : o.why === 'same'
      ? t('Nearly there. Once more, just the same, and listen to yourself.')
      : t('Too much at once. Slower, at {0}%, and let the notes come.', per(o.rate));
}

/* ── Homework ────────────────────────────────────────── */
const length = shallowRef<Record<string, number>>({});
/** How many bars a piece has is only known once it has been opened */
export const measured = (id: string, bars: number) => (length.value = { ...length.value, [id]: bars });
export const tasks = computed(() =>
  (tutorPrefs.value.tasks ?? [])
    .filter((x) => card(x.piece))
    .map((x) => ({ ...x, done: handed(x, sessions.value) })),
);
/** At the end of the class, once a day */
export async function assign() {
  if (today.value.given || left.value || !played.value.size) return;
  const l = homework(
    today.value.steps,
    Object.fromEntries([...played.value].map(([id, p]) => [id, p.last])),
    (id) => hardest(stateOf(id).heat, length.value[id] ?? 1e4),
    Date.now(),
  );
  await saveTutor({ today: { ...today.value, given: true }, tasks: l });
}
export const task = (x: Task) =>
  x.bars
    ? x.bars[0] === x.bars[1]
      ? t('Bar {0}, at {1}%', x.bars[0] + 1, per(x.rate))
      : t('Bars {0} to {1}, at {2}%', x.bars[0] + 1, x.bars[1] + 1, per(x.rate))
    : t('Whole, at {0}%', per(x.rate));

/** How the app is used, a little every day */
export const TIPS = [
  'To stop, touch the score anywhere. Touch a bar and you will start from there.',
  'Is there a passage that resists? Touch Repeat, choose its first bar and its last, and it will go round and round.',
  'Slowing down does not change the pitch. Go down to a speed at which it comes out, and climb from there.',
  'You can ask for a guide flute that plays your part, and take it away when you no longer need it.',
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
  if (!sessions.value.length) return t('This is your place: a class made for you every day. Shall we begin?');
  if (!today.value.steps.length)
    return t('There is nothing here to prepare a class with yet. Look in the library.');
  const old = tasks.value.filter((x) => dayNo(x.at) < day());
  if (!n)
    return `${t('That is all for today.')} ${t(
      tasks.value.some((x) => !x.done)
        ? 'I leave you some homework. See you tomorrow.'
        : 'What you have practised settles while you sleep. See you tomorrow.',
    )}`;
  if (left.value < today.value.steps.length)
    return `${t(left.value === 1 ? 'Only one thing left.' : 'There are {0} things left.', left.value)} ${t('Now, “{0}”.', title(n.piece))}`;
  if (old.length)
    return old.every((x) => x.done)
      ? `${t('Homework done: well done.')} ${t('Now, “{0}”.', title(n.piece))}`
      : `${t('Your homework is still there: five minutes, and we get it out of the way.')} ${t('Then, the class.')}`;
  if (u && progressOf(u).part === 0 && past.value.steps.length)
    return `${t('Today we begin something new: {0}.', t(u.title))} ${t(u.aim)}`;
  if (last && dayNo(last.at) >= day() - 14)
    return `${t('Last time you played “{0}”.', last.title || title(last.piece))} ${worth(last)}`.trim();
  return `${t('Good to hear you.')} ${t('Let us begin calmly.')}`;
}
/** What it was like, in a sentence, at the end of a piece */
export function remark(s: Session, heardWell: boolean): string {
  const r = s.rating;
  if (!r) return '';
  const wins = knows(s.piece) && r === 'clean';
  if (isDrill(s.piece))
    return r === 'clean'
      ? t('Even and calm. Tomorrow, in another key.')
      : t('Slower, and only one thing in mind: that all the notes are alike.');
  if (wins) return t('This one is yours now. I will bring it back in a few days, so that it stays.');
  if (r === 'clean')
    return s.rate < 0.98
      ? t('Clean. When it comes out twice in a row, we go up a little.')
      : t('Clean and at speed. One more day like that and you have learnt it.');
  if (r === 'some')
    return heardWell
      ? t('Nearly there. Look where the slips are: they are usually always in the same place.')
      : t('Nearly there. Do not repeat it whole: go to the bar that failed.');
  return t('Too much at once. Take four bars, slowly, and forget the rest for today.');
}
