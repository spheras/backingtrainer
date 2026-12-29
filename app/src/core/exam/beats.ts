import { lightsOf, silenceAfter } from '../doing';
import { t } from '../i18n';
import { decoys, drawn, rhythm, spans, type Rhythm } from '../rhythm';
import { shape, type Snippet } from '../snippet';
import { texts, type Grade, type Heard, type Make, type Subject } from './question';

const BPM = [0, 76, 76, 72, 72, 72],
  /** where a rhythm is written, and the note with which it is played */ BEAT_NOTE = 71;
export const paceOf = (r: Rhythm, g: Grade) => (r.beat === 0.5 ? 144 / 2 : r.beat === 1.5 ? 90 : BPM[g]);
/** Ticks before it: a bar, and two when they are short */
export function countOf(r: Rhythm): number {
  const full = (r.meter[0] * 4) / r.meter[1],
    first = r.bars[0]?.reduce((a, b) => a + b.d, 0) ?? full,
    /** a first bar that is short is an upbeat: what it lacks is counted too */ lacks =
      r.bars.length > 1 ? Math.max(0, full - first) : 0;
  return (full * (r.meter[0] === 2 && r.meter[1] === 4 ? 2 : 1) + lacks) / r.beat;
}
export function soundOf(r: Rhythm, g: Grade): Heard {
  const rest = silenceAfter(r.bars.flat());
  return {
    ...(rest && { rest }),
    bpm: paceOf(r, g),
    ticks: r.beat,
    count: countOf(r),
    bar: (r.meter[0] * 4) / r.meter[1] / r.beat,
    ...(r.groups && r.beat === 0.5 && { strong: lightsOf(r.meter, false, r.groups).beats }),
    crisp: true,
    notes: spans(r).map(([at, long]) => [at, long, BEAT_NOTE]),
  };
}
const hearIt: Make = (g, r) => {
  const x = rhythm(g, g < 3 ? 1 : 2, r.dice),
    l = decoys(x, g, 2, r.dice);
  if (l.length < 2) return null;
  return {
    kind: 'pick',
    topic: 'hear',
    ask: t('Listen. Which of these rhythms is being played?'),
    heard: soundOf(x, g),
    ...r.among(
      { music: drawn(x) },
      l.map((y) => ({ music: drawn(y) })),
      2,
    ),
    why: t('Say it keeping the beat, and look for the place where they are different.'),
  };
};
const tapIt: Make = (g, r) => {
  const x = rhythm(g, 2, r.dice);
  return {
    kind: 'tap',
    topic: 'tap',
    ask: t('Tap this rhythm, when the ticks before it are over.'),
    music: drawn(x),
    rhythm: x,
    options: [],
    right: 0,
    why: t('Go slowly at home: first the beat with your foot, and then the rhythm over it.'),
  };
};
const FIGURE: [d: number, name: string][] = [
  [4, 'a whole note'],
  [3, 'a dotted half note'],
  [2, 'a half note'],
  [1.5, 'a dotted quarter note'],
  [1, 'a quarter note'],
  [0.75, 'a dotted eighth note'],
  [0.5, 'an eighth note'],
  [0.25, 'a sixteenth note'],
];
const REST: Record<number, string> = {
  4: 'a whole rest',
  2: 'a half rest',
  1: 'a quarter rest',
  0.5: 'an eighth rest',
};
/** “1½”, and not 1.5 */
const count = (x: number) => {
  const w = Math.floor(x),
    f = { 0.25: '¼', 0.5: '½', 0.75: '¾' }[x - w] ?? '';
  return `${w || !f ? w : ''}${f}`;
};
const figure = (d: number, rest = false): Snippet => ({
  bars: [[{ n: rest ? null : 'E4', d }]],
  end: 'plain',
  rhythm: true,
});
const lengthOf: Make = (g, r) => {
  const rest = r.dice() < (g > 1 ? 0.4 : 0.25),
    [d] = r.one(
      FIGURE.filter(
        ([x]) => (rest ? REST[x] : g > 2 || (x !== 0.75 && x !== 0.25)) && (g > 1 || (x >= 0.5 && x !== 1.5)),
      ),
    ),
    others = [4, 3, 2, 1.5, 1, 0.75, 0.5, 0.25].filter((x) => x !== d);
  return {
    kind: 'pick',
    topic: 'long',
    ask: rest
      ? t('If a quarter note is one beat, how many beats does this rest last?')
      : t('If a quarter note is one beat, how many beats does this note last?'),
    music: figure(d, rest),
    ...r.among({ text: count(d) }, texts(others.map(count))),
    why: t('It is {0}: {1}.', t(rest ? REST[d] : FIGURE.find(([x]) => x === d)![1]), count(d)),
  };
};
const missing: Make = (g, r) => {
  const meter = r.one<[number, number]>(
      g > 2
        ? [
            [4, 4],
            [3, 4],
            [6, 8],
          ]
        : [
            [4, 4],
            [3, 4],
            [2, 4],
          ],
    ),
    x = rhythm(g > 2 ? 3 : g, 1, r.dice, meter),
    bar = x.bars[0],
    i = bar.length - 1,
    gone = bar[i];
  if (gone.trip || gone.rest || !shape(gone.d)) return null;
  const others = [3, 2, 1.5, 1, 0.75, 0.5, 0.25].filter(
    (d) => d !== gone.d && (g > 2 || (d !== 0.75 && d !== 0.25)),
  );
  const s = drawn({ ...x, bars: [bar.slice(0, i)] });
  if (!s.bars[0].length) return null;
  return {
    kind: 'pick',
    topic: 'missing',
    ask: t('What is missing at the end of this bar to complete it?'),
    music: { ...s, end: 'plain' },
    ...r.among(
      { music: figure(gone.d) },
      others.map((d) => ({ music: figure(d) })),
    ),
    why:
      meter[1] === 8
        ? t('It has to add up to {0} eighth notes.', meter[0])
        : t('It has to add up to {0} quarter notes.', meter[0]),
  };
};
const whichMeter: Make = (g, r) => {
  const all: [number, number][] =
      g > 4
        ? [
            [5, 8],
            [7, 8],
            [9, 8],
            [6, 8],
            [3, 4],
          ]
        : g > 2
          ? [
              [2, 4],
              [3, 4],
              [4, 4],
              [6, 8],
              [9, 8],
            ]
          : [
              [2, 4],
              [3, 4],
              [4, 4],
            ],
    m = r.one(all),
    x = rhythm(m[1] === 8 && m[0] % 3 === 0 ? Math.max(3, g) : m[1] === 8 ? 5 : Math.min(g, 4), 1, r.dice, m),
    s = drawn(x),
    text = (y: [number, number]) => `${y[0]}/${y[1]}`,
    // 3/4 and 6/8 last the same: only their beams tell them apart, and that is another question
    twin = (y: [number, number]) => (y[0] * 4) / y[1] === (m[0] * 4) / m[1] && y !== m;
  delete s.meter;
  return {
    kind: 'pick',
    topic: 'meter',
    ask: t('This bar is complete. Which meter is it in?'),
    music: s,
    ...r.among({ text: text(m) }, texts(all.filter((y) => y !== m && !twin(y)).map(text))),
    why:
      m[1] === 8
        ? t('Add up what it lasts: {0} eighth notes, and that is {1}.', m[0], text(m))
        : t('Add up what it lasts: {0} quarter notes, and that is {1}.', m[0], text(m)),
  };
};
export const fits: Make = (g, r) => {
  const names: [number, string, string][] = [
      [4, 'a whole note', ''],
      [2, 'a half note', 'half notes'],
      [1, 'a quarter note', 'quarter notes'],
      [0.5, 'an eighth note', 'eighth notes'],
      [0.25, 'a sixteenth note', 'sixteenth notes'],
    ],
    // Sixteenth notes come in the third course
    max = g > 2 ? 4 : 3,
    i = r.int(0, max - 1),
    j = r.int(i + 1, max),
    dot = g > 1 && names[i][0] >= 1 && r.dice() < 0.5 ? 1.5 : 1,
    n = (names[i][0] * dot) / names[j][0];
  if (n % 1 || n > 16) return null;
  const big = dot > 1 ? `a dotted ${names[i][1].slice(2)}` : names[i][1];
  return {
    kind: 'pick',
    topic: 'fits',
    ask: t('How many {0} fit in {1}?', t(names[j][2]), t(big)),
    ...r.among({ text: String(n) }, texts([2, 3, 4, 6, 8, 12, 16, 1].filter((x) => x !== n).map(String))),
    why: t('Each figure lasts twice as long as the next one, and the dot adds half.'),
  };
};

export const RHYTHM: Subject = {
  id: 'rhythm',
  name: 'Rhythm',
  says: 'Figures and rests, bars and meters, telling rhythms by ear, and tapping them',
  by: { hear: hearIt, tap: tapIt, long: lengthOf, missing, meter: whichMeter, fits },
  plan: {
    1: [
      [lengthOf, 2],
      [hearIt, 3],
      [tapIt, 3],
      [missing, 1],
      [whichMeter, 1],
    ],
    2: [
      [lengthOf, 1],
      [hearIt, 3],
      [tapIt, 3],
      [missing, 2],
      [whichMeter, 1],
    ],
    3: [
      [hearIt, 3],
      [tapIt, 4],
      [missing, 2],
      [whichMeter, 1],
    ],
    4: [
      [hearIt, 4],
      [tapIt, 4],
      [missing, 1],
      [whichMeter, 1],
    ],
    5: [
      [hearIt, 4],
      [tapIt, 4],
      [whichMeter, 2],
    ],
  },
};
