import { t } from '../i18n';
import { LETTERS, midiOf, spell, type Name, type Sign, type Snippet } from '../snippet';
import { FACTS, MARKS, NEARLY, TERMS } from '../terms';
import { fits } from './beats';
import { altered, at, KEYS, major, MAJORS, minor, MINORS, of, row, say, signs } from './notes';
import { texts, type Make, type Subject } from './question';

const word: Make = (g, r) => {
  const own = TERMS.filter((x) => x.g <= g && x.g >= g - 1),
    x = r.one(own.filter((y) => y.g === g || r.dice() < 0.4).concat(own.filter((y) => y.g === g))),
    clash = (a: string, b: string) => !!NEARLY[a] && NEARLY[a] === NEARLY[b],
    pool = r.mix(TERMS.filter((y) => y.kind === x.kind && y !== x && !clash(y.word, x.word))),
    near = [...pool.filter((y) => y.g <= g + 1), ...pool.filter((y) => y.g > g + 1)],
    others: typeof TERMS = [];
  for (const y of near) if (others.length < 3 && !others.some((z) => clash(z.word, y.word))) others.push(y);
  return {
    kind: 'pick',
    topic: 'word',
    ask: t('What does “{0}” mean in a score?', x.word),
    ...r.among({ text: t(x.means) }, texts(others.map((y) => t(y.means)))),
  };
};
const mark: Make = (g, r) => {
  const known = MARKS.filter((x) => x.g <= g),
    x = r.one(known.filter((y) => y.g >= Math.min(g, 4) - 1)),
    wide = x.mark === 'slur' || x.mark === 'louder' || x.mark === 'softer',
    bar: Sign[] = wide
      ? [
          { n: 'G4', d: 1, mark: x.mark },
          { n: 'A4', d: 1 },
          ...(x.mark === 'slur'
            ? []
            : [
                { n: 'B4', d: 1 },
                { n: 'C5', d: 1 },
              ]),
        ]
      : [{ n: 'G4', d: 2, mark: x.mark }],
    clash = [
      ['p', 'pp', 'softer'],
      ['f', 'ff', 'sfz', 'accent', 'louder'],
      ['fermata', 'tenuto'],
    ],
    alike = (y: (typeof MARKS)[number]) => clash.some((c) => c.includes(x.mark) && c.includes(y.mark)),
    others = MARKS.filter((y) => y !== x && y.g <= g + 1 && !alike(y));
  return {
    kind: 'pick',
    topic: 'mark',
    ask:
      bar.length > 1
        ? t('What does the sign that goes with these notes tell you to do?')
        : t('What does the sign that goes with this note tell you to do?'),
    music: { bars: [bar], end: 'plain' },
    ...r.among({ text: t(x.means) }, texts(others.map((y) => t(y.means)))),
  };
};
const know: Make = (g, r) => {
  const x = r.one(FACTS.filter((y) => y.g === g || (y.g === g - 1 && r.dice() < 0.25)));
  return {
    kind: 'pick',
    topic: 'fact',
    ask: t(x.ask),
    ...r.among({ text: t(x.say[0]) }, texts(x.say.slice(1).map((s) => t(s)))),
    why: t(x.why),
  };
};
/** Which key it is, from its signature, or the other way round */
const keyOf: Make = (g, r) => {
  // The second course reads with two, and gives a name only to the keys of its scales: C, G and F
  const most = g < 3 ? 1 : KEYS[g],
    f = r.int(-most, most),
    low = g > 2 && r.dice() < 0.5,
    name = low ? minor : major,
    others = r.mix(
      [-3, -2, -1, 1, 2, 3]
        .map((d) => f + d)
        .filter((x) => Math.abs(x) <= Math.max(3, most) && Math.abs(x) < 8),
    ),
    // Without sharps or flats there is nothing drawn to ask about
    back = !f || r.dice() < 0.4,
    whyKey = low
      ? t('{0} shares its signature with {1}, three semitones higher.', minor(f), major(f))
      : f > 0
        ? t('With sharps, the tonic is a semitone above the last one: {0}.', altered(f).at(-1)!)
        : f < -1
          ? t('With flats, the tonic is the last but one: {0}.', altered(f).at(-2)!)
          : f
            ? t('One flat is F major: that one is learnt by heart.')
            : t('Without sharps or flats: C major, or A minor.');
  return back
    ? {
        kind: 'pick',
        topic: 'signature',
        ask: t('What key signature does {0} have?', name(f)),
        ...r.among({ text: signs(f) }, texts([...others, -f].map(signs))),
        why: whyKey,
      }
    : {
        kind: 'pick',
        topic: 'signature',
        ask: low
          ? t('Of which minor key is this the key signature?')
          : t('Of which major key is this the key signature?'),
        music: { bars: [[{ n: null, d: 4 }]], fifths: f, end: 'plain' },
        ...r.among({ text: name(f) }, texts(others.map(name))),
        why: whyKey,
      };
};
export const INTERVALS: [steps: number, semitones: number, name: string][] = [
  [1, 1, 'minor second'],
  [1, 2, 'major second'],
  [2, 3, 'minor third'],
  [2, 4, 'major third'],
  [3, 5, 'perfect fourth'],
  [3, 6, 'augmented fourth'],
  [4, 6, 'diminished fifth'],
  [4, 7, 'perfect fifth'],
  [5, 8, 'minor sixth'],
  [5, 9, 'major sixth'],
  [6, 10, 'minor seventh'],
  [6, 11, 'major seventh'],
  [7, 12, 'perfect octave'],
];
const SIZES = ['', 'a second', 'a third', 'a fourth', 'a fifth', 'a sixth', 'a seventh', 'an octave'];
/** The note at that distance above another, well spelt; null if it would need more than one sign */
const above = (x: Name, steps: number, semitones: number, most = 1): Name | null => {
  const y = at(row(x) + steps);
  y.alter = midiOf(x) + semitones - midiOf(y);
  return Math.abs(y.alter) > most ? null : y;
};
const interval: Make = (g, r) => {
  const x = at(r.int(row(of('C4')), row(of('C5'))), g > 3 && r.dice() < 0.5 ? r.one([1, -1]) : 0),
    // The diminished fifth comes with the triads
    known = INTERVALS.filter(([, , n]) => g > 3 || n !== 'diminished fifth'),
    [steps, semi, name] = r.one(known),
    y = above(x, steps, semi);
  if (!y) return null;
  // One after the other, as they are played: these are instruments of a single voice
  const music: Snippet = {
    bars: [
      [
        { n: spell(x), d: 2 },
        { n: spell(y), d: 2 },
      ],
    ],
    end: 'plain',
  };
  if (g < 3)
    return {
      kind: 'pick',
      topic: 'interval',
      ask: t('What interval is there between these two notes?'),
      music,
      ...r.among(
        { text: t(SIZES[steps]) },
        texts([1, 2, 3, -1, -2].flatMap((d) => (SIZES[steps + d] ? [t(SIZES[steps + d])] : []))),
      ),
      why: t(
        'Count the names, with both ends: {0}.',
        Array.from({ length: steps + 1 }, (_, i) => say(at(row(x) + i))).join(', '),
      ),
    };
  const near = known.filter(([s, , n]) => n !== name && Math.abs(s - steps) < 2).map(([, , n]) => t(n));
  return {
    kind: 'pick',
    topic: 'interval',
    ask: t('What is the full name of the interval between these two notes?'),
    music,
    ...r.among({ text: t(name) }, texts(near)),
    why: t('Counting names, {0}; counting semitones, {1}: {2}.', steps + 1, semi, t(name)),
  };
};
/** Those that are of use when playing: the names of the others serve for nothing */
const DEGREES: [number, string][] = [
  [3, 'subdominant'],
  [4, 'dominant'],
  [6, 'leading note'],
];
const SCALE = [0, 2, 4, 5, 7, 9, 11];
const tonicOf = (f: number, low = false): Name => {
  const n = (low ? MINORS : MAJORS)[f + 7];
  return { step: LETTERS.indexOf(n[0]), alter: n[1] === '♯' ? 1 : n[1] === '♭' ? -1 : 0, octave: 4 };
};
const degree: Make = (g, r) => {
  const most = KEYS[g] - (g > 4 ? 1 : 0),
    f = r.int(-most, most),
    [k, name] = r.one(DEGREES),
    x = above(tonicOf(f), k, SCALE[k], 2)!,
    others = [1, 2, 3, 4, 5, 6].filter((d) => d !== k).map((d) => say(above(tonicOf(f), d, SCALE[d], 2)!));
  return {
    kind: 'pick',
    topic: 'degree',
    ask: t('Which note is the {0} of {1}?', t(name), major(f)),
    ...r.among({ text: say(x) }, texts([...others, say({ ...x, alter: x.alter ? 0 : 1 })])),
    why: t(
      'It is degree {0} of the scale: {1}.',
      k + 1,
      SCALE.map((s, d) => say(above(tonicOf(f), d, s, 2)!)).join(', '),
    ),
  };
};
const relative: Make = (g, r) => {
  const most = Math.min(6, KEYS[g]),
    f = r.int(-most, most),
    up = r.dice() < 0.5,
    to = up ? major : minor,
    from = up ? minor : major;
  return {
    kind: 'pick',
    topic: 'relative',
    ask: t('Which key is the relative of {0}?', from(f)),
    ...r.among(
      { text: to(f) },
      texts([1, -1, 2, -2, 3, -3].filter((d) => Math.abs(f + d) < 8).map((d) => to(f + d))),
    ),
    why: t('They have the same key signature, and the minor one begins three semitones below.'),
  };
};
const CHORDS: [number, string, [number, number][]][] = [
  [
    3,
    'major',
    [
      [2, 4],
      [4, 7],
    ],
  ],
  [
    3,
    'minor',
    [
      [2, 3],
      [4, 7],
    ],
  ],
  [
    4,
    'diminished',
    [
      [2, 3],
      [4, 6],
    ],
  ],
  [
    4,
    'augmented',
    [
      [2, 4],
      [4, 8],
    ],
  ],
  [
    5,
    'dominant seventh',
    [
      [2, 4],
      [4, 7],
      [6, 10],
    ],
  ],
  [
    5,
    'diminished seventh',
    [
      [2, 3],
      [4, 6],
      [6, 9],
    ],
  ],
  [
    5,
    'major with a major seventh',
    [
      [2, 4],
      [4, 7],
      [6, 11],
    ],
  ],
];
/** A chord as it is played with one voice: note by note */
const arpeggio: Make = (g, r) => {
  const [, name, up] = r.one(CHORDS.filter(([k]) => k <= g)),
    x = at(r.int(row(of('C4')), row(of('G4'))), r.one([0, 0, 1, -1])),
    l = up.map(([s, d]) => above(x, s, d));
  if (l.some((y) => !y)) return null;
  return {
    kind: 'pick',
    topic: 'arpeggio',
    ask: t('What kind of chord is this, note by note?'),
    music: { bars: [[x, ...(l as Name[])].map((y) => ({ n: spell(y), d: 1 }))], end: 'plain' },
    ...r.among(
      { text: t(name) },
      texts(CHORDS.filter(([k, n]) => n !== name && k <= Math.max(4, g)).map(([, n]) => t(n))),
    ),
    why: t('Semitones from its first note to each of the others: {0}.', up.map(([, d]) => d).join(', ')),
  };
};
export const THEORY: Subject = {
  id: 'theory',
  name: 'Theory',
  says: 'Signs and words of the score, scales, intervals and forms',
  by: { word, mark, fact: know, signature: keyOf, interval, degree, relative, arpeggio, fits },
  plan: {
    1: [
      [know, 4],
      [word, 2],
      [mark, 2],
      [fits, 2],
    ],
    2: [
      [know, 2],
      [word, 3],
      [mark, 2],
      [keyOf, 1],
      [interval, 1],
      [fits, 1],
    ],
    3: [
      [know, 3],
      [word, 2],
      [mark, 1],
      [keyOf, 2],
      [interval, 1],
      [degree, 1],
    ],
    4: [
      [know, 2],
      [word, 2],
      [mark, 1],
      [keyOf, 1],
      [interval, 1],
      [degree, 1],
      [arpeggio, 1],
      [relative, 1],
    ],
    5: [
      [know, 4],
      [word, 1],
      [keyOf, 1],
      [interval, 1],
      [degree, 1],
      [arpeggio, 1],
      [relative, 1],
    ],
  },
};
