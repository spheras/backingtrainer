import { computed } from 'vue';
import { shelves } from './libraries';
import { FLUTE, instrument, teacherId, teachers } from './teachers';
import type { PieceCard, PieceInfo } from './types';

/** What each profile keeps of the instrument of its teacher */
export const plays = (i: { name: string; transpose?: number } = FLUTE) => ({
  instrument: i.name,
  transpose: i.transpose ?? 0,
});
type Reach = { low: number; high: number };
type Part = 1 | 2;
type Span = Pick<PieceCard, 'range' | 'voices'>;
/** From where to where goes what is played of it */
export const span = (p: Span, part: Part = 1) => p.voices?.[part - 1] ?? p.range;
/**
 * In which octave the instrument at hand, or another, reaches all the notes of a piece: 0, where it is written; 12, an octave above… null, in none.
 * A tune of the catalogue is for a recorder the same page, which sounds an octave higher.
 */
export const lift = (p: Span, i: Reach = instrument.value, part: Part = 1): number | null => {
  const [a, b] = span(p, part);
  return [0, 12, -12, 24, -24].find((k) => a + k >= i.low && b + k <= i.high) ?? null;
};
/** The octave to show it in if it is opened all the same: the one that leaves the least out. As it is written would not do for whoever reads it an
 *  octave away from what sounds: the whole page went below the staff for a recorder, for two notes that were too high. */
export const nearest = (p: Span, i: Reach = instrument.value, part: Part = 1): number => {
  const [a, b] = span(p, part),
    out = (k: number) => Math.max(0, i.low - a - k) + Math.max(0, b + k - i.high);
  return [0, 12, -12, 24, -24].reduce((m, k) => (out(k) < out(m) ? k : m));
};
/** How many semitones a piece is from its original for the instrument at hand: what is read, and what sounds */
export const moved = (p: Span, part: Part = 1) => {
  const sound = nearest(p, undefined, part);
  return { page: sound + (instrument.value.transpose ?? 0), sound };
};
/** Whether it reaches them without trouble */
export const fits = (p: Span, i?: Reach, part?: Part): boolean => lift(p, i, part) !== null;
/** Over the highest note that is reached without trouble there are still some, hard ones; under the lowest there is nothing */
const MORE = 3;
/** Whether it can be played at all: of a work, some of it; of a duet, one of its voices */
export const possible = (p: Span & { moves?: PieceCard[] }, i: Reach = instrument.value): boolean => {
  const hard = { low: i.low, high: i.high + MORE };
  return p.moves ? p.moves.some((m) => possible(m, i)) : fits(p, hard) || (!!p.voices && fits(p, hard, 2));
};
/** What the library of the teacher at hand takes from others: it only names them, and nothing is twice */
const also = computed(() => new Set(shelves.value[teacherId.value]?.also));
/** Whether a work that lives in another library is also for this instrument. A work is named whole, or one of its movements. */
export const shared = (id: string) => also.value.has(id) || also.value.has(id.replace(/-\d+$/, ''));
/** Whose piece it is, if it was made for another instrument. Those of the app are for everybody, and so are the ones of whoever does not teach. */
export const foreign = (p: Pick<PieceCard, 'library' | 'id'>) =>
  shared(p.id)
    ? undefined
    : teachers.value.find((x) => x.id === p.library && x.instrument.id !== instrument.value.id);
/** A piece in the octave of the instrument at hand: from here on, notes are the ones that will sound. A duet goes where the voice that is played
 *  needs it, and the other one with it, however low it is: nobody has to play that one. */
export function lifted(x: PieceInfo, part: Part = 1): PieceInfo {
  const own = x.second && (part === 2 ? x.second : x.solo).map((n) => n[2]),
    up = nearest(own?.length ? { range: [Math.min(...own), Math.max(...own)] } : { range: x.range });
  if (!up) return x;
  const all = (l: [q: number, d: number, midi: number, v?: number][]) =>
    l.map(([q, d, midi, ...v]): [number, number, number, number?] => [q, d, midi + up, ...v]);
  return {
    ...x,
    up,
    range: [x.range[0] + up, x.range[1] + up],
    solo: all(x.solo),
    ...(x.second && { second: all(x.second) }),
    ...(x.played && { played: x.played.map(all) as PieceInfo['played'] }),
  };
}

const STEPS = ['P1', 'm2', 'M2', 'm3', 'M3', 'P4', 'A4', 'P5', 'm6', 'M6', 'm7', 'M7'];
/** So many semitones, as an interval that Verovio understands: 14 is M9, and -3, -m3 */
export function interval(semis: number): string {
  if (!semis) return '';
  const n = Math.abs(semis),
    s = STEPS[n % 12];
  return (semis < 0 ? '-' : '') + s[0] + (Number(s[1]) + 7 * Math.floor(n / 12));
}
