import { FLUTE, instrument } from './teachers';
import type { PieceCard, PieceInfo } from './types';

/** What each profile keeps of the instrument of its teacher */
export const plays = (i: { name: string; transpose?: number } = FLUTE) => ({
  instrument: i.name,
  transpose: i.transpose ?? 0,
});
type Reach = { low: number; high: number };
/**
 * In which octave the instrument at hand, or another, reaches all the notes of a piece: 0, where it is written; 12, an octave above… null, in none.
 * A tune of the catalogue is for a recorder the same page, which sounds an octave higher.
 */
export const lift = (p: Pick<PieceCard, 'range'>, i: Reach = instrument.value): number | null =>
  [0, 12, -12, 24, -24].find((k) => p.range[0] + k >= i.low && p.range[1] + k <= i.high) ?? null;
/** Whether it reaches them without trouble */
export const fits = (p: Pick<PieceCard, 'range'>, i?: Reach): boolean => lift(p, i) !== null;
/** A piece in the octave of the instrument at hand: from here on, notes are the ones that will sound */
export function lifted(x: PieceInfo): PieceInfo {
  const up = lift(x) ?? 0;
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
