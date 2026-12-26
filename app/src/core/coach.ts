import { computed, reactive } from 'vue';
import { lang, t } from './i18n';
import { christmas, day, LEVELS } from './practice';
import {
  accept,
  asked,
  known,
  patchState,
  pieces,
  profile,
  saveTutor,
  sessions,
  stateOf,
  states,
  toast,
  tutorPrefs,
  type Known,
} from './state';
import { perform } from './nav';
import type { Skill } from './skills';
import { isDrill } from './drills';
import { drillCard } from './exercises';
import { fits } from './instruments';
import {
  C,
  dayNo,
  offer,
  rank,
  replay,
  slotOf,
  type Candidate,
  type Now,
  type Offer,
  type Past,
  type Proposal,
} from './tutor';

/** The tutor in the app: what core/tutor.ts works out, with the state of this player, and what is said about it */

/**
 * What the microphone says of each side (high notes, keys…) is kept, but not used yet: that needs an ear that does not call a right note
 * missing, checked against a real flute. Until then only the level moves. See docs/design/tutor.md, step 4.
 */
const SIDES = false;

const works = computed(() => new Map(pieces.value.map((p) => [p.id, p])));
/** What is known of a piece by its id, also if it has left the catalogue. An exercise is always there: the app writes it. */
export const cardOf = (id: string): Omit<Known, 'traits'> | undefined =>
  works.value.get(id) ?? known.value[id] ?? drillCard(id) ?? undefined;
/** All that the sessions tell. It is worked out the first time it is asked for, and again when they change.
 * Exercises are practice, but they are not works to learn, nor do they say at which level one plays. */
export const past = computed<Past>(() =>
  replay(
    sessions.value.filter((s) => !isDrill(s.piece)),
    (id) => {
      const traits = asked.value[id] ?? known.value[id]?.traits;
      return traits && { traits, kids: cardOf(id)?.kids };
    },
    tutorPrefs.value.began ?? profile.value?.level ?? 1,
    tutorPrefs.value.nudges,
    SIDES,
  ),
);
export const tutoring = computed(() => !tutorPrefs.value.off);
export const level = computed(() => past.value.level);

const now = computed<Now>(() => {
  const time: Record<string, number> = {};
  let sum = 0;
  for (const s of sessions.value) {
    const k = isDrill(s.piece) ? '' : cardOf(s.piece)?.collection;
    if (!k) continue;
    time[k] = (time[k] ?? 0) + s.seconds;
    sum += s.seconds;
  }
  const taste = Object.fromEntries(Object.entries(time).map(([k, s]) => [k, s / sum]));
  for (const p of pieces.value)
    if (states[p.id]?.fav) taste[p.collection] = Math.min(1, (taste[p.collection] ?? 0) + 0.25);
  return {
    day: dayNo(Date.now()),
    student: past.value.student,
    lives: past.value.lives,
    kids: !!profile.value?.kids,
    season: christmas(),
    no: new Set(tutorPrefs.value.no),
    later: tutorPrefs.value.later,
    taste,
    flute: profile.value?.instrument === 'Flute',
  };
});
const candidates = computed<Candidate[]>(() => {
  const mine = profile.value?.instrument ?? 'Flute';
  return pieces.value.flatMap((card) => {
    const traits = asked.value[card.id];
    // Something being played already may not fit the instrument, and that is up to the player
    return traits && (fits(card).includes(mine) || card.imported || past.value.lives[card.id])
      ? [{ card, traits }]
      : [];
  });
});

/** How many times “another” was asked for in each place. Not kept: tomorrow is another day. */
const turns = reactive<Record<string, number>>({});
const away = computed(() => {
  const last = Math.max(0, ...sessions.value.map((s) => s.at));
  return !!last && Date.now() - last > C.away * 864e5;
});
export const offers = computed(() => offer(candidates.value, now.value, turns, away.value));
/** More works within reach, for the row under the proposals */
export const reach = computed(() => {
  const out = new Set(offers.value.map((o) => o.piece));
  return rank(candidates.value, now.value).filter((p) => !out.has(p.piece));
});
/** What comes after a piece: the new work that suits best */
export const following = (piece: string) =>
  rank(candidates.value, now.value).find((p) => p.piece !== piece)?.piece ?? null;

/* ── What the player answers ─────────────────────────── */
/** The proposals were taken notice of */
const heeded = () => void (tutorPrefs.value.quiet && saveTutor({ quiet: 0 }));
export function another(o: Offer) {
  heeded();
  turns[o.key] = (turns[o.key] ?? 0) + 1;
}
export function play(o: Proposal) {
  heeded();
  accept(o.piece, slotOf(o));
  void patchState(o.piece, { rate: speedOf(o) });
  void perform(o.piece);
}
/** Children begin slowly and without a word about it, as on the page of the piece */
export const speedOf = (o: Proposal) => (profile.value?.kids ? (stateOf(o.piece).stars ? 1 : 0.7) : o.rate);

