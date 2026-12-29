import type { Struck } from '../music';
import type { Dice } from '../echo';
import { sounds, type Held } from '../fingers';
import { tappedWell, type Rhythm, type Tapped } from '../rhythm';
import type { Snippet } from '../snippet';
import type { Position } from '../teachers';

/** What a question is, whoever wrote it. The page that asks them is ui/Question.vue: a new way of answering is a new `kind`, here and there. */
export type Grade = 1 | 2 | 3 | 4 | 5;
export const GRADES: Grade[] = [1, 2, 3, 4, 5];
export interface Option {
  text?: string;
  music?: Snippet;
}
/** What is heard: quarters, quarters, height; and the ticks of the metronome under it */
export interface Heard {
  notes: [q: number, d: number, midi: number][];
  /** the same with what is written round them: slurred, short, strong, with their ornaments */ played?: Struck[];
  /** which written note each of `notes` is, if some of them come twice */ heads?: number[];
  bpm: number;
  ticks?: number;
  /** ticks alone before it begins */ count?: number;
  /** ticks in a bar, the first one stronger */ bar?: number;
  /** which of them are strong, if it is not only the first */ strong?: number[];
  /** each tick, one by one, if they are not all as far from one another: where, and whether it is strong */ clicks?: [
    at: number,
    strong: boolean,
  ][];
  /** the ticks are not heard from here to here, in quarters: whoever taps has to go on alone */ hush?: [
    number,
    number,
  ];
  /** the silence that is written after the last note, in quarters: it is counted too, if there is a metronome or it is `exact` */ rest?: number;
  /** it is explained, and not only listened to: the last note ends where it is written, without the tail that closes a tune */ exact?: boolean;
  /** what matters is when each note begins and ends: they are apart, and without a hall */ crisp?: boolean;
}
export interface Question {
  kind: 'pick' | 'tap' | 'press' | 'place';
  /** what it is about: an exam has a bit of everything */ topic: string;
  ask: string;
  music?: Snippet;
  heard?: Heard;
  /** what can be heard once it is answered: how the music sounds */ after?: Heard;
  /** a drawing of the teacher */ picture?: string;
  options: Option[];
  /** which of them */ right: number;
  /** why, for whoever got it wrong */ why?: string;
  /** what has to be tapped */ rhythm?: Rhythm;
  /** the note whose fingers are asked for (`press`), or shown (`place`), as it sounds */ midi?: number;
  /** and how it is called */ name?: string;
}
/** What the exam has to know of who takes it */
export interface About {
  /** the notes of the instrument that may be asked in this grade, as they sound, each with its position */ notes: number[];
  /** how a note of the instrument is called */ call: (midi: number) => string;
  /** whether two notes have the same fingers */ alike?: (a: number, b: number) => boolean;
}
export const NOBODY: About = { notes: [], call: String };

/** Writes a question of its kind; null, if this time it could not */
export type Make = (g: Grade, r: Luck, a: About) => Question | null;
/** A subject of the academy, with something to ask in each grade. A new one is a file here and a line in SUBJECTS (index.ts). */
export interface Subject {
  id: string;
  /* With `t`: how it is called, and what is in it */
  name: string;
  says: string;
  /** what is asked in each grade, and how many times as much as the rest */ plan: Record<
    Grade,
    [make: Make, share: number][]
  >;
  /** each kind of question, by its name: for whoever wants only one thing asked */ by: Record<string, Make>;
  /** it is about the instrument at hand, so its marks are of that one */ own?: boolean;
}

/** The dice, and what is done with them */
export class Luck {
  constructor(readonly dice: Dice) {}
  /** the lowest and the highest note to ask about, in the place of those of the grade: “C4”, “G4” */ span?: [
    string,
    string,
  ];
  int = (a: number, b: number) => a + Math.min(b - a, Math.floor(this.dice() * (b - a + 1)));
  one = <X>(l: readonly X[]): X => l[this.int(0, l.length - 1)];
  mix = <X>(l: readonly X[]): X[] => {
    const o = [...l];
    for (let i = o.length - 1; i > 0; i--) {
      const j = this.int(0, i);
      [o[i], o[j]] = [o[j], o[i]];
    }
    return o;
  };
  /** The right one among some that are not, without two alike */
  among = (right: Option, wrong: Option[], many = 3): { options: Option[]; right: number } => {
    const key = (o: Option) => o.text ?? JSON.stringify(o.music),
      seen = new Set([key(right)]),
      others = this.mix(wrong)
        .filter((o) => !seen.has(key(o)) && seen.add(key(o)))
        .slice(0, many),
      options = this.mix([right, ...others]);
    return { options, right: options.indexOf(right) };
  };
}
export const texts = (l: string[]): Option[] => l.map((text) => ({ text }));

/** What was answered to a question */
export interface Given {
  pick?: number;
  held?: Held;
  taps?: Tapped;
  /** times that a rhythm was tapped */ tries?: number;
}
export const answered = (q: Question, a: Given) =>
  q.kind === 'tap' ? !!a.taps : q.kind === 'press' ? !!a.held : a.pick !== undefined;
/** `l`: all the positions of the instrument */
export const isRight = (q: Question, a: Given, l: Position[] = []) =>
  q.kind === 'tap'
    ? !!a.taps && tappedWell(a.taps)
    : q.kind === 'press'
      ? !!a.held && sounds(l, a.held).some((x) => x.midi === q.midi)
      : a.pick === q.right;
