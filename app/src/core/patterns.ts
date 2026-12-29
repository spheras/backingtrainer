import type { Dice } from './echo';
import type { Beat, Rhythm } from './rhythm';

/**
 * What the machine of rhythms is made of. A level is not a handful of bars: it is one new figure, in patterns that are repeated until the hand knows
 * them, then changed for another one that is nearly the same, and then joined. Every few levels, those already known come back, mixed.
 *
 * A bar is written in semiquavers, a beat after another: `4 22 4 r4` is a crotchet, two quavers, a crotchet and a rest. `t`, a quaver of a triplet;
 * `c`, a dotted minim. The spaces are only to read it.
 */
interface Lesson {
  /** what is new in it; it is said on the ribbon */ name: string;
  meter: [number, number];
  /** beats a minute */ speed: number;
  /** Each set: the pattern, another that changes something in it, and one that closes */ sets: [
    string,
    string,
    string,
  ][];
}
/** Speeds are those at which one can still read what comes: what grows is the rhythm, and not the hurry */
const EVEN = 60,
  /** with semiquavers */ FINE = 52,
  /** beats of three quavers */ THREE = 42;
export const LESSONS: Lesson[] = [
  {
    name: 'Crotchets and minims',
    meter: [4, 4],
    speed: EVEN,
    sets: [
      ['4 4 8', '8 4 4', '4 4 4 4'],
      ['4 4 4 4', '4 4 8', '8 8'],
      ['8 4 4', '4 4 4 4', '8 8'],
    ],
  },
  {
    name: 'Quavers, in pairs',
    meter: [4, 4],
    speed: EVEN,
    sets: [
      ['4 4 22 4', '22 4 22 4', '22 22 4 4'],
      ['22 22 4 4', '4 4 22 4', '22 22 22 4'],
      ['22 4 4 4', '22 4 22 4', '22 22 8'],
    ],
  },
  {
    name: 'The rests',
    meter: [4, 4],
    speed: EVEN,
    sets: [
      ['4 4 4 r4', '22 4 4 r4', '22 22 4 r4'],
      ['4 r4 4 r4', '4 r4 22 4', '22 4 22 r4'],
      ['4 r4 4 4', '22 r4 22 4', '22 r4 4 r4'],
    ],
  },
  {
    name: 'Dotted crotchet and quaver',
    meter: [4, 4],
    speed: EVEN,
    sets: [
      ['6 2 4 4', '6 2 6 2', '6 2 8'],
      ['4 4 6 2', '6 2 6 2', '6 2 8'],
      ['6 2 22 4', '6 2 4 4', '22 4 6 2'],
    ],
  },
  {
    name: 'In three: the waltz',
    meter: [3, 4],
    speed: EVEN,
    sets: [
      ['4 22 4', '4 22 22', '8 4'],
      ['8 4', '4 22 4', '6 2 4'],
      ['22 4 4', '22 22 4', '8 4'],
    ],
  },
  {
    name: 'Syncopation',
    meter: [4, 4],
    speed: EVEN,
    sets: [
      ['242 4 4', '242 22 4', '242 242'],
      ['4 4 242', '242 4 4', '242 8'],
      ['22 22 242', '4 4 242', '242 242'],
    ],
  },
  {
    name: 'Four semiquavers',
    meter: [4, 4],
    speed: FINE,
    sets: [
      ['4 4 1111 4', '1111 4 1111 4', '1111 1111 4 4'],
      ['22 22 1111 4', '1111 4 22 4', '1111 1111 22 4'],
      ['1111 4 4 4', '1111 4 1111 4', '22 1111 22 4'],
    ],
  },
  {
    name: 'Quaver and two semiquavers, and the other way round',
    meter: [4, 4],
    speed: FINE,
    sets: [
      ['211 4 211 4', '211 211 22 4', '211 211 211 4'],
      ['112 4 112 4', '112 112 22 4', '112 112 112 4'],
      ['211 22 211 4', '112 22 112 4', '211 112 22 4'],
    ],
  },
  {
    name: 'Dotted quaver and semiquaver',
    meter: [4, 4],
    speed: FINE,
    sets: [
      ['31 4 31 4', '31 31 4 4', '31 31 31 4'],
      ['4 31 4 4', '4 31 22 4', '31 31 8'],
      ['31 22 4 4', '31 22 31 4', '31 31 22 4'],
    ],
  },
  {
    name: 'Beats of three quavers: 6/8',
    meter: [6, 8],
    speed: THREE,
    sets: [
      ['222 6', '42 6', '42 42'],
      ['42 42', '222 42', '222 6'],
      ['222 222', '42 222', '42 6'],
    ],
  },
  {
    name: 'The quaver rest: off the beat',
    meter: [4, 4],
    speed: FINE,
    sets: [
      ['4 r22 4 r22', '4 r22 r22 4', 'r22 r22 r22 4'],
      ['r22 4 4 4', 'r22 4 r22 4', 'r22 r22 8'],
      ['22 r22 4 4', '22 r22 22 r22', '22 r22 r22 4'],
    ],
  },
  {
    name: 'The habanera and the tresillo',
    meter: [4, 4],
    speed: FINE,
    sets: [
      ['31 22 31 22', '31 22 4 4', '6 6 4'],
      ['6 6 4', '6 6 22', '6 2 4 4'],
      ['31 22 4 4', '31 22 31 22', '6 6 4'],
    ],
  },
  {
    name: 'Triplets',
    meter: [4, 4],
    speed: FINE,
    sets: [
      ['ttt 4 ttt 4', 'ttt 22 ttt 4', 'ttt ttt 4 4'],
      ['4 ttt 4 4', '22 ttt 22 4', 'ttt ttt ttt 4'],
      ['ttt 22 4 4', '22 ttt 4 4', 'ttt 22 ttt 4'],
    ],
  },
  {
    name: 'The siciliana',
    meter: [6, 8],
    speed: THREE,
    sets: [
      ['312 42', '312 312', '42 6'],
      ['312 6', '312 42', '222 6'],
      ['312 222', '312 42', '312 6'],
    ],
  },
  {
    name: 'Syncopation inside the beat',
    meter: [4, 4],
    speed: FINE,
    sets: [
      ['121 4 121 4', '121 22 121 4', '121 121 4 4'],
      ['121 22 4 4', '22 121 4 4', '121 121 22 4'],
      ['4 121 4 4', '22 121 22 4', '121 121 8'],
    ],
  },
  {
    name: 'The polonaise and the mazurka',
    meter: [3, 4],
    speed: FINE,
    sets: [
      ['211 22 22', '211 22 4', '1111 22 4'],
      ['31 4 4', '31 8', '31 22 4'],
      ['211 22 22', '31 4 4', '211 8'],
    ],
  },
];
/** After so many lessons, a level with those that are known */
const SPACE = 3;
/** The pattern of each bar of a level: the first ones are few, for there is little to learn in them */
const FIRST = 'AABBABAC',
  FORM = 'AAAABBBBABAC',
  MIXED = 'AABBCCABCABC',
  /** when there is nothing new left */ LAST = 'ABCDABCDACBD';

