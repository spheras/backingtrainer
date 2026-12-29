import { plural, t, tone } from '../i18n';
import { LETTERS, parse, spell, type Name, type Snippet } from '../snippet';
import type { Grade, Luck } from './question';

/** Notes and keys, as the questions need them */
export const of = (n: string) => parse(n),
  row = (x: Name) => x.octave * 7 + x.step,
  at = (r: number, alter = 0): Name => ({ step: ((r % 7) + 7) % 7, octave: Math.floor(r / 7), alter }),
  SIGN: Record<string, string> = { '-1': '♭', 0: '', 1: '♯' };
/** “Fa♯”, or “Fa double sharp” */
export const say = (x: Name) =>
  Math.abs(x.alter) === 2
    ? t(x.alter > 0 ? '{0} double sharp' : '{0} double flat', tone(LETTERS[x.step]))
    : tone(LETTERS[x.step] + SIGN[x.alter]);
export const only = (x: Name | Name[], more: Partial<Snippet> = {}): Snippet => ({
  bars: [[{ n: Array.isArray(x) ? x.map(spell) : spell(x), d: 4 }]],
  end: 'plain',
  ...more,
});
/** The lowest and the highest note that are asked for in each grade, by their place on the staff */
const REACH: [string, string][] = [
  ['E4', 'F5'],
  ['E4', 'F5'],
  ['C4', 'A5'],
  ['C4', 'C6'],
  ['B3', 'E6'],
  ['B3', 'B6'],
];
export const reach = (g: Grade, r?: Luck) => (r?.span ?? REACH[g]).map((n) => row(of(n))) as [number, number];
export const KEYS = [0, 1, 2, 3, 5, 6],
  MAJORS = ['C♭', 'G♭', 'D♭', 'A♭', 'E♭', 'B♭', 'F', 'C', 'G', 'D', 'A', 'E', 'B', 'F♯', 'C♯'],
  MINORS = ['A♭', 'E♭', 'B♭', 'F', 'C', 'G', 'D', 'A', 'E', 'B', 'F♯', 'C♯', 'G♯', 'D♯', 'A♯'],
  major = (f: number) => t(`${MAJORS[f + 7]} major`),
  minor = (f: number) => t(`${MINORS[f + 7]} minor`);
export const altered = (f: number) =>
  [...(f > 0 ? 'FCGDAEB' : 'BEADGCF')].slice(0, Math.abs(f)).map((l) => tone(l + (f > 0 ? '♯' : '♭')));
export const signs = (f: number) =>
  f ? plural(Math.abs(f), f > 0 ? 'sharp' : 'flat', f > 0 ? 'sharps' : 'flats') : t('No sharps or flats');
