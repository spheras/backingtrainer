import { FLUTE, instrument } from './teachers';
import type { PieceCard } from './types';

/** What each profile keeps of the instrument of its teacher */
export const plays = (i: { name: string; transpose?: number } = FLUTE) => ({
  instrument: i.name,
  transpose: i.transpose ?? 0,
});
/** Whether the instrument at hand, or another, reaches all the notes of a piece without trouble */
export const fits = (
  p: Pick<PieceCard, 'range'>,
  i: { low: number; high: number } = instrument.value,
): boolean => p.range[0] >= i.low && p.range[1] <= i.high;
