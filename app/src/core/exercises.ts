import type { PieceCard, PieceInfo, PieceState } from './types';
import {
  artsOf,
  drill,
  fifths,
  isDrill,
  keyName,
  keysOf,
  KINDS,
  MODES,
  noteName,
  read,
  spansOf,
  type Art,
  type Drill,
  type Family,
  type Kind,
  type Mode,
  type Recipe,
  type Span,
} from './drills';
import { rungs } from './ladder';
import { study, studyIn } from './studies';
import { orderIn, workshop, type Order } from './workshop';
import { computed } from 'vue';
import { t, tone } from './i18n';
import { nameOf, parse } from './snippet';
import { teacher, type Stage } from './teachers';

/* What the exercises are called, and how they come into the app as one more piece. The music is in core/drills.ts. */

export const FAMILY_NAMES: Record<Family, string> = {
  sound: 'Sound',
  scales: 'Scales',
  arpeggios: 'Arpeggios',
  patterns: 'Patterns',
  tongue: 'Articulation',
};
export const KIND_NAMES: Record<Kind, string> = {
  long: 'Long notes',
  swell: 'Swelling notes',
  semitones: 'By semitones',
  octaves: 'Slurred octaves',
  scale: 'Scale',
  arpeggio: 'Straight',
  broken: 'Broken',
  thirds: 'Thirds',
  fourths: 'Fourths',
  sixths: 'Sixths',
  threes: 'In threes',
  fours: 'In fours',
  fives: 'In fives',
  turns: 'One figure, all the ways',
};
export const MODE_NAMES: Record<Mode, string> = {
  major: 'Major',
  minor: 'Natural minor',
  harmonic: 'Harmonic minor',
  melodic: 'Melodic minor',
  chromatic: 'Chromatic',
  pentatonic: 'Major pentatonic',
  minorpent: 'Minor pentatonic',
  blues: 'Blues',
  whole: 'Whole-tone',
  dom7: 'Dominant seventh',
  dim7: 'Diminished seventh',
};
export const SPAN_NAMES: Record<Span, string> = {
  5: 'Five notes',
  1: 'One octave',
  2: 'Two octaves',
  3: 'From end to end',
};
export const ART_NAMES: Record<Art, string> = {
  tongued: 'Tongued',
  legato: 'Slurred',
  slur2: 'Slurred in twos',
  three1: 'Three slurred, one tongued',
  one3: 'One tongued, three slurred',
  two2: 'Two slurred, two tongued',
  off: 'Slurred off the beat',
  staccato: 'Staccato',
  double: 'Double tongue',
  slur3: 'Slurred in threes',
  two1: 'Two slurred, one tongued',
  one2: 'One tongued, two slurred',
  all: 'Each way in turn',
};
export const TITLES: Record<Exclude<Kind, 'scale' | 'arpeggio' | 'broken'>, string> = {
    long: 'Long notes in {0}',
    swell: 'Swelling notes in {0}',
    semitones: 'By semitones down to {0}',
    octaves: 'Slurred octaves in {0}',
    thirds: 'Thirds in {0}',
    fourths: 'Fourths in {0}',
    sixths: 'Sixths in {0}',
    threes: 'Groups of three in {0}',
    fours: 'Groups of four in {0}',
    fives: 'Runs of five in {0}',
    turns: 'Articulation in {0}',
  },
  /** {0} is the note */ SCALES: Record<Exclude<Mode, 'dom7' | 'dim7'>, string> = {
    major: '{0} major scale',
    minor: '{0} natural minor scale',
    harmonic: '{0} harmonic minor scale',
    melodic: '{0} melodic minor scale',
    chromatic: 'Chromatic scale from {0}',
    pentatonic: '{0} major pentatonic',
    minorpent: '{0} minor pentatonic',
    blues: '{0} blues scale',
    whole: 'Whole-tone scale from {0}',
  },
  ABOUT: Record<Kind, string> = {
    long: 'Listen to how each note begins, how it stays and how it ends.',
    swell: 'Very soft, full, and very soft again, with the pitch still from beginning to end.',
    semitones: 'Leave each note, come back to it, and let nobody notice where the finger changed.',
    octaves: 'Lips and air make the octave: the fingers should hardly notice.',
    scale: 'All the notes of the same length and the same colour, also where the fingers are awkward.',
    arpeggio: 'Think of the next note before you leave this one: the leaps are made with the air.',
    broken: 'Each group begins one step further on, and all of them weigh the same.',
    thirds: 'The scale is still there, inside: hear it climb while the thirds go round it.',
    fourths: 'Leave the fingers near the keys: a fourth is only a small movement.',
    sixths: 'Two voices in a single line: a low one and a high one.',
    threes: 'Lean lightly on the first of every three, and let the other two follow.',
    fours: 'Even fingers: the last note of each group must not hurry to the next.',
    fives: 'Run to the long note, and rest on it.',
    turns: 'The fingers already know the way: give all your attention to the tongue.',
  };

