import type { PieceCard } from './types';

/** An instrument comes with its teacher (docs/design/teachers.md), and for now there is one, for the flute. What depends on it goes through here. `transpose`: semitones between what sounds and what is written for it. `low` and `high`: what a student reaches
 *  without trouble, as it sounds (the recorder, as it is written: it sounds an octave higher). */
export const INSTRUMENTS = [
  { name: 'Flute', transpose: 0, low: 60, high: 93 },
  { name: 'Recorder', transpose: 0, low: 60, high: 84 },
  { name: 'Violin', transpose: 0, low: 55, high: 88 },
  { name: 'Oboe', transpose: 0, low: 58, high: 86 },
  { name: 'Clarinet', transpose: 2, low: 50, high: 85 },
  { name: 'Trumpet', transpose: 2, low: 54, high: 80 },
  { name: 'Alto sax', transpose: 9, low: 49, high: 80 },
  { name: 'Tenor sax', transpose: 14, low: 44, high: 76 },
] as const;
/** The one of the teacher there is */
export const OURS = INSTRUMENTS[0];
/** What each profile keeps of it */
export const PLAYS = { instrument: OURS.name as string, transpose: OURS.transpose as number };
export const fits = (p: Pick<PieceCard, 'range'>, i: { low: number; high: number } = OURS) =>
  p.range[0] >= i.low && p.range[1] <= i.high;
