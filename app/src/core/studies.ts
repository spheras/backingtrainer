import { engrave, paint, perform, type Drill, type Note } from './drills';
import type { Dice } from './echo';
import { bars } from './exam';
import { LADDERS, READING, rungs, written, type Ladder } from './ladder';
import { midiOf, parse, signature, spell } from './snippet';
import type { Line } from './teachers';

/**
 * What was learnt in the class of theory, on the instrument: a study with the figures or with the notes of a rung of the training (core/ladder.ts),
 * for the stand, as the exercises of core/drills.ts. Nothing is stored either: the same id writes the same music for ever, and with another number
 * at the end it is another one: `x.rhythm.7.20814`. Pure.
 */
export interface Study {
  ladder: Ladder;
  rung: number;
  seed: number;
}
export const studyId = (s: Study) => `x.${s.ladder}.${s.rung}.${s.seed}`;
export function studyIn(id: string): Study | null {
  const m = /^x\.(rhythm|reading)\.(\d{1,2})\.(\d{1,6})$/.exec(id),
    ladder = LADDERS.find((l) => l === m?.[1]);
  return m && ladder && +m[2] >= 1 && +m[2] <= rungs(ladder).length
    ? { ladder, rung: +m[2], seed: +m[3] }
    : null;
}
/** The same numbers for the same seed, on any device */
export function dealt(seed: number): Dice {
  let a = (seed * 2654435761) >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let x = Math.imul(a ^ (a >>> 15), 1 | a);
    x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x;
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
}
const LONG = 16;
/** A rhythm, sung: it walks round the middle of the instrument, and comes home at the end */
function sing(l: Line, rung: number, dice: Dice): Line {
  // The first ones, with the first five notes; later on, a whole octave and a sharp
  const [lo, hi, home] = rung < 5 ? [32, 36, 32] : rung < 7 ? [30, 37, 32] : [30, 39, 32],
    key = rung < 7 ? 0 : 1;
  let k = home,
    tied = false,
    d = 1;
  const all = l.music.split(' | '),
    last = all.length - 1;
  return {
    ...l,
    key,
    music: all
      .map((b, i) =>
        b
          .split(' ')
          .map((x, j, bar) => {
            if (!x.startsWith('B4')) return x;
            if (i === last && j === bar.length - 1 && !tied) k = home;
            else if (!tied && (i || j)) {
              const x = dice();
              if (x < 0.12) d = -d;
              const leap = x > 0.86 ? 2 : x > 0.2 ? 1 : 0;
              if (k + d * leap > hi || k + d * leap < lo) d = -d;
              k += d * leap;
            }
            tied = x.endsWith('~');
            const step = ((k % 7) + 7) % 7;
            return spell({ step, octave: Math.floor(k / 7), alter: signature(key, step) }) + x.slice(2);
          })
          .join(' '),
      )
      .join(' | '),
  };
}
export const studied = (s: Study): Line => {
  const dice = dealt(s.seed),
    l = written(s.ladder, s.rung, dice, LONG);
  return s.ladder === 'rhythm' ? sing(l, s.rung, dice) : l;
};
/** How it is written on the stand: lengths in semiquavers */
export function onPaper(l: Line): Note[][] {
  let tied = false;
  return bars(l.music).map((b) =>
    b.map((x, i): Note => {
      const p = typeof x.n === 'string' ? parse(x.n) : null,
        note: Note = {
          p: p && { ...p, midi: midiOf(p) },
          d: x.d * 4,
          ...((tied || x.tie) && { tie: tied ? 'stop' : 'start' }),
          ...(!i && { group: l.meter?.[1] === 8 ? 6 : 4 }),
        };
      tied = !!x.tie;
      return note;
    }),
  );
}
const PACES = [66, 63, 60, 60, 58, 60, 50, 50, 50, 52, 56, 66, 50, 54, 52];
export function study(s: Study): Drill {
  const line = studied(s),
    meter = line.meter ?? [4, 4],
    beat = meter[1] === 8 ? 1.5 : 1,
    page = { bars: onPaper(line).map((notes) => ({ notes })) },
    { solo, played, end } = perform(page),
    /** quarters a minute */ bpm = (s.ladder === 'rhythm' ? PACES[s.rung - 1] : 66) * beat,
    midis = solo.map((n) => n[2]),
    long = (end * 60) / bpm,
    lead = 0.4,
    id = studyId(s);
  return {
    xml: engrave(page, line.key ?? 0, false, meter),
    info: {
      id,
      title: id,
      subtitle: '',
      about: '',
      composer: '',
      collection: 'Exercises',
      made: true,
      alone: true,
      kids: false,
      level: 1 + Math.floor(((s.rung - 1) / (rungs(s.ladder).length - 1)) * 3.5),
      duration: lead + long + 1.6,
      bpm,
      beat,
      meter,
      swing: false,
      keyName: '',
      palette: paint(s.ladder === 'rhythm' ? 'tongue' : 'patterns'),
      ambience: 'none',
      instrument: 'Flute',
      range: [Math.min(...midis), Math.max(...midis)],
      contour: midis.slice(0, 32),
      size: 0,
      rev: '1',
      bars: page.bars.length,
      end,
      map: { q: [0, end], t: [lead, lead + long] },
      solo,
      played: [played],
      band: [],
      parts: [],
      fire: [],
      reasons: [],
      rights: '',
      credits: '',
      hasSolo: true,
    },
  };
}
/** The scale that goes with a rung of keys, as an exercise of the bench */
const KEYS: Record<number, string> = {
  1: 'G',
  [-1]: 'F',
  2: 'D',
  [-2]: 'Bb',
  3: 'A',
  [-3]: 'Eb',
  4: 'E',
  [-4]: 'Ab',
};
export const scalesOf = (rung: number): string[] =>
  (READING[rung - 1]?.keys ?? []).flatMap((k) => (KEYS[k] ? [`x.scale.${KEYS[k]}.major.1.tongued`] : []));
