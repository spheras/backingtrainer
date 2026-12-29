import type { Unit } from './teachers';
import type { Life } from './tutor';
import { nextRate } from './practice';
import type { PieceState, Rating, Session } from './types';

/**
 * The class of today: a few steps in the order a teacher would put them, that fit in the minutes there are. What is known goes in and the
 * steps come out: no clock, no storage. How the course moves on is here too. See docs/design/class.md.
 */
/** `recall` is a passage that resisted, some other day and in some other work (core/memory.ts) */
export type Kind = 'sound' | 'technique' | 'recall' | 'study' | 'work' | 'friend';
export interface Step {
  kind: Kind;
  piece: string;
  minutes: number;
  /** only these: of a `recall`, or the part of the work that is read today */ bars?: [number, number];
  rate?: number;
  /** which of the strands of the teacher it is (core/teaching.ts); its `kind` is then `technique` */ strand?: string;
  /** and of what goes on beside the course, if it is a goal of these weeks (core/growth.ts) */ thread?: string;
}
/** An exercise of a strand, for the class of today */
export interface Turn {
  strand: string;
  piece: string;
  share?: number;
  room?: number;
  thread?: string;
}
export const MINUTES = [10, 20, 30, 45, 60];

/** How a teacher does things: what each one does not say is like this */
export interface Rules {
  /** how the time is shared out: the work gets what is left over, and the most of it */ share: Record<
    Kind,
    number
  >;
  /** from how many minutes on there is room for each thing */ room: Record<Kind, number>;
  /** the speed at which a clean work is learnt, and a clean study */ clean: number;
  cleanStudy: number;
  /** the share of its minutes after which a step is done */ enough: number;
  /** nobody plays the same thing more often than this in a class */ times: number;
  /** the slowest that is asked for */ slowest: number;
  /** homework, at the most */ tasks: number;
  /** seconds on it that make it done */ handed: number;
}
export const RULES: Rules = {
  share: { sound: 1, technique: 1.4, recall: 0.7, study: 2.2, work: 3.6, friend: 1.4 },
  room: { sound: 0, technique: 15, recall: 15, study: 25, work: 0, friend: 15 },
  clean: 0.9,
  cleanStudy: 0.8,
  enough: 0.6,
  times: 3,
  slowest: 0.5,
  tasks: 2,
  handed: 60,
};
/** The order of a class */
const ORDER: Kind[] = ['sound', 'technique', 'recall', 'study', 'work', 'friend'];
/** What there is for each part of the class; what is missing leaves its time to the rest */
export type Parts = Partial<Record<Kind, string>>;
export function plan(
  minutes: number,
  parts: Parts,
  { share, room }: Rules = RULES,
  /** what the teacher has for each strand of today, in place of the sound and the technique */ turns?: Turn[],
): Step[] {
  const fits = (k: Kind) =>
    !!parts[k] &&
    (minutes >= room[k] ||
      // With no old friend waiting, a short class has room for a study
      (k === 'study' && !parts.friend && minutes >= room.friend));
  const some = ORDER.filter(fits);
  const own = (turns ?? []).filter((x) => minutes >= (x.room ?? 0)),
    rest = turns?.length ? some.filter((k) => k !== 'sound' && k !== 'technique') : some,
    weigh = (x: Turn) => x.share ?? share.sound,
    sum = () => own.reduce((a, x) => a + weigh(x), 0) + rest.reduce((a, k) => a + share[k], 0) || 1;
  // Nothing is done in one minute: with little time there are fewer things, and not all of them hurried
  while (own.length > 1 && own.some((x) => (minutes * weigh(x)) / sum() < 1.5)) own.pop();
  const all = sum(),
    long = (x: number) => Math.max(2, Math.round((minutes * x) / all)),
    steps: Step[] = [
      ...own.map((x) => ({
        kind: 'technique' as const,
        strand: x.strand,
        ...(x.thread && { thread: x.thread }),
        piece: x.piece,
        minutes: long(weigh(x)),
      })),
      ...rest.map((kind) => ({ kind, piece: parts[kind]!, minutes: long(share[kind]) })),
    ];
  const big = steps.find((s) => s.kind === 'work') ?? steps.at(-1);
  if (big) big.minutes = Math.max(2, big.minutes + minutes - steps.reduce((a, s) => a + s.minutes, 0));
  return steps;
}

export type States = Record<string, PieceState | undefined>;
export type Lives = Record<string, Life>;
/** Finished as far as the course is concerned: learnt, or played clean at nearly full speed (a study, somewhat less) */
export const mastered = (id: string, lives: Lives, states: States, enough = RULES.clean) =>
  lives[id]?.now === 'learnt' || (states[id]?.clean ?? 0) >= enough;
