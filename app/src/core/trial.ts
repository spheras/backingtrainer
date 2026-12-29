import { markIn } from './audition';
import type { Dice } from './echo';
import type { Session } from './types';

/**
 * The exam of playing: what closes a year. The teacher writes its parts (scales, a study, a work, something at sight), with what may come in each
 * and what each is worth; the app draws the lots, listens and adds up. It is taken in any order and on as many days as one needs, because what
 * tells how one plays is not an afternoon. Pure. See docs/design/exams.md.
 */
export interface TrialPart {
  title: string;
  /** what is looked at in it */ says: string;
  /** what may come: pieces and exercises, those made on the day too */ of: string[];
  /** how many of them are drawn: one, if it does not say */ draw?: number;
  /** out of the hundred */ marks: number;
  /** at sight: only the first time counts */ once?: boolean;
}
/** One that has been begun: what was drawn for each part, and since when it counts */
export interface Trial {
  unit: string;
  at: number;
  picks: string[][];
  /** its marks are written down already */ closed?: boolean;
}
export const TO_PASS = 60;
/** A slip is not a failure: of the first times, the best one */
const TRIES = 3;

/** `ready`: the exercise with the notes of the day, or null if it cannot be made */
export const drawn = (
  parts: TrialPart[],
  ready: (id: string) => string | null,
  dice: Dice = Math.random,
): string[][] =>
  parts.map(({ of, draw = 1 }) => {
    const bag = of.flatMap((id) => ready(id) ?? []),
      out: string[] = [];
    while (out.length < draw && bag.length)
      out.push(bag.splice(Math.min(bag.length - 1, Math.floor(dice() * bag.length)), 1)[0]);
    return out;
  });

/** How it went, for whom nobody was listening to, or in something too short to be marked */
const SAID = { clean: 1, some: 0.7, lost: 0.35 };
/** From 0 to 1, or null if it has not been played yet */
export function gained(piece: string, since: number, sessions: Session[], once?: boolean): number | null {
  const l = sessions
    .filter((s) => s.piece === piece && s.at >= since && s.completed && !s.solo && !s.skip && !s.unsure)
    .slice(0, once ? 1 : TRIES)
    .flatMap((s) => {
      const m = markIn(s);
      return m ? m.mark / 10 : s.rating ? SAID[s.rating] : [];
    });
  return l.length ? Math.max(...l) : null;
}
export interface Score {
  /** of each part, and of each thing in it, or null if it is still to be played */ parts: {
    got: number | null;
    each: (number | null)[];
  }[];
  /** out of a hundred, with what there is */ total: number;
  whole: boolean;
}
export function scored(parts: TrialPart[], t: Trial, sessions: Session[]): Score {
  const l = parts.map((p, i) => {
    const each = (t.picks[i] ?? []).map((id) => gained(id, t.at, sessions, p.once)),
      whole = each.every((x) => x !== null);
    return {
      each,
      // A part of which nothing can be played here takes nothing from anybody
      got: !whole
        ? null
        : each.length
          ? Math.round((p.marks * each.reduce<number>((a, x) => a + x!, 0)) / each.length)
          : p.marks,
    };
  });
  return {
    parts: l,
    total: l.reduce((a, x) => a + (x.got ?? 0), 0),
    whole: l.every((x) => x.got !== null),
  };
}
