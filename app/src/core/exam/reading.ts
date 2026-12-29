import { t, tone } from '../i18n';
import { midiOf, signature, spell, type Name, type Sign, type Snippet } from '../snippet';
import { altered, at, KEYS, of, only, reach, row, say } from './notes';
import { texts, type Grade, type Luck, type Make, type Subject } from './question';

const why = (x: Name) => {
  const k = row(x) - row(of('E4'));
  if (k < 0 || k > 8)
    return t(
      'It is out of the staff: count up or down from the nearest line, one name for each line and each space.',
    );
  return k % 2
    ? t('The spaces, from below: {0}.', ['F', 'A', 'C', 'E'].map(tone).join(', '))
    : t('The lines, from below: {0}.', ['E', 'G', 'B', 'D', 'F'].map(tone).join(', '));
};
const nameIt: Make = (g, r) => {
  const [lo, hi] = reach(g, r),
    x = at(r.int(g > 3 ? Math.max(lo, row(of('F5'))) : lo, hi)),
    near = [1, -1, 2, -2, 3].map((d) => say(at(row(x) + d)));
  return {
    kind: 'pick',
    topic: 'name',
    ask: t('Which note is this?'),
    music: only(x),
    ...r.among({ text: say(x) }, texts(near)),
    why: why(x),
  };
};
const findIt: Make = (g, r) => {
  const [lo, hi] = reach(g, r),
    x = at(r.int(lo, hi)),
    others = [1, -1, 2, -2, 3, -3].map((d) => row(x) + d).filter((k) => k >= lo && k <= hi);
  return {
    kind: 'pick',
    topic: 'find',
    ask: t('On which staff is {0} written?', say(x)),
    ...r.among(
      { music: only(x) },
      others.map((k) => ({ music: only(at(k)) })),
    ),
    why: why(x),
  };
};
const inKey: Make = (g, r) => {
  const n = r.int(1, KEYS[g]),
    fifths = r.dice() < 0.5 ? n : -n,
    [lo, hi] = reach(g, r),
    all = Array.from({ length: hi - lo + 1 }, (_, i) => at(lo + i)),
    touched = all.filter((x) => signature(fifths, x.step)),
    x = { ...(r.dice() < 0.75 ? r.one(touched) : r.one(all)) };
  x.alter = signature(fifths, x.step);
  const others = [-1, 0, 1]
    .filter((d) => d !== x.alter)
    .map((alter) => say({ ...x, alter }))
    .concat(say(at(row(x) + 1)));
  return {
    kind: 'pick',
    topic: 'key',
    ask: t('Which note is this? Look at the key signature first.'),
    music: only(x, { fifths }),
    ...r.among({ text: say(x) }, texts(others)),
    why: x.alter
      ? t(
          'With this key signature these notes are always played so, high or low: {0}.',
          altered(fifths).join(', '),
        )
      : t('With this key signature only these notes are altered: {0}.', altered(fifths).join(', ')),
  };
};
/** An accidental and how far it goes */
const lasts: Make = (g, r) => {
  const [lo, hi] = reach(g, r),
    k = r.int(lo + 1, hi - 1),
    alter = r.dice() < 0.5 ? 1 : -1,
    x = at(k, alter),
    after = r.dice() < 0.5,
    q = (y: Name): Sign => ({ n: spell(y), d: 1 }),
    last = after ? at(k) : x,
    bars = after
      ? [[q(x), q(at(k + 1)), q(x), q(at(k - 1))], [{ n: spell(last), d: 4 }]]
      : [[q(x), q(at(k + 1)), q(at(k - 1)), q(last)]];
  return {
    kind: 'pick',
    topic: 'lasts',
    ask: t('Which note is the last one? Mind the sharps and flats that came before.'),
    music: { bars, meter: [4, 4], end: 'plain' },
    ...r.among(
      { text: say(last) },
      texts([say(at(k, after ? alter : 0)), say(at(k, -alter)), say(at(k + 1))]),
    ),
    why: after
      ? t('An accidental only lasts until the bar line: in the next bar it is over.')
      : t('An accidental lasts until the end of the bar, though it is not written again.'),
  };
};
/** A few notes in a row that go somewhere */
function tune(g: Grade, r: Luck, long: number): Name[] {
  const [lo, hi] = [reach(g, r)[0], Math.min(reach(g, r)[1], row(of(g < 4 ? 'G5' : 'D6')))],
    leap = Math.min(4, g + 1);
  let k = r.int(lo + 2, hi - 2);
  const l = [k];
  while (l.length < long) {
    const d = r.dice() < 0.6 ? 1 : r.int(2, leap),
      to = k + (r.dice() < 0.5 ? d : -d);
    if (to < lo || to > hi) continue;
    l.push((k = to));
  }
  return l.map((x) => at(x));
}
const line = (l: Name[]): Snippet => ({ bars: [l.map((x) => ({ n: spell(x), d: 1 }))], end: 'plain' });
/** The same with one or two notes moved */
const moved = (l: Name[], r: Luck): Name[] => {
  const i = r.int(1, l.length - 1),
    d = r.one([1, -1, 2, -2]);
  return l.map((x, k) => (k === i ? at(row(x) + d) : x));
};
const wordsOf: Make = (g, r) => {
  const l = tune(g, r, g < 3 ? 3 : 4);
  return {
    kind: 'pick',
    topic: 'words',
    ask: t('Where are these notes written: {0}?', l.map(say).join(' · ')),
    ...r.among(
      { music: line(l) },
      Array.from({ length: 12 }, () => ({ music: line(moved(l, r)) })),
      2,
    ),
    why: t('Compare them note by note, and leave out each one as soon as it does not match.'),
  };
};
/** Several in a row, as they are read when playing. From the third grade on, with a key signature */
const inOrder: Make = (g, r) => {
  const f = g < 3 ? 0 : r.int(1, KEYS[g]) * (r.dice() < 0.5 ? 1 : -1),
    /** as the signature leaves them: without it the engraver would write a natural before each one */ keyed =
      (x: Name[]) => x.map((y) => ({ ...y, alter: signature(f, y.step) })),
    l = tune(g, r, g < 3 ? 4 : 5),
    names = (x: Name[]) => keyed(x).map(say).join(' · ');
  return {
    kind: 'pick',
    topic: 'order',
    ask: t('How do you read these notes, in order?'),
    music: { ...line(keyed(l)), ...(f ? { fifths: f } : {}) },
    ...r.among({ text: names(l) }, texts(Array.from({ length: 16 }, () => names(moved(l, r))))),
    why: f
      ? t(
          'With this key signature these notes are always played so, high or low: {0}.',
          altered(f).join(', '),
        )
      : t('Find the first one, and go from it by steps and leaps: it is faster than reading each one.'),
  };
};
const byEar: Make = (g, r) => {
  const l = tune(g < 4 ? 2 : 3, r, Math.min(6, g + 2));
  return {
    kind: 'pick',
    topic: 'ear',
    ask: t('Listen. Which of these is being played?'),
    heard: {
      bpm: 84,
      notes: l.map((x, i): [number, number, number] => [i, i === l.length - 1 ? 2 : 1, midiOf(x)]),
    },
    ...r.among(
      { music: line(l) },
      Array.from({ length: 16 }, () => ({ music: line(moved(l, r)) })),
      2,
    ),
    why: t('Follow it with a finger: does it go up or down, by step or by leap?'),
  };
};
const twins: Make = (g, r) => {
  const x = r.one(
      [
        'F#5',
        'Bb4',
        'C#5',
        'Eb5',
        'G#4',
        'E#4',
        'B#4',
        'Cb5',
        'Fb5',
        'F##4',
        'C##5',
        'Bbb4',
        'Ebb5',
        'Db5',
        'A#4',
        'Gb5',
      ]
        // The double ones are of the last course
        .filter((n) => g > 4 || !/##|bb/.test(n))
        .map(of),
    ),
    m = midiOf(x),
    of12 = (y: Name) => ((midiOf(y) % 12) + 12) % 12,
    all = [0, 1, 2, 3, 4, 5, 6].flatMap((step) =>
      [-1, 0, 1].map((alter): Name => ({ step, alter, octave: 4 })),
    ),
    right = r.one(all.filter((y) => of12(y) === m % 12 && y.step !== x.step)),
    wrong = all.filter((y) => of12(y) !== m % 12 && Math.abs(y.step - x.step) < 3);
  return {
    kind: 'pick',
    topic: 'twins',
    ask: t('Which other note sounds the same as this one?'),
    music: only(x),
    ...r.among({ text: say(right) }, texts(wrong.map(say))),
    why: t('It is one sound with two names. Which one is written depends on the scale of the piece.'),
  };
};

export const READING: Subject = {
  id: 'reading',
  name: 'Reading',
  says: 'Notes on the staff, key signatures and accidentals, and following with the eyes what is heard',
  by: {
    name: nameIt,
    find: findIt,
    key: inKey,
    lasts,
    words: wordsOf,
    order: inOrder,
    ear: byEar,
    twins,
  },
  plan: {
    1: [
      [nameIt, 3],
      [findIt, 2],
      [inOrder, 2],
      [wordsOf, 1],
      [byEar, 2],
    ],
    2: [
      [nameIt, 2],
      [findIt, 1],
      [inOrder, 2],
      [inKey, 2],
      [wordsOf, 1],
      [byEar, 2],
    ],
    3: [
      [nameIt, 1],
      [inOrder, 3],
      [inKey, 2],
      [lasts, 1],
      [wordsOf, 1],
      [byEar, 2],
    ],
    4: [
      [nameIt, 2],
      [inOrder, 3],
      [inKey, 1],
      [lasts, 1],
      [findIt, 1],
      [byEar, 2],
    ],
    5: [
      [nameIt, 2],
      [inOrder, 3],
      [lasts, 1],
      [twins, 2],
      [byEar, 2],
    ],
  },
};