export interface Progress {
  /** exercises played to the end, out of the ones asked for */ warm: [done: number, of: number];
  study: [number, number];
  work: [number, number];
  /** 0 to 1 */ part: number;
  whole: boolean;
}
/** Two exercises, a study and a work close a unit. `there`: a piece may be missing, if a library is turned off. */
export function progress(
  u: Unit,
  lives: Lives,
  states: States,
  there: (id: string) => boolean,
  r: Rules = RULES,
  /** the exercises of its strands, if the teacher has them: how many of them there are, and how many have been played */ turns?: [
    done: number,
    of: number,
  ],
): Progress {
  const count = (l: string[], ok: (id: string) => boolean, of: number): [number, number] => {
      const n = Math.min(of, l.length);
      return [Math.min(n, l.filter(ok).length), n];
    },
    warm = turns ?? count([...u.sound, ...u.technique], (id) => !!states[id]?.completed, 2),
    study = count(u.studies.filter(there), (id) => mastered(id, lives, states, r.cleanStudy), 1),
    work = count(u.works.filter(there), (id) => mastered(id, lives, states, r.clean), 1),
    done = warm[0] * 0.5 + study[0] * 1.5 + work[0] * 2.5,
    of = warm[1] * 0.5 + study[1] * 1.5 + work[1] * 2.5;
  return {
    warm,
    study,
    work,
    part: of ? done / of : 0,
    whole: study[0] === study[1] && work[0] === work[1] && warm[0] === warm[1],
  };
}
/** Where somebody of this level begins: what comes before is taken as known */
export const placed = (course: Unit[], level: number): string =>
  (course.find((u) => u.level >= level) ?? course.at(-1)!).id;
/** Where the student is: the first one from there on that is not finished */
export function current(course: Unit[], from: string, over: (u: Unit) => boolean): Unit | null {
  const i = Math.max(
    0,
    course.findIndex((u) => u.id === from),
  );
  return course.slice(i).find((u) => !over(u)) ?? null;
}

/** Among several, the one played least, and of those the one left alone the longest */
export const freshest = (ids: string[], states: States): string | undefined =>
  [...ids].sort(
    (a, b) =>
      (states[a]?.completed ?? 0) - (states[b]?.completed ?? 0) ||
      (states[a]?.last ?? 0) - (states[b]?.last ?? 0),
  )[0];
/** The study at hand: one that was begun, or else the first that is not known */
export const study = (
  u: Unit,
  lives: Lives,
  states: States,
  there: (id: string) => boolean,
  r: Rules = RULES,
) => {
  const l = u.studies.filter((id) => there(id) && !mastered(id, lives, states, r.cleanStudy));
  return l.find((id) => lives[id]) ?? l[0];
};
/** A step is done when it has been played for more or less the time it had, or to the end if it is a page to be played once or twice */
export const enough = (s: Step, seconds: number, finished: number, r: Rules = RULES, laps = 0) =>
  seconds >= s.minutes * 60 * r.enough ||
  finished >= (s.kind === 'work' || s.kind === 'study' ? r.times : 1) ||
  (!!s.bars && laps >= r.times);

/* ── What comes after each time through: the teacher decides ─── */
export type Order =
  | { do: 'on' } // to the next thing
  | { do: 'again'; rate: number; why: 'slower' | 'faster' | 'same' }
  | { do: 'bars'; bars: [number, number]; rate: number };
export interface Outcome {
  rating: Rating;
  rate: number;
  /** times it was finished today, this one included */ times: number;
  /** seconds played today, and the ones there were */ seconds: number;
  room: number;
  /** where it goes wrong, if that is known */ hard: [number, number] | null;
  /** an exercise */ drill: boolean;
}
/** Nobody is kept on the same thing for ever: after three times, or when the time is over, one goes on, and what is left is homework */
export function decide(o: Outcome, r: Rules = RULES): Order {
  const late = o.seconds >= o.room,
    slow = Math.max(r.slowest, nextRate(o.rate, 'lost'));
  if (o.times >= r.times || (late && o.rating !== 'lost')) return { do: 'on' };
  if (o.rating === 'clean')
    return o.rate >= 0.98 || o.drill || late
      ? { do: 'on' }
      : { do: 'again', rate: Math.min(1, nextRate(o.rate, 'clean')), why: 'faster' };
  if (o.rating === 'some')
    return o.hard && !o.drill
      ? { do: 'bars', bars: o.hard, rate: Math.min(o.rate, 0.9) }
      : { do: 'again', rate: o.rate, why: 'same' };
  if (late && o.times > 1) return { do: 'on' };
  return o.hard && o.times > 1 && !o.drill
    ? { do: 'bars', bars: o.hard, rate: slow }
    : { do: 'again', rate: slow, why: 'slower' };
}

/** Something to do before the next class */
export interface Task {
  piece: string;
  bars?: [number, number];
  rate: number;
  /** when it was given */ at: number;
}
/** What is left to do of the class: the passage of the work that resisted, or else the exercise that did not come out. Two things, usually. */
export function homework(
  steps: Step[],
  last: Record<string, { rating?: Rating; rate: number } | undefined>,
  hard: (piece: string) => [number, number] | null,
  at: number,
  r: Rules = RULES,
): Task[] {
  const order: Kind[] = ['work', 'study', 'technique', 'sound', 'friend'],
    out: Task[] = [];
  for (const k of order) {
    if (out.length >= r.tasks) break;
    const s = steps.find((x) => x.kind === k),
      l = s && last[s.piece];
    if (!s || !l || l.rating === 'clean') continue;
    const bars = k === 'work' || k === 'study' ? hard(s.piece) : null;
    if (!bars && l.rating === undefined) continue;
    out.push({ piece: s.piece, ...(bars && { bars }), rate: Math.max(r.slowest, Math.min(0.8, l.rate)), at });
  }
  return out;
}
/** A minute on it after it was given is enough to call it done: there is nobody to cheat here */
export const handed = (t: Task, sessions: Pick<Session, 'piece' | 'at' | 'seconds'>[], r: Rules = RULES) =>
  sessions.filter((s) => s.piece === t.piece && s.at > t.at).reduce((a, s) => a + s.seconds, 0) >= r.handed;
