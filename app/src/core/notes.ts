import { computed } from 'vue';
import { NOTES } from '../audio/pitch';
import { t, tone } from './i18n';
import { level } from './coach';
import { placed } from './lesson';
import { saveTutor, tutorPrefs } from './state';
import { called, instrument, teacher, type Lesson, type Position, type Unit } from './teachers';

/**
 * The instrument itself: how it is held, how each note is made, and which ones are already known. The lessons, the drawing and the positions
 * come with the teacher (docs/make-a-teacher.md); here is only what one has learnt. See docs/design/notes.md.
 */
export const lessons = computed(() => teacher.value?.lessons ?? []);
/** Where one began the course, and what was passed by hand */
export const log = computed(() => {
  const c = teacher.value?.course ?? [];
  return tutorPrefs.value.course ?? { from: c.length ? placed(c, level.value) : '', known: [] };
});
const done = computed(() => new Set(tutorPrefs.value.lessons));
/** In the order of the course; those that no unit asks for go at the end */
export const ordered = computed(() => {
  const l = (teacher.value?.course ?? []).flatMap((u) => u.lessons ?? []);
  return [...lessons.value].sort((a, b) => place(l, a.id) - place(l, b.id));
});
const place = (l: string[], id: string) => (l.includes(id) ? l.indexOf(id) : l.length);
/** Done, or from before the unit where the course began */
export function learnt(l: Lesson): boolean {
  if (done.value.has(l.id)) return true;
  const c = teacher.value?.course ?? [],
    of = c.findIndex((u) => u.lessons?.includes(l.id));
  return of >= 0 && (of < c.findIndex((u) => u.id === log.value.from) || log.value.known.includes(c[of].id));
}
/** The ones of a unit that are left, in order; and the first */
export const leftIn = (u: Unit) =>
  (u.lessons ?? []).flatMap((id) => lessons.value.find((l) => l.id === id) ?? []).filter((l) => !learnt(l));
export const lessonOf = (u: Unit): Lesson | undefined => leftIn(u)[0];
export const finish = (id: string) =>
  done.value.has(id) ? undefined : saveTutor({ lessons: [...(tutorPrefs.value.lessons ?? []), id] });

/* ── The notes ───────────────────────────────────────── */
export const kinds = computed(() => instrument.value.kinds ?? []);
export const kind = computed(
  () => (kinds.value.find((k) => k.name === tutorPrefs.value.kind) ?? kinds.value[0])?.name,
);
export const setKind = (name: string) => saveTutor({ kind: name });
/** Those of a note in the instrument one has, the usual one first */
export const positionsOf = (midi: number): Position[] =>
  (instrument.value.positions ?? []).filter(
    (p) => p.notes.includes(midi) && (!p.kind || p.kind === kind.value),
  );
/** All the notes of which the position is known, from low to high */
export const range = computed(() =>
  [...new Set((instrument.value.positions ?? []).flatMap((p) => p.notes))].sort((a, b) => a - b),
);
export const known = computed(
  () => new Set(lessons.value.flatMap((l) => (l.notes && learnt(l) ? l.notes : []))),
);
/** Where a note is taught */
export const taughtIn = (midi: number) => ordered.value.find((l) => l.notes?.includes(midi));

const FINGERS = {
  thumb: 'thumb',
  index: 'index finger',
  middle: 'middle finger',
  ring: 'ring finger',
  little: 'little finger',
};
/** In words, for each hand: “thumb, index finger”. With more than one place for a finger, the name of the key is said too. */
export function told(p: Position): { hand: 'left' | 'right'; says: string }[] {
  const parts = instrument.value.board?.parts ?? [];
  return (['left', 'right'] as const).flatMap((hand) => {
    const l = parts.filter((x) => x.hand === hand && (p.press.includes(x.id) || p.half?.includes(x.id)));
    if (!l.length) return [];
    return {
      hand,
      says: l
        .map((x) => {
          const f = x.finger ? t(FINGERS[x.finger]) : '',
            half = p.half?.includes(x.id) ? ` (${t('half covered')})` : '';
          return `${f}${x.says ? `${f && ' '}(${x.says})` : ''}${half}`;
        })
        .join(', '),
    };
  });
}
/** One key or hole, said by the finger it belongs to: “right index finger”; on a keyboard, by its note */
export function finger(id: string): string {
  const x = instrument.value.board?.parts.find((z) => z.id === id);
  if (!x) return id;
  if (!x.finger) {
    const n = instrument.value.positions?.find((p) => p.press.length === 1 && p.press[0] === id)?.notes[0];
    return x.says ?? (n === undefined ? id : pitch(n));
  }
  const f = t(FINGERS[x.finger]);
  return (
    (x.hand === 'left' ? t('left {0}', f) : x.hand ? t('right {0}', f) : f) + (x.says ? ` (${x.says})` : '')
  );
}
const pitch = (midi: number) => {
  const m = midi + (instrument.value.transpose ?? 0);
  return `${tone(NOTES[m % 12])}${Math.floor(m / 12) - 1}`;
};
export const nameOf = (p: Position) => (p.name ? called(p.name) : '');
