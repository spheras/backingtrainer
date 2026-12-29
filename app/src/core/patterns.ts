import type { Dice } from './echo';
import type { Beat, Rhythm } from './rhythm';

/**
 * What the machine of rhythms is made of. A level is not a handful of bars: it is a rhythm that everybody has heard, a phrase of one or two bars with
 * long and short notes, which is repeated, then changed for another one that is its cousin, and joined to it. Every few levels, those already known come
 * back, mixed.
 *
 * A bar is written in semiquavers, a beat after another: `4 22 4 r4` is a crotchet, two quavers, a crotchet and a rest. `t` and `T`, a quaver and a
 * crotchet of a triplet; `c`, a dotted minim; `w`, a semibreve; `~` ties a note to the next one. The spaces are only to read it, and `|` begins a bar.
 */
interface Tune {
  /** it is said on the ribbon */ name: string;
  /** how it goes, another that changes something in it, and one that closes */ of: [string, string, string];
}
interface Lesson {
  meter: [number, number];
  /** beats a minute */ speed: number;
  /** one of them is chosen in each game */ tunes: Tune[];
}
/** Speeds are those at which one can still read what comes: what grows is the rhythm, and not the hurry */
const EVEN = 66,
  /** with semiquavers */ FINE = 58,
  /** beats of three quavers */ THREE = 46;
export const LESSONS: Lesson[] = [
  {
    meter: [4, 4],
    speed: EVEN,
    tunes: [
      { name: '“Jingle Bells”', of: ['4 4 8 | 4 4 8', '4 4 6 2 | w', '22 22 4 4 | w'] },
      { name: 'The can-can', of: ['8 22 22 | 4 4 22 22', '1111 4 1111 4 | 22 22 8', '1111 1111 4 4 | w'] },
    ],
  },
  {
    meter: [4, 4],
    speed: EVEN,
    tunes: [
      {
        name: 'Five knocks at the door, and two more',
        of: ['4 22 4 4 | r4 4 4 r4', '1111 4 4 4 | r4 4 4 r4', '4 1111 8 | w'],
      },
      {
        name: 'The clapping of a stadium',
        of: ['4 4 22 4 | 22 22 4 4', '22 4 22 4 | 1111 22 8', '4 4 1111 4 | w'],
      },
    ],
  },
  {
    meter: [4, 4],
    speed: EVEN,
    tunes: [
      {
        name: 'A little serenade, by Mozart',
        of: ['4 r22 4 r22 | 22 22 4 r4', '4 r22 4 r22 | 1111 22 4 r4', '8 1111 4 | w'],
      },
    ],
  },
  {
    meter: [4, 4],
    speed: FINE,
    tunes: [
      { name: 'The wedding march', of: ['4 31 8 | 4 31 8', '4 31 31 4 | 4 31 8', '31 31 31 31 | w'] },
      {
        name: 'The Fifth, by Beethoven',
        of: ['r2222 8 | r2222 8', 'r2222 r2222 | r2222 4 4', 'r2222 1111 4 | w'],
      },
    ],
  },
  {
    meter: [3, 4],
    speed: EVEN,
    tunes: [
      { name: 'The minuet', of: ['4 22 22 | 4 4 4', '4 22 22 | 1111 22 4', '4 1111 22 | c'] },
      { name: 'The waltz', of: ['8 4 | 4 22 4', '6 2 4 | 22 22 4', '4 1111 4 | c'] },
    ],
  },
  {
    meter: [4, 4],
    speed: FINE,
    tunes: [
      { name: 'The gallop', of: ['112 112 112 22', '112 112 1111 4 | 112 112 8', '211 211 1111 4 | w'] },
      {
        name: 'The drums of a parade',
        of: ['4 211 4 211 | 31 31 8', '211 211 4 1111 | 4 4 8', '1111 1111 211 4 | w'],
      },
    ],
  },
  {
    meter: [4, 4],
    speed: EVEN,
    tunes: [
      { name: 'The charleston', of: ['6 2~8 | 6 2~8', '6 2~8 | 4 22 4 r4', '6 2~4 1111 | w'] },
      { name: 'The conga', of: ['4 4 4 r22', '22 4 4 r22 | 1111 4 4 r22', '1111 1111 4 r22 | w'] },
    ],
  },
  {
    meter: [6, 8],
    speed: THREE,
    tunes: [
      { name: '“Greensleeves”', of: ['42 312', '42 312 | 312 6', '222 312 | c'] },
      { name: 'The tarantella', of: ['222 222 | 42 6', '42 42 | 222 6', '2112 2112 | c'] },
    ],
  },
  {
    meter: [4, 4],
    speed: FINE,
    tunes: [
      { name: 'The habanera', of: ['31 22 31 22', '31 22 4 4 | 31 22 8', '31 22 1111 4 | w'] },
      { name: 'The clave of the son', of: ['6 6 4 | r4 4 4 r4', 'r4 4 4 r4 | 6 6 4', '1111 22 6 2 | w'] },
    ],
  },
  {
    meter: [4, 4],
    speed: FINE,
    tunes: [
      { name: 'Swing', of: ['4 Tt 4 Tt', 'Tt Tt 4 4 | 4 Tt 8', 'ttt ttt ttt 4 | w'] },
      {
        name: 'The “Moonlight” Sonata',
        of: ['ttt ttt ttt ttt', 'ttt 4 ttt 4 | ttt ttt 8', 'ttt ttt 4 31 | w'],
      },
    ],
  },
  {
    meter: [4, 4],
    speed: FINE,
    tunes: [
      { name: 'The cakewalk', of: ['121 22 121 22', '121 22 4 4 | 121 121 8', '121 1111 22 4 | w'] },
      { name: 'The cinquillo', of: ['211~ 112 4 4', '211~ 112 211~ 112 | 4 4 8', '1111 4 211~ 112 | w'] },
    ],
  },
  {
    meter: [3, 4],
    speed: FINE,
    tunes: [
      { name: 'The polonaise', of: ['211 22 22', '211 1111 22 | 211 22 4', '1111 1111 1111 | c'] },
      { name: 'The mazurka', of: ['31 4 4 | 31 8', '31 22 4 | 1111 4 4', '31 31 4 | c'] },
    ],
  },
  {
    meter: [4, 4],
    speed: EVEN,
    tunes: [
      { name: 'The bossa nova', of: ['6 6 4 | r4 6 6', '4 6 6 | 6 6 4', '1111 6 2 4 | w'] },
      { name: 'Syncopation', of: ['242 242 | 242 8', '242 1111 4 | 242 22 4', '1111 242 4 | w'] },
    ],
  },
];
/** After so many lessons, a level with those that are known */
const SPACE = 3;
/** The phrase that comes each time: what is repeated is not repeated for long */
const FORM = 'AABBABC',
  MIXED = 'ABCACB',
  /** when there is nothing new left */ LAST = 'ABCDACBD';

