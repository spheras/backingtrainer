import type { Dice } from '../echo';
import type { Sign } from '../snippet';
import { midiOf, parse } from '../snippet';
import { LONG, type Exam } from './index';
import { Luck, texts, type Grade, type Heard, type Question } from './question';

/**
 * An exam that a teacher brings in their library: a bank of questions, from which some are drawn each time. It is data, as everything of theirs
 * (docs/make-a-teacher.md), so there can be as many as one likes, about anything, without changing the app.
 */
export interface Brought {
  id: string;
  title: string;
  says: string;
  level?: Grade;
  /** how many are asked: ten, or all if there are fewer */ long?: number;
  questions: Written[];
}
export interface Written {
  ask: string;
  /** the answers, the right one first */ say: string[];
  why?: string;
  /** a drawing of the lessons */ picture?: string;
  /** “G4 A4:0.5 B4:0.5 | r:1 F#4:3”: notes, or rests, with their quarters; and its bars */ music?: string;
  /** sharps, or flats if negative */ key?: number;
  meter?: [number, number];
  /** the music is to be heard, and not seen */ hear?: boolean;
  /** quarters a minute, on hearing it */ bpm?: number;
}
export function bars(s: string): Sign[][] {
  return s.split('|').map((b) =>
    b
      .trim()
      .split(/\s+/)
      .map((x) => {
        const [n, d] = x.split(':');
        return { n: n === 'r' ? null : n, d: d ? +d : 1 };
      }),
  );
}
/** How it sounds */
export function sung(l: Sign[][], bpm: number): Heard {
  let q = 0;
  return {
    bpm,
    notes: l.flat().flatMap((x): [number, number, number][] => {
      const at = q;
      q += x.d;
      return typeof x.n === 'string' ? [[at, x.d, midiOf(parse(x.n))]] : [];
    }),
  };
}
export function question(w: Written, r: Luck): Question {
  const l = w.music ? bars(w.music) : [],
    heard = l.length ? sung(l, w.bpm ?? 96) : undefined;
  return {
    kind: 'pick',
    topic: w.ask + (w.music ?? ''),
    ask: w.ask,
    why: w.why,
    picture: w.picture,
    ...(w.hear
      ? { heard }
      : l.length
        ? { music: { bars: l, fifths: w.key, meter: w.meter, end: 'plain' }, after: heard }
        : {}),
    ...r.among({ text: w.say[0] }, texts(w.say.slice(1))),
  };
}
/** `of`: the library of the teacher */
export function brought(x: Brought, of: string, dice: Dice = Math.random): Exam {
  const r = new Luck(dice);
  return {
    id: `${of}:${x.id}`,
    title: x.title,
    says: x.says,
    grade: x.level,
    long: Math.min(x.long ?? LONG, x.questions.length),
    questions: () =>
      r
        .mix(x.questions)
        .slice(0, x.long ?? LONG)
        .map((w) => question(w, r)),
    another: (before) =>
      question(r.one(x.questions.filter((w) => w.ask + (w.music ?? '') !== before?.topic)), r),
  };
}