/** Those that are made for the moment: {0}, their notes */
export const TOOL_NAMES: Record<Exclude<Order['tool'], 'figure'>, [title: string, about: string]> = {
    hold: ['Long notes: {0}', 'Listen to how each note begins, how it stays and how it ends.'],
    change: [
      'From one note to the other: {0}',
      'Slowly at first, and the notes must not notice the change. When it goes quicker, the fingers move just as little.',
    ],
    leap: [
      'Leaps: {0}',
      'Hear the next note inside before you leave this one, and join them without a bump.',
    ],
    tongue: [
      'The tongue: {0}',
      'The air goes on without stopping, and the tongue only touches it. All the notes begin alike.',
    ],
    tune: [
      'A new tune to be read: {0}',
      'Nobody has played it before. Look at it first: where it begins, where it leaps and where it ends. Then go slowly, and do not stop.',
    ],
    rhythms: [
      'A difficult passage, note by note: {0}',
      'The same notes in other rhythms: each one gives your fingers time to think in another place. At the end, all alike.',
    ],
  },
  HOW_NAMES: Record<string, string> = {
    short: 'Three beats each',
    long: 'Eight beats each',
    swell: 'Growing and fading',
    fade: 'Fading to nothing',
    legato: 'Slurred',
    tongued: 'Tongued',
    crotchets: 'In crotchets',
    quavers: 'In quavers',
    mixed: 'Crotchets and quavers',
    staccato: 'Staccato',
    triplets: 'In triplets',
    semiquavers: 'In semiquavers',
    all: 'In four rhythms',
    slow: 'Slowly, and then twice as fast',
  };

/** “A harmonic minor”, or the note it begins with if it has no key */
export const tonality = (r: Pick<Recipe, 'key' | 'mode'>) =>
  r.mode === 'harmonic' || r.mode === 'melodic'
    ? t(r.mode === 'harmonic' ? '{0} harmonic minor' : '{0} melodic minor', tone(noteName(r.key)))
    : t(keyName(r)) || tone(noteName(r.key));

function title(r: Recipe): string {
  if (r.kind === 'scale') return t(SCALES[r.mode as 'major'], tone(noteName(r.key)));
  if (r.kind === 'arpeggio' || r.kind === 'broken')
    return t(
      r.mode === 'dom7'
        ? 'Dominant seventh of {0}'
        : r.mode === 'dim7'
          ? 'Diminished seventh of {0}'
          : r.kind === 'broken'
            ? 'Broken arpeggio of {0}'
            : 'Arpeggio of {0}',
      tonality(r),
    );
  return t(TITLES[r.kind], tonality(r));
}
/** Sound exercises have a single way of being played: there is no need to say it */
export const words = (r: Recipe) => ({
  title: title(r),
  subtitle: [SPAN_NAMES[r.span], ...(artsOf(r.kind, r.mode).length > 1 ? [ART_NAMES[r.art]] : [])]
    .map((x) => t(x))
    .join(' · '),
  about: t(ABOUT[r.kind]),
});

const made = new Map<string, Drill>();
/** The way through the exercises that the teacher at hand has chosen */
export const way = computed(() => (teacher.value?.path ?? []).filter((s) => read(s.id)));
const steps = computed(() => new Map(way.value.map((s) => [s.id, s])));
const music = (id: string): Drill | null => {
  if (!made.has(id)) {
    const s = studyIn(id),
      o = s ? null : orderIn(id),
      r = s || o ? null : read(id);
    if (!s && !o && !r) return null;
    made.set(id, s ? study(s) : o ? workshop(o) : drill(r!));
  }
  return made.get(id)!;
};
/** Whether an id is that of an exercise: of a key, of the training, or made for the moment (core/workshop.ts) */
export const exists = (id: string) => !!(studyIn(id) || orderIn(id) || read(id));