/** Days that “later” lasts */
const LATER = 14;
export function later(o: Proposal) {
  const was = tutorPrefs.value.later;
  void saveTutor({ later: { ...was, [o.piece]: now.value.day + LATER }, quiet: 0 });
  toast('I will bring it back in two weeks', 'Undo', () => void saveTutor({ later: was }));
}
export function refuse(o: Proposal) {
  const was = tutorPrefs.value.no;
  void saveTutor({ no: [...was, o.piece], quiet: 0 });
  toast('I will not propose it again', 'Undo', () => void saveTutor({ no: was }));
}
export const readmit = (piece: string) => {
  const { [piece]: _, ...rest } = tutorPrefs.value.later;
  void saveTutor({ no: tutorPrefs.value.no.filter((x) => x !== piece), later: rest });
};
export const aside = computed(() => [
  ...tutorPrefs.value.no.map((id) => ({ id, until: 0 })),
  ...Object.entries(tutorPrefs.value.later)
    .filter(([, until]) => until > now.value.day)
    .map(([id, until]) => ({ id, until })),
]);
/** Half a step up or down, from now on */
export function nudge(by: number) {
  const was = tutorPrefs.value.nudges;
  void saveTutor({ nudges: [...was, { at: Date.now(), by }], quiet: 0 });
  toast(
    by > 0 ? 'I will aim a little higher' : 'I will aim a little lower',
    'Undo',
    () => void saveTutor({ nudges: was }),
  );
}
/** Another level said in the profile: it counts from now on, and does not rewrite the past */
export const declare = (to: number) =>
  saveTutor({
    began: tutorPrefs.value.began ?? profile.value?.level ?? to,
    nudges: [...tutorPrefs.value.nudges, { at: Date.now(), to }],
  });
/** Three days seen and left alone: from then on, one line, until it is opened */
export const folded = computed(() => tutorPrefs.value.quiet >= 3);
export function seen() {
  const today = day(Date.now()),
    p = tutorPrefs.value;
  if (!profile.value || p.off || p.seen === today) return;
  void saveTutor({ seen: today, quiet: p.seen && !profile.value.kids ? p.quiet + 1 : 0 });
}
export const unfold = () => void saveTutor({ quiet: 0 });

/* ── What it says: facts, in two short sentences at most ── */
const NAMES: Partial<Record<Skill, string>> = {
  high: 'The high notes will be the work.',
  keys: 'The key will be the work.',
  fingers: 'The fast notes will be the work.',
  leaps: 'The leaps will be the work.',
  stamina: 'The breath will be the work.',
};
/** What the work asks most for, if it stands out. Rhythm and low notes are measured too roughly to be named. */
const toil = (p: Proposal) => {
  const s = p.gap.hardest;
  return p.gap.by[s] > 0.25 && NAMES[s] ? t(NAMES[s]) : '';
};
const stands = (p: Proposal) =>
  t(
    p.gap.by.whole > 0.15
      ? 'A touch above what you play.'
      : p.gap.by.whole < -0.15
        ? 'A little under what you play.'
        : 'Right at your level.',
  );
const per = (x: number) => Math.round(x * 100);
export const dated = (at: number, long = false) => {
  const d = new Date(at),
    far = d.getFullYear() !== new Date().getFullYear();
  return d.toLocaleDateString(lang.value, {
    day: 'numeric',
    month: long ? 'long' : 'short',
    ...(far ? { year: 'numeric' } : {}),
  });
};
/** The date of a day (see dayNo) */
export const datedDay = (n: number) => dated(new Date(1970, 0, 1 + n, 12).getTime());
export const hm = (min: number) => {
  if (min > 0 && min < 1) return '<1 min';
  const m = Math.round(min),
    h = Math.floor(m / 60);
  // After so many hours, nobody counts the minutes
  return h ? `${h} h${h < 20 && m % 60 ? ` ${m % 60} min` : ''}` : `${m} min`;
};
export function reason(p: Proposal): string {
  const l = past.value.lives[p.piece],
    k = l?.took,
    went = !k
      ? ''
      : k.heard
        ? t('{0}% right at {1}% speed.', per(k.right), per(k.rate))
        : t(
            k.right >= 0.95
              ? 'Clean at {0}%.'
              : k.right >= 0.75
                ? 'A few slips at {0}%.'
                : 'You got lost at {0}%.',
            per(k.rate),
          );
  switch (p.why) {
    case 'begin':
      return `${t('You told me “{0}”, so I begin here.', t(LEVELS[profile.value?.level ?? 1]))} ${toil(p)}`.trim();
    case 'change':
      return `${t('Nothing like the last ones.')} ${stands(p)}`;
    case 'few':
      return t('You have nearly finished what I have at your level. This is the closest.');
    case 'faster':
      return `${went} ${t('Try {0}%.', per(p.rate))}`;
    case 'once-more':
      return `${went} ${t('One more day like that and you have learnt it.')}`;
    case 'same':
      return `${went} ${t('Once more at the same speed.')}`;
    case 'slower':
      return `${went} ${t('Try {0}%, and let the notes come.', per(p.rate))}`;
    case 'no-slower':
      return `${t('Slower would not help here.')} ${t(
        {
          high: 'It is the high notes: a few bars at a time.',
          keys: 'It is the key: a few bars at a time.',
          leaps: 'It is the leaps: a few bars at a time.',
        }[p.gap.hardest as string] ?? 'A few bars at a time.',
      )}`;
    case 'unfinished':
      return t('You have not played it to the end yet.');
    case 'back-to':
      return t('It has had a rest. Shall we pick it up again?');
    case 'since':
      return t('You learnt it on {0}. Shall we see how it is?', dated(l.learnt!, true));
    case 'welcome':
      return t('Good to hear you. Something you know, to begin with.');
    default:
      return `${stands(p)} ${toil(p)}`.trim();
  }
}
