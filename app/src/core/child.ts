import type { Unit } from './teachers';

/** The class of a child, without anything of the page: a few things, one at a time, and none of them is judged (docs/design/children.md) */
export type Thing =
  | { is: 'lesson'; id: string }
  | { is: 'song'; piece: string }
  /** one of before */
  | { is: 'friend'; piece: string }
  | { is: 'quiz' }
  | { is: 'game'; piece: string };
export interface Plan {
  day: number;
  /** when it was made: what was played before does not count */ at: number;
  things: Thing[];
  /** those that say themselves that they are over, and the ones passed over, by their place */ did: number[];
  /** the prize, once it is over */ sticker?: string;
}
export interface Facts {
  /** the lessons left in the unit, in order, and how many notes each teaches */ lessons: {
    id: string;
    notes: number;
  }[];
  /** the songs of the unit that can be opened, in order */ songs: string[];
  /** the ones played before, the one left alone the longest first */ old: string[];
  stars: (piece: string) => number;
  /** notes whose position is known */ notes: number;
  /** the songs that can fall as rain */ rains: (piece: string) => boolean;
  /** classes there have been */ classes: number;
}
/** Lessons in a class, at most, before the first notes are known; afterwards, one. Each one lasts some five minutes, and ends with music. */
const FIRST = 2,
  ENOUGH = 3;
/** What there is to do: something new, a song with it, something known, and a game. A song waits until its notes have been taught. */
export function plot(f: Facts): Thing[] {
  const next = f.lessons.findIndex((l) => l.notes),
    n = next < 0 ? Math.min(f.notes ? 1 : FIRST, f.lessons.length) : Math.min(FIRST, next + 1),
    ready = !f.lessons.slice(n).some((l) => l.notes),
    out: Thing[] = f.lessons.slice(0, n).map(({ id }) => ({ is: 'lesson', id })),
    song = ready ? [...f.songs].sort((a, b) => f.stars(a) - f.stars(b))[0] : undefined,
    notes = f.lessons.slice(0, n).reduce((a, l) => a + l.notes, f.notes),
    friend = f.old.find((p) => p !== song);
  if (song) out.push({ is: 'song', piece: song });
  if (notes >= ENOUGH && (f.classes % 2 || !friend)) out.push({ is: 'quiz' });
  else if (friend) out.push({ is: 'friend', piece: friend });
  const rain = [song, ...f.songs, friend].find((p) => p && f.rains(p));
  if (rain) out.push({ is: 'game', piece: rain });
  return out;
}
/** Songs that close a unit, once its lessons have been done: a few of them played to the end, however they came out */
export const SONGS = 3;
export const grown = (
  u: Unit,
  left: number,
  there: (id: string) => boolean,
  stars: (id: string) => number,
) => {
  const l = u.works.filter(there);
  return !left && l.filter((id) => stars(id) > 0).length >= Math.min(SONGS, l.length);
};
/** Stickers: one that is not in the album yet, while there are any */
export const prize = (all: string[], mine: string[], dice: () => number = Math.random) => {
  const l = all.filter((x) => !mine.includes(x)),
    from = l.length ? l : all;
  return from[Math.floor(dice() * from.length)];
};
