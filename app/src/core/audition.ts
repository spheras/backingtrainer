import { lang } from './i18n';
import type { Hearing, Session, Take } from './types';

/**
 * The mark of a work that is played: what the microphone heard of it from the first bar to the last, without the guide. The ear says when it is not
 * sure (audio/judge.ts), and what is not sure does not count against anybody. With too much of that there is no mark at all: a bad microphone is
 * not a bad exam. Pure. See docs/design/exams.md.
 */
export interface Mark {
  /** out of 10, with a decimal */ mark: number;
  /** out of 10 each: the right notes, and the ones in their moment */ notes: number;
  time: number | null;
  /** that of the performance: 1 is as it is written */ rate: number;
}
/** Below this speed it is still practice */
export const SLOWEST = 0.8;
export const PASSED = 5,
  TOP = 9;
const /** Share of the notes that may be in doubt */ DOUBT = 0.35,
  /** and how many have to be sure */ LEAST = 12,
  /** what the notes weigh, and the rest is the time */ NOTES = 0.7,
  /** taken off for playing at the slowest speed */ SLOW = 1;
const clamp = (x: number) => Math.max(0, Math.min(1, x)),
  one = (x: number) => Math.round(x * 10) / 10;
/** Half of the notes right is a zero and not a five: that is what comes out by chance, or by leaving the hard ones */
export function markOf(h: Hearing | undefined, rate: number): Mark | null {
  if (!h || rate < SLOWEST - 1e-6) return null;
  const sure = h.ok + h.wrong + h.missing;
  if (sure < LEAST || h.doubt > DOUBT * (sure + h.doubt)) return null;
  const notes = 10 * clamp((h.ok / sure - 0.5) / 0.5),
    beat = h.by?.rhythm,
    // Few notes can be told for their moment in some pieces: then only the notes count
    time = beat && beat[1] >= LEAST ? 10 * clamp((beat[0] / beat[1] - 0.4) / 0.6) : null,
    off = SLOW * clamp((1 - rate) / (1 - SLOWEST)),
    mark = (time === null ? notes : NOTES * notes + (1 - NOTES) * time) - off;
  return { mark: one(Math.max(0, mark)), notes: one(notes), time: time === null ? null : one(time), rate };
}
/** The one of a session: the last time through that was whole and was heard. `solo` is the guide: with it, somebody else is playing. */
export const markIn = (s: Pick<Session, 'takes' | 'solo' | 'completed' | 'skip'>): Mark | null => {
  if (!s.completed || s.solo || s.skip) return null;
  const t: Take | undefined = s.takes?.findLast((x) => x.whole && x.heard);
  return t ? markOf(t.heard, t.rate) : null;
};
export interface Played extends Mark {
  piece: string;
  title: string;
  at: number;
}
/** The best mark of each work, the last ones first. They come from the sessions: nothing else has to be kept. */
export function best(sessions: Session[], is: (piece: string) => boolean = () => true): Played[] {
  const m = new Map<string, Played>();
  for (const s of sessions) {
    if (!is(s.piece)) continue;
    const x = markIn(s),
      old = m.get(s.piece);
    if (x && (!old || x.mark > old.mark)) m.set(s.piece, { ...x, piece: s.piece, title: s.title, at: s.at });
  }
  return [...m.values()].sort((a, b) => b.at - a.at);
}
/** “7.5”, and “10” without a decimal */
export const figure = (mark: number) => mark.toLocaleString(lang.value, { maximumFractionDigits: 1 });
/** With `t` */
export const said = (mark: number) =>
  mark >= 9.95
    ? 'Perfect'
    : mark >= TOP
      ? 'Outstanding'
      : mark >= 7
        ? 'Very good'
        : mark >= PASSED
          ? 'Pass'
          : 'Not yet';
