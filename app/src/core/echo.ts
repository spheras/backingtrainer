import type { Sung } from '../audio/voice';

/**
 * Playing by ear with the teacher: they play a little tune, and one gives it back (`echo`), or answers it with another one (`answer`). Here is
 * what is played and how what is heard is followed; the page is ui/ByEar.vue. See docs/design/by-ear.md.
 */
export type Game = 'echo' | 'answer';
/** The notes of a turn, as they sound; `home`, the one where a tune rests */
export interface Pool {
  home: number;
  notes: number[];
}
export type Dice = () => number;

const MAJOR = [0, 2, 4, 5, 7, 9, 11],
  /** More notes than these at once are too many to look for one by ear */ WIDE = 5;
const by = (a: number, b: number) => a - b,
  pick = <T>(l: T[], dice: Dice) => l[Math.min(l.length - 1, Math.floor(dice() * l.length))];

/** Every hand of neighbouring notes that is known and has a home in it: G A B, or C D E F G */
export function pools(known: Iterable<number>): Pool[] {
  const all = [...new Set(known)].sort(by),
    found: Pool[] = [];
  for (const home of all) {
    const key = all.filter((n) => MAJOR.includes((((n - home) % 12) + 12) % 12)),
      at = key.indexOf(home);
    let lo = at,
      hi = at;
    while (hi - lo + 1 < WIDE && key[hi + 1] - key[hi] <= 2) hi++;
    while (hi - lo + 1 < WIDE && key[lo] - key[lo - 1] <= 2) lo--;
    if (hi - lo > 1) found.push({ home, notes: key.slice(lo, hi + 1) });
  }
  return found;
}
/** Those of a turn. With hardly any note known, the ones there are. */
export function pool(known: number[], dice: Dice = Math.random): Pool {
  const l = pools(known),
    most = Math.max(...l.map((p) => p.notes.length)),
    all = [...new Set(known)].sort(by);
  return l.length
    ? pick(
        l.filter((p) => p.notes.length >= Math.min(most, 4)),
        dice,
      )
    : { home: all[0], notes: all.slice(0, WIDE) };
}

/** Rhythms in bars of four beats, by how many notes they have. They all end in a note with room to breathe. */
const RHYTHMS: Record<number, number[][]> = {
  2: [[2, 2]],
  3: [
    [1, 1, 2],
    [2, 1, 1],
  ],
  4: [
    [1, 0.5, 0.5, 2],
    [0.5, 0.5, 1, 2],
    [1.5, 0.5, 1, 1],
  ],
  5: [
    [0.5, 0.5, 0.5, 0.5, 2],
    [1, 1, 0.5, 0.5, 1],
    [0.5, 0.5, 1, 1, 1],
  ],
  6: [
    [1, 1, 1, 1, 2, 2],
    [1, 0.5, 0.5, 2, 2, 2],
  ],
  7: [
    [1, 1, 2, 1, 1, 1, 1],
    [1, 0.5, 0.5, 1, 1, 2, 2],
  ],
  8: [
    [1, 0.5, 0.5, 1, 1, 1, 1, 2],
    [0.5, 0.5, 1, 0.5, 0.5, 1, 2, 2],
  ],
};
export const SHORTEST = 2,
  LONGEST = 8;
/** Beats in a minute: a calm walk */
export const PACE = 84;

/** A little tune with those notes: mostly by step, as they are sung. An echo rests at home; a question stays in the air, waiting for its answer. */
export function phrase({ home, notes }: Pool, long: number, open = false, dice: Dice = Math.random): Sung[] {
  const n = Math.max(SHORTEST, Math.min(LONGEST, long)),
    r = pick(RHYTHMS[n], dice),
    end = notes.indexOf(home),
    away = notes.flatMap((x, i) => ([2, 7, 11].includes((((x - home) % 12) + 12) % 12) ? i : [])),
    others = notes.flatMap((_, i) => (i === end ? [] : i));
  let best: number[] = [];
  // Drawn until it comes to rest where it should without a jump, and is not all on one note
  for (let t = 0; t < 80; t++) {
    const l = [pick([end, pick([...notes.keys()], dice)], dice)];
    while (l.length < n) {
      const at = l[l.length - 1],
        d = dice(),
        step = d < 0.15 && l[l.length - 2] !== at ? 0 : d < 0.75 ? 1 : 2,
        to = at + (dice() < 0.5 ? step : -step);
      l.push(notes[to] === undefined ? (notes[2 * at - to] === undefined ? at : 2 * at - to) : to);
    }
    if (!t) best = l;
    const last = l[n - 1],
      right = open ? (away.length ? away : others).includes(last) : last === end || n < 4;
    if ((right || others.length === 0) && (notes.length < 2 || new Set(l).size > 1)) {
      best = l;
      break;
    }
  }
  let q = 0;
  return best.map((i, k) => {
    const x: Sung = [q, r[k], notes[i]];
    q += r[k];
    return x;
  });
}

/** How long a note has to hold still to be one, in ms; for how long the same one has to go on, or be cut, to count twice */
const NOTE = 110,
  AGAIN = 330,
  CUT = 45;
/** Follows what is played, moment by moment, and tells each note once it is clear: with its height, when it began and whether it is the one of before, held */
export class Notes {
  private midi: number | null = null;
  private since = 0;
  private quiet = 0;
  private told = false;
  /** the note that sounds now */ get now() {
    return this.told ? this.midi : null;
  }
  constructor(private tell: (midi: number, at: number, held: boolean) => void) {}
  /** `at` in ms */
  hear(midi: number | null, at: number, dt: number) {
    if (midi === null) {
      if ((this.quiet += dt) >= CUT) this.midi = null;
      if (this.quiet >= CUT) this.told = false;
      return;
    }
    this.quiet = 0;
    if (midi !== this.midi) {
      this.midi = midi;
      this.since = at;
      this.told = false;
    } else if (!this.told && at - this.since >= NOTE) {
      this.told = true;
      this.tell(midi, this.since, false);
    } else if (this.told && at - this.since >= AGAIN) {
      this.since = at;
      this.tell(midi, at, true);
    }
  }
}

const tone = (m: number) => m % 12;
/**
 * The echo that comes back. Notes count in any octave, because it may also be sung. Looking for one is part of it and nothing is lost: only
 * whether it came at once is kept, for the next one to be longer.
 */
export class Echo {
  at = 0;
  /** notes that were not there */ strays = 0;
  /** how far it is from what was heard, in semitones: under 0, it is lower */ off = 0;
  constructor(
    readonly want: number[],
    /** in its octave: where jumping to it is what is learnt */ readonly exact = false,
  ) {}
  get done() {
    return this.at >= this.want.length;
  }
  hear(midi: number, held: boolean) {
    const w = this.want[this.at],
      before = this.want[this.at - 1];
    if (this.done) return;
    if (tone(midi) === tone(w) && (!this.exact || midi === w) && (!held || w === before || !this.at)) {
      this.at++;
      this.off = 0;
    } else if (!held && (before === undefined || tone(midi) !== tone(before))) {
      this.strays++;
      // From the same octave, whichever it is played in
      const d = tone(w - midi + 1200);
      this.off = d > 6 ? d - 12 : d;
    }
  }
}

/** An answer needs a few notes, and to come home */
export const ENOUGH = 3;
export const isHome = (midi: number, { home }: Pool) => tone(midi) === tone(home);