const nameList = (l: string[]) => [...new Set(l.map((n) => tone(nameOf(parse(n)))))].join(' ');
/** What an exercise made for the moment is called, and what to look at in it */
function order(o: Order): Pick<PieceInfo, 'title' | 'subtitle' | 'about'> {
  const l = nameList(o.notes),
    how = HOW_NAMES[o.how];
  if (o.tool === 'figure')
    return {
      title: t(rungs('rhythm')[+o.how - 1].title),
      subtitle: t('With the notes {0}', l),
      about: t(
        'A rhythm that you know from the class of theory, with the notes that you play. Count a bar aloud before you go in.',
      ),
    };
  return {
    title: t(TOOL_NAMES[o.tool][0], l),
    subtitle: how ? t(how) : t('To be read at sight'),
    about: t(TOOL_NAMES[o.tool][1]),
  };
}
/** An exercise as one more piece, in the language in use. The ones in the path have a name and a purpose of their own. */
export function drillInfo(id: string): PieceInfo | null {
  const m = music(id),
    of = studyIn(id),
    r = m && read(id);
  const o = orderIn(id);
  if (m && o) return { ...m.info, ...order(o) };
  // What was learnt in the class of theory, to be played
  if (m && of)
    return {
      ...m.info,
      title: t(rungs(of.ladder)[of.rung - 1].title),
      subtitle: t(of.ladder === 'rhythm' ? 'Study of rhythm' : 'Study of reading'),
      about: t(
        of.ladder === 'rhythm'
          ? 'The figures that you have learnt, now with your instrument. Count aloud a bar before you go in.'
          : 'The notes that you have learnt to read, now with your instrument. Look ahead, and do not stop.',
      ),
    };
  if (!r) return null;
  const w = words(r),
    s = steps.value.get(id);
  return {
    ...m.info,
    ...w,
    ...(s && { title: s.title, subtitle: `${w.title} · ${w.subtitle}`, about: s.purpose }),
  };
}
export const drillCard = (id: string | null): PieceCard | null => (id && isDrill(id) ? drillInfo(id) : null);
export const drillScore = (id: string) => new TextEncoder().encode(music(id)!.xml).buffer as ArrayBuffer;

/** Where one is in the path: what is easier than one's level is taken as known. null: there is no path. */
export const nextStep = (
  states: Record<string, PieceState | undefined>,
  level: number,
  path: Stage[] = way.value,
): string | null => {
  const left = path.filter((s) => !states[s.id]?.completed);
  return (left.find((s) => s.level >= level) ?? left[0] ?? path[0])?.id ?? null;
};
/** The one that comes after this in the path and has not been finished */
export const following = (
  id: string,
  states: Record<string, PieceState | undefined>,
  path: Stage[] = way.value,
) => {
  const i = path.findIndex((s) => s.id === id);
  return i < 0 ? null : drillCard(path.slice(i + 1).find((s) => !states[s.id]?.completed)?.id ?? null);
};

/* ── The bench ───────────────────────────────────────── */
const PC: Record<string, number> = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 },
  sounds = (key: string) => (PC[key[0]] + (key[1] === 's' ? 1 : key[1] === 'b' ? 11 : 0)) % 12;
/** The nearest recipe that exists: after changing one thing, the rest stays as far as it can */
export function fit(r: Recipe): Recipe {
  const modes = KINDS[r.kind].modes as Mode[],
    minor = (m: Mode) => !!(MODES[m] as { minor?: boolean }).minor,
    mode = modes.includes(r.mode) ? r.mode : (modes.find((m) => minor(m) === minor(r.mode)) ?? modes[0]),
    keys = keysOf(mode),
    spans = spansOf(r.kind, mode),
    arts = artsOf(r.kind, mode);
  return {
    kind: r.kind,
    mode,
    key: keys.includes(r.key) ? r.key : keys.find((k) => sounds(k) === sounds(r.key))!,
    span: spans.includes(r.span) ? r.span : spans.includes('1') ? '1' : spans[0],
    art: arts.includes(r.art) ? r.art : arts[0],
  };
}

/** Seconds spent in each key (“A minor”), with pieces and with exercises */
export function keyTime(
  states: Record<string, PieceState | undefined>,
  cards: PieceCard[],
): Record<string, number> {
  const of = new Map(cards.map((c) => [c.id, c.keyName])),
    sum: Record<string, number> = {};
  for (const s of Object.values(states)) {
    if (!s?.seconds) continue;
    const r = read(s.piece),
      k = r ? keyName(r) : of.get(s.piece);
    if (k) sum[k] = (sum[k] ?? 0) + s.seconds;
  }
  return sum;
}
/** A key that has hardly been played, among those that go with the level: from the easiest to the hardest, and never the one at hand */
export function sleepy(time: Record<string, number>, mode: Mode, level: number, now = ''): string {
  const minor = (MODES[mode] as { minor?: boolean }).minor,
    signs = (k: string) => Math.abs(fifths(k, minor)),
    most = [1, 1, 2, 4, 5, 6][level] ?? 6,
    spent = (k: string) => Math.floor((time[keyName({ key: k, mode })] ?? 0) / 60);
  return keysOf(mode)
    .filter((k) => k !== now && signs(k) <= most)
    .sort((a, b) => spent(a) - spent(b) || signs(a) - signs(b))[0];
}

/** What the drone holds: the tonic, and its fifth when the scale has one */
export const ground = (id: string): { tonic: number; fifth: boolean } => {
  const r = read(id);
  if (!r) return { tonic: 55, fifth: true };
  return { tonic: 48 + sounds(r.key), fifth: r.mode !== 'whole' };
};