const LONG: Record<string, number> = { t: 1 / 3, c: 3 };
export function written(text: string, meter: [number, number]): Rhythm {
  const bar = [...text.matchAll(/(r?)([1-8tc])/g)].map(([, rest, x]): Beat => ({
    d: LONG[x] ?? +x / 4,
    ...(rest && { rest: true }),
    ...(x === 't' && { trip: true }),
  }));
  return { meter, beat: meter[1] === 8 ? 1.5 : 1, bars: [bar] };
}

export interface Planned {
  /** the same pattern is always the same one of these */ of: Rhythm;
  level: number;
  /** what is learnt in its level; none, if it is a mixture of those that are known */ name: string | null;
  speed: number;
  /** it got away before, and comes again */ back?: boolean;
}
/** Which lesson a level is; null, if it mixes the ones before */
export const lessonOf = (level: number): number | null => {
  const block = Math.floor((level - 1) / (SPACE + 1)),
    i = (level - 1) % (SPACE + 1);
  return i < SPACE && block * SPACE + i < LESSONS.length ? block * SPACE + i : null;
};
/** Writes the levels of a game. In all of it each lesson keeps its set, so what comes back is what was learnt. */
export class Book {
  private readonly sets = new Map<number, Rhythm[]>();
  constructor(
    private readonly dice: Dice = Math.random,
    /** 1, as it is written above */ private readonly pace = 1,
  ) {}
  private set(i: number): Rhythm[] {
    if (!this.sets.has(i)) {
      const { sets, meter } = LESSONS[i];
      this.sets.set(
        i,
        sets[Math.min(sets.length - 1, Math.floor(this.dice() * sets.length))].map((x) => written(x, meter)),
      );
    }
    return this.sets.get(i)!;
  }
  private speed = (x: number) => Math.round(x * this.pace);
  level(level: number): Planned[] {
    const i = lessonOf(level);
    if (i !== null) {
      const { name, speed } = LESSONS[i],
        set = this.set(i);
      return [...(i < SPACE ? FIRST : FORM)].map((x) => ({
        of: set['ABC'.indexOf(x)],
        level,
        name,
        speed: this.speed(speed),
      }));
    }
    // Those in four: a mixture that changed its time at every bar could not be read
    const known = LESSONS.map((_, k) => k).filter((k) => {
        const seen = Array.from({ length: level }, (_, l) => lessonOf(l + 1)).includes(k);
        return seen && String(LESSONS[k].meter) === '4,4';
      }),
      over =
        known.length === LESSONS.filter((l) => String(l.meter) === '4,4').length &&
        lessonOf(level - 1) === null,
      many = over ? 4 : 3,
      // The newest ones first; at the end, any of them
      from = over ? known : known.slice(-SPACE - 1),
      picked: number[] = [];
    if (!over) picked.push(from.pop()!);
    while (picked.length < many && from.length)
      picked.push(from.splice(Math.min(from.length - 1, Math.floor(this.dice() * from.length)), 1)[0]);
    picked.sort((a, b) => a - b);
    // At the end the pattern may be any of its set, and not only the one that is known best
    const bars = picked.map((k) => this.set(k)[over ? Math.min(2, Math.floor(this.dice() * 3)) : 0]),
      speed = this.speed(Math.min(...picked.map((k) => LESSONS[k].speed)));
    return [...(over ? LAST : MIXED)].map((x) => ({
      of: bars['ABCD'.indexOf(x) % bars.length],
      level,
      name: null,
      speed,
    }));
  }
}