const LONG: Record<string, number> = { t: 1 / 3, T: 2 / 3, c: 3, w: 4 };
/** One or two bars, which are always together */
export type Phrase = Rhythm[];
export const written = (text: string, meter: [number, number]): Phrase =>
  text.split('|').map((bar) => ({
    meter,
    beat: meter[1] === 8 ? 1.5 : 1,
    bars: [
      [...bar.matchAll(/(r?)([1-8tTcw])(~?)/g)].map(([, rest, x, tie]): Beat => ({
        d: LONG[x] ?? +x / 4,
        ...(rest && { rest: true }),
        ...((x === 't' || x === 'T') && { trip: true }),
        ...(tie && { tie: true }),
      })),
    ],
  }));

export interface Planned {
  /** the same phrase is always the same one of these */ of: Phrase;
  level: number;
  /** the rhythm of its level; none, if it is a mixture of those that are known */ name: string | null;
  speed: number;
  /** it got away before, and comes again */ back?: boolean;
}
/** Which lesson a level is; null, if it mixes the ones before */
export const lessonOf = (level: number): number | null => {
  const block = Math.floor((level - 1) / (SPACE + 1)),
    i = (level - 1) % (SPACE + 1);
  return i < SPACE && block * SPACE + i < LESSONS.length ? block * SPACE + i : null;
};
const inFour = LESSONS.map((_, i) => i).filter((i) => String(LESSONS[i].meter) === '4,4');
/** Writes the levels of a game. In all of it each lesson keeps its tune, so what comes back is what was learnt. */
export class Book {
  private readonly chosen = new Map<number, { name: string; of: Phrase[] }>();
  constructor(
    private readonly dice: Dice = Math.random,
    /** 1, as it is written above */ private readonly pace = 1,
  ) {}
  private pick = (n: number) => Math.min(n - 1, Math.floor(this.dice() * n));
  private tune(i: number) {
    let x = this.chosen.get(i);
    if (!x) {
      const { tunes, meter } = LESSONS[i],
        { name, of } = tunes[this.pick(tunes.length)];
      x = { name, of: of.map((y) => written(y, meter)) };
      this.chosen.set(i, x);
    }
    return x;
  }
  level(level: number): Planned[] {
    const i = lessonOf(level),
      speed = (x: number) => Math.round(x * this.pace);
    if (i !== null) {
      const { name, of } = this.tune(i);
      return [...FORM].map((x) => ({
        of: of['ABC'.indexOf(x)],
        level,
        name,
        speed: speed(LESSONS[i].speed),
      }));
    }
    // Those in four: a mixture that changed its time at every bar could not be read
    const last = (l: number): number => lessonOf(l) ?? (l > 1 ? last(l - 1) : 0),
      known = inFour.filter((k) => k <= last(level)),
      over = lessonOf(level - 1) === null || last(level) === LESSONS.length - 1,
      // The newest ones; at the end, any of them
      from = over ? known : known.slice(-SPACE - 1),
      picked = over ? [] : [from.pop()!];
    while (picked.length < (over ? 4 : 3) && from.length)
      picked.push(from.splice(this.pick(from.length), 1)[0]);
    picked.sort((a, b) => a - b);
    // At the end it may be any phrase of a tune, and not only the one that is known best
    const said = picked.map((k) => this.tune(k).of[over ? this.pick(3) : 0]),
      calm = speed(Math.min(...picked.map((k) => LESSONS[k].speed)));
    return [...(over ? LAST : MIXED)].map((x) => ({
      of: said['ABCD'.indexOf(x) % said.length],
      level,
      name: null,
      speed: calm,
    }));
  }
}
