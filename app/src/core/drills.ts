import type { PieceInfo } from './types';

/*
 * Exercises written on the spot, from a rule: recipe -> score and card, like those of any other piece. Nothing is stored, and the recipe is
 * the id (`x.thirds.A.major.2.slur2`), so what an id means can never change: a rule that has to say something else gets a new name.
 */
export const FAMILIES = ['sound', 'scales', 'arpeggios', 'patterns', 'tongue'] as const;
export type Family = (typeof FAMILIES)[number];
export type Kind = keyof typeof KINDS;
export type Mode = keyof typeof MODES;
/** the first five notes, one octave, two, or as much of the flute as the scale allows */
export type Span = '5' | '1' | '2' | '3';
export type Art = (typeof FOURS)[number] | (typeof THREES)[number] | 'all';
export interface Recipe {
  kind: Kind;
  key: string;
  mode: Mode;
  span: Span;
  art: Art;
}

/** Ways of tonguing groups of four notes, and of three */
const FOURS = ['tongued', 'legato', 'slur2', 'three1', 'one3', 'two2', 'off', 'staccato', 'double'] as const,
  THREES = ['tongued', 'legato', 'slur3', 'two1', 'one2', 'staccato'] as const,
  /** the ones that the articulation exercise goes through, a phrase each */
  ROUND: Art[] = ['tongued', 'slur2', 'three1', 'one3', 'two2', 'off', 'staccato', 'double'];

const MAJOR = ['Cb', 'Gb', 'Db', 'Ab', 'Eb', 'Bb', 'F', 'C', 'G', 'D', 'A', 'E', 'B', 'Fs', 'Cs'],
  MINOR = ['Ab', 'Eb', 'Bb', 'F', 'C', 'G', 'D', 'A', 'E', 'B', 'Fs', 'Cs', 'Gs', 'Ds', 'As'],
  /** without a signature: from any of the twelve notes */
  ANY = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Fs', 'G', 'Ab', 'A', 'Bb', 'B'];

/** A degree of the key (0 is the tonic) and what is added to the signature: a raised seventh is [6, 1] */
type Tone = [degree: number, add: number];
const plain = (...d: number[]): Tone[] => d.map((x) => [x, 0]);
interface ModeRule {
  keys: string[];
  minor?: boolean;
  /** in one octave, going up */ up?: Tone[];
  /** if it comes down in another way */ down?: Tone[];
  /** without a key: semitones from one note to the next */ step?: number;
  /** a chord, which rests on the tonic when it is over */ chord?: boolean;
}
const SEVEN = plain(0, 1, 2, 3, 4, 5, 6);
export const MODES = {
  major: { keys: MAJOR, up: SEVEN },
  minor: { keys: MINOR, minor: true, up: SEVEN },
  harmonic: { keys: MINOR, minor: true, up: [...plain(0, 1, 2, 3, 4, 5), [6, 1]] },
  melodic: { keys: MINOR, minor: true, up: [...plain(0, 1, 2, 3, 4), [5, 1], [6, 1]], down: SEVEN },
  chromatic: { keys: ANY, step: 1 },
  pentatonic: { keys: MAJOR, up: plain(0, 1, 2, 4, 5) },
  minorpent: { keys: MINOR, minor: true, up: plain(0, 2, 3, 4, 6) },
  // The blue note leads to its neighbour: a raised fourth going up, a lowered fifth coming down
  blues: {
    keys: MINOR,
    minor: true,
    up: [...plain(0, 2, 3), [3, 1], ...plain(4, 6)],
    down: [...plain(0, 2, 3), [4, -1], ...plain(4, 6)],
  },
  whole: { keys: ANY, step: 2 },
  dom7: { keys: MAJOR, up: plain(4, 6, 8, 10), chord: true },
  dim7: { keys: MINOR, minor: true, up: [[6, 1], ...plain(8, 10, 12)], chord: true },
} satisfies Record<string, ModeRule>;

interface KindRule {
  family: Family;
  modes: Mode[];
  spans: Span[];
  arts: readonly Art[];
  /** [beats in a bar, value of each]. 6/8 goes in groups of three, the rest in groups of four */ meter: [
    number,
    number,
  ];
  /** pulses a minute, for each span */ tempo: Partial<Record<Span, number>>;
  /** what a pattern does on each degree: steps from it, going up and coming down */ up?: number[];
  down?: number[];
  /** harder than its notes say, in points of `level` */ extra?: number;
}
const HELD: Mode[] = ['major', 'minor'],
  KEYS: Mode[] = ['major', 'minor', 'harmonic', 'melodic'],
  SCALE: Mode[] = [...KEYS, 'chromatic', 'pentatonic', 'minorpent', 'blues', 'whole'],
  CHORDS: Mode[] = ['major', 'minor', 'dom7', 'dim7'];
const pattern = (up: number[], down: number[], more: Partial<KindRule> = {}): KindRule => ({
  family: 'patterns',
  modes: KEYS,
  spans: ['1', '2'],
  arts: FOURS,
  meter: [4, 4],
  tempo: { 1: 72, 2: 88 },
  up,
  down,
  ...more,
});
export const KINDS = {
  long: {
    family: 'sound',
    modes: HELD,
    spans: ['5', '1', '2'],
    arts: ['tongued'],
    meter: [4, 4],
    tempo: { 5: 60, 1: 60, 2: 60 },
  },
  swell: {
    family: 'sound',
    modes: HELD,
    spans: ['5', '1', '2'],
    arts: ['tongued'],
    meter: [4, 4],
    tempo: { 5: 66, 1: 60, 2: 60 },
    extra: 1,
  },
  semitones: {
    family: 'sound',
    modes: ['chromatic'],
    spans: ['5', '1'],
    arts: ['legato'],
    meter: [4, 4],
    tempo: { 5: 72, 1: 72 },
  },
  octaves: {
    family: 'sound',
    modes: HELD,
    spans: ['5', '1'],
    arts: ['legato'],
    meter: [4, 4],
    tempo: { 5: 72, 1: 72 },
    extra: 0.5,
  },
  scale: {
    family: 'scales',
    modes: SCALE,
    spans: ['5', '1', '2', '3'],
    arts: FOURS,
    meter: [4, 4],
    tempo: { 5: 72, 1: 76, 2: 92, 3: 108 },
  },
  arpeggio: {
    family: 'arpeggios',
    modes: CHORDS,
    spans: ['1', '2', '3'],
    arts: FOURS,
    meter: [4, 4],
    tempo: { 1: 72, 2: 84, 3: 96 },
  },
  broken: {
    family: 'arpeggios',
    modes: CHORDS,
    spans: ['1', '2'],
    arts: THREES,
    meter: [6, 8],
    tempo: { 1: 50, 2: 58 },
    up: [0, 1, 2],
    down: [2, 1, 0],
  },
  thirds: pattern([0, 2], [2, 0]),
  fourths: pattern([0, 3], [3, 0]),
  sixths: pattern([0, 5], [5, 0]),
  threes: pattern([0, 1, 2], [2, 1, 0], { arts: THREES, meter: [6, 8], tempo: { 1: 50, 2: 60 } }),
  fours: pattern([0, 1, 2, 3], [3, 2, 1, 0]),
  fives: pattern([0, 1, 2, 3, 4], [4, 3, 2, 1, 0], { meter: [3, 4], tempo: { 1: 80, 2: 96 } }),
  turns: pattern([0, 1, 2, 1], [2, 1, 0, 1], {
    family: 'tongue',
    arts: ['all', ...FOURS],
    meter: [2, 4],
    tempo: { 1: 52, 2: 60 },
  }),
} satisfies Record<string, KindRule>;

const kindOf = (r: Recipe): KindRule => KINDS[r.kind],
  modeOf = (r: Recipe): ModeRule => MODES[r.mode];

/* ── What can be asked for ───────────────────────────── */
export const spansOf = (kind: Kind, mode: Mode): Span[] =>
  (KINDS[kind] as KindRule).spans.filter((s) => s !== '5' || kind !== 'scale' || KEYS.includes(mode));
/** The chords of four notes go in groups of four, also when they are broken */
export const artsOf = (kind: Kind, mode: Mode): readonly Art[] =>
  kind === 'broken' && (MODES[mode] as ModeRule).chord ? FOURS : KINDS[kind].arts;
export const keysOf = (mode: Mode): string[] => MODES[mode].keys;

const HEAD = 'x.';
export const isDrill = (id: string) => id.startsWith(HEAD);
export const write = (r: Recipe) => HEAD + [r.kind, r.key, r.mode, r.span, r.art].join('.');
/** null if nobody could have written that */
export function read(id: string): Recipe | null {
  const [x, kind, key, mode, span, art, more] = id.split('.') as [
    string,
    Kind,
    string,
    Mode,
    Span,
    Art,
    string,
  ];
  return x === 'x' &&
    more === undefined &&
    Object.hasOwn(KINDS, kind) &&
    (KINDS[kind].modes as Mode[]).includes(mode) &&
    keysOf(mode).includes(key) &&
    spansOf(kind, mode).includes(span) &&
    artsOf(kind, mode).includes(art)
    ? { kind, key, mode, span, art }
    : null;
}
/** Every one there is */
export const everyDrill = (): Recipe[] =>
  (Object.keys(KINDS) as Kind[]).flatMap((kind) =>
    (KINDS[kind].modes as Mode[]).flatMap((mode) =>
      keysOf(mode).flatMap((key) =>
        spansOf(kind, mode).flatMap((span) =>
          artsOf(kind, mode).map((art) => ({ kind, key, mode, span, art })),
        ),
      ),
    ),
  );

/* ── Notes ───────────────────────────────────────────── */
export interface Pitch {
  /** 0 is C */ step: number;
  alter: number;
  octave: number;
  midi: number;
}
const WHITE = [0, 2, 4, 5, 7, 9, 11],
  /** the order in which sharps arrive; flats, the other way round */ SHARPS = [3, 0, 4, 1, 5, 2, 6],
  LOW = 60,
  HIGH = 96;
const pitch = (diatonic: number, alter: number): Pitch => {
  const step = ((diatonic % 7) + 7) % 7,
    octave = Math.floor(diatonic / 7);
  return { step, alter, octave, midi: 12 * (octave + 1) + WHITE[step] + alter };
};
const spelt = (key: string): [step: number, alter: number] => [
  'CDEFGAB'.indexOf(key[0]),
  key[1] === 's' ? 1 : key[1] === 'b' ? -1 : 0,
];
/** Sharps in the signature, or flats if it is negative */
export function fifths(key: string, minor = false): number {
  const [step, alter] = spelt(key);
  return SHARPS.indexOf(step) - 1 + 7 * alter - (minor ? 3 : 0);
}
const signature = (n: number, step: number) =>
  n > 0 ? +(SHARPS.indexOf(step) < n) : -+(SHARPS.indexOf(step) >= 7 + n);

/** The notes of a scale or of a chord one after another, as far as one likes: 0 is where it begins */
interface Ladder {
  at(i: number, up?: boolean): Pitch;
  /** how many in an octave */ size: number;
}
/** With a key: the note that is `degree` steps above its tonic */
const inKey = (key: string, sharps: number, octave: number) => (degree: number, add: number) => {
  const d = octave * 7 + spelt(key)[0] + degree;
  return pitch(d, signature(sharps, ((d % 7) + 7) % 7) + add);
};
/** Never a double sharp for a blue note if there is a simpler name for it */
const blue = (note: ReturnType<typeof inKey>, degree: number, add: number) => {
  const p = note(degree, add);
  return Math.abs(p.alter) < 2 ? p : note(degree + Math.sign(add), -add);
};
/** Without a key: sharps going up and flats coming down; in the whole-tone scale, those of its first note */
function freely(key: string, octave: number, step: number): Ladder {
  const [s, a] = spelt(key),
    tonic = pitch(octave * 7 + s, a);
  const flat = [0, -1, 1, -1, 2, 3, -1, 4, -1, 5, -1, 6],
    side = /b/.test(key);
  return {
    size: 12 / step,
    at(i, up = true) {
      const m = tonic.midi + i * step,
        c = ((m % 12) + 12) % 12,
        o = Math.floor(m / 12) - 1;
      if ((m - tonic.midi) % 12 === 0) return pitch(tonic.octave * 7 + s + ((m - tonic.midi) / 12) * 7, a);
      const w = flat[c];
      if (w >= 0 && WHITE[w] === c) return pitch(o * 7 + w, 0);
      const flats = step === 2 ? side : !up,
        low = WHITE.indexOf(c - 1);
      return flats ? pitch(o * 7 + low + 1, -1) : pitch(o * 7 + low, 1);
    },
  };
}
function ladder(key: string, rule: ModeRule, tones: Tone[], octave: number): Ladder {
  const note = inKey(key, fifths(key, rule.minor), octave),
    n = tones.length,
    back = rule.down ?? tones;
  return {
    size: n,
    at(i, up = true) {
      const [d, add] = (up ? tones : back)[((i % n) + n) % n],
        k = d + 7 * Math.floor(i / n);
      return Math.abs(add) && rule === MODES.blues ? blue(note, k, add) : note(k, add);
    },
  };
}
/** From the lowest place that is comfortable */
function placed(low: number, make: (octave: number) => Ladder): [Ladder, octave: number] {
  for (let o = 3; ; o++) {
    const l = make(o);
    if (l.at(0).midi >= low) return [l, o];
  }
}

/* ── The page ────────────────────────────────────────── */
/** Lengths are in semiquavers */
export interface Note {
  p: Pitch | null;
  d: number;
  slur?: 'start' | 'stop';
  dot?: boolean;
  tie?: 'start' | 'stop';
  breath?: boolean;
  /** t or k */ says?: string;
  loud?: 'p' | 'mf' | 'f';
  /** begins or ends growing (+1) or dying away (-1) */ wedge?: number;
  /** how long a group is: the notes in it share a beam */ group?: number;
}
export interface Bar {
  notes: Note[];
  /** double line after it */ close?: boolean;
}
type Run = [Pitch, number][];

class Page {
  bars: Bar[] = [];
  /** of a bar */ readonly length: number;
  /** notes in each group */ readonly group: number;
  private bpm: number;
  /** seconds since the last breath */ private air = 0;
  constructor(length: number, group: number, bpm: number) {
    this.length = length;
    this.group = group;
    this.bpm = bpm;
  }
  private get bar() {
    return (this.length * 15) / this.bpm;
  }
  get seconds() {
    return this.bars.length * this.bar;
  }
  /** Notes one after another that end on a longer one, which fills its bar. It begins and ends with a bar, so whatever goes on in there fits. */
  phrase(run: Run, land: Pitch, art: Art, loud?: Note['loud']) {
    const unit = run[0][1],
      all: Bar[] = [];
    let left = this.length,
      bar: Note[] = [];
    const push = (p: Pitch, d: number) => {
      bar.push({ p, d });
      left -= d;
      if (left > 0) return;
      all.push({ notes: bar });
      bar = [];
      left = this.length;
    };
    for (const [p, d] of run) push(p, d);
    push(land, left);
    let k = 0;
    for (const { notes } of all) {
      notes[0].group = this.group * unit;
      tongued(notes, art, unit, this.group);
      if (art === 'double') for (const n of notes) if (n.d === unit) n.says = 'tk'[k++ % 2];
    }
    if (loud) all[0].notes[0].loud = loud;
    this.breathe(all);
    this.bars.push(...all);
  }
  /** One every ten seconds at the most, always where a bar ends and never just before the note where the phrase rests */
  private breathe(all: Bar[]) {
    const each = Math.ceil(all.length / Math.ceil((all.length * this.bar) / 10));
    all.forEach((b, i) => {
      this.air += this.bar;
      const next = all[i + 1];
      if (next ? (i + 1) % each || next.notes.length === 1 : this.air < 4) return;
      b.notes.at(-1)!.breath = true;
      this.air = 0;
    });
  }
  /** What follows is something else */
  rule() {
    this.bars.at(-1)!.close = true;
  }
  /** It is over: the last note is a long one, if need be into one more bar */
  hold() {
    const n = this.bars.at(-1)!.notes.at(-1)!;
    delete n.breath;
    if (n.d >= 12) return;
    n.tie = 'start';
    this.bars.push({ notes: [{ p: n.p, d: this.length, tie: 'stop' }] });
  }
}

/** Slurs and dots of one bar. No slur leaves its bar, and none is made with a single note. */
function tongued(notes: Note[], art: Art, unit: number, group: number) {
  const slur = (l: Note[]) => {
      if (l.length < 2) return;
      l[0].slur = 'start';
      l.at(-1)!.slur = 'stop';
    },
    dot = (l: Note[]) => {
      for (const n of l) if (n.d === unit) n.dot = true;
    };
  if (art === 'legato') return slur(notes);
  if (art === 'staccato') return dot(notes);
  if (art === 'off') {
    for (let i = 1; i < notes.length - 1; i += 2) slur(notes.slice(i, i + 2));
    return;
  }
  const groups: Note[][] = [];
  let at = 0;
  for (const n of notes) {
    (groups[Math.floor(at / (group * unit))] ??= []).push(n);
    at += n.d;
  }
  for (const g of groups.filter(Boolean)) {
    if (art === 'slur2') for (let i = 0; i < g.length; i += 2) slur(g.slice(i, i + 2));
    else if (art === 'slur3') slur(g);
    else if (art === 'three1') {
      slur(g.slice(0, 3));
      dot(g.slice(3));
    } else if (art === 'one3' || art === 'one2') {
      if (g.length > 1) dot(g.slice(0, 1));
      slur(g.slice(1));
    } else if (art === 'two2' || art === 'two1') {
      slur(g.slice(0, 2));
      dot(g.slice(2));
    }
  }
}

/* ── The exercises ───────────────────────────────────── */
/** Seconds that are worth picking the flute up for, without the ending */
const ENOUGH = 26,
  seq = (a: number, b: number) =>
    Array.from({ length: Math.abs(b - a) + 1 }, (_, i) => a + Math.sign(b - a) * i),
  /** A scale turns round on a note of the chord of the key; the others, anywhere */
  rests = (l: Ladder, i: number) => l.size !== 7 || [0, 2, 4].includes(((i % 7) + 7) % 7);

/** 6/8 for what goes in groups of three; a chord of four notes never does */
const meterOf = (r: Recipe): [number, number] => (modeOf(r).chord ? [4, 4] : kindOf(r).meter);
/** Quarters a minute */
export const tempo = (r: Recipe) =>
  modeOf(r).chord
    ? KINDS.arpeggio.tempo[r.span as '1']
    : kindOf(r).tempo[r.span]! * (meterOf(r)[1] === 8 ? 1.5 : 1);

function compose(r: Recipe): Page {
  const kind = kindOf(r),
    rule = modeOf(r),
    [beats, value] = meterOf(r),
    page = new Page((beats * 16) / value, value === 8 ? 3 : 4, tempo(r)),
    octaves = r.span === '5' ? 0 : +r.span,
    tones = kind.family === 'arpeggios' && !rule.chord ? plain(0, 2, 4) : rule.up!,
    low = r.kind === 'octaves' || octaves > 1 ? LOW : octaves ? 62 : 65,
    [notes, octave] = placed(low, (o) =>
      rule.step ? freely(r.key, o, rule.step) : ladder(r.key, rule, tones, o),
    );
  if (kind.family === 'sound') return sound(r, page, notes);

  const top = octaves * notes.size,
    /** a chord of four notes comes to rest on the tonic, next to it */
    home = rule.chord ? inKey(r.key, fifths(r.key, rule.minor), octave)(7, 0) : notes.at(0),
    /** through those steps, on the way to `to` */
    path = (l: number[], to: number, d = 2): Run => l.map((i, k) => [notes.at(i, (l[k + 1] ?? to) > i), d]);

  if (kind.up) {
    const up = rule.chord ? [0, 1, 2, 3] : kind.up,
      down = rule.chord ? [3, 2, 1, 0] : kind.down!,
      unit = r.kind === 'turns' ? 1 : 2,
      cell = (i: number, steps: number[], rising: boolean): Run =>
        steps.map((s, k) => [notes.at(i + s, rising), k === 4 ? 2 * unit : unit]);
    let turn = top;
    while (!rests(notes, turn) || notes.at(turn - 1 + Math.max(...up)).midi > HIGH) turn--;
    const there = seq(0, turn - 1).flatMap((i) => cell(i, up, true)),
      back = seq(turn - 1, 1).flatMap((i) => cell(i, down, false)),
      both = (art: Art, art2: Art, loud?: Note['loud']) => {
        page.phrase(there, notes.at(turn), art, loud);
        page.phrase(back, home, art2);
      };
    if (r.art === 'all')
      for (let k = 0; k < ROUND.length; k += 2) both(ROUND[k], ROUND[k + 1], k ? undefined : 'mf');
    else {
      both(r.art, r.art, 'mf');
      if (page.seconds < ENOUGH) both(r.art, r.art, 'p');
    }
  } else if (octaves === 3) {
    // Up to the highest note that the flute has, down to the lowest, and home
    let high = 0,
      deep = 0;
    for (let i = 0; notes.at(i).midi <= HIGH; i++) if (rests(notes, i)) high = i;
    for (let i = 0; notes.at(i).midi >= LOW; i--) if (rests(notes, i)) deep = i;
    const before = rule.chord ? 1 : -1, // what leads to the tonic
      way = [...seq(0, high), ...seq(high, deep || 1).slice(1), ...(deep ? seq(deep, before).slice(1) : [])];
    for (const loud of ['f', 'p', 'mf'] as const)
      if (loud !== 'mf' || page.seconds < ENOUGH) page.phrase(path(way, 0), home, r.art, loud);
  } else {
    const n = top || 4,
      over = [...seq(0, n), ...seq(n, 1).slice(1)],
      under = [...seq(n, 0), ...seq(0, n - 1).slice(1)],
      quick = r.art === 'double' || r.art === 'off' || notes.size === 12,
      fromTop = () => page.phrase(path(under, n), notes.at(n), r.art);
    if (octaves < 2 && !quick) {
      page.phrase(path(over, 0, 4), home, r.art, 'mf');
      page.rule();
    }
    page.phrase(path(over, 0), home, r.art, 'f');
    if (octaves && !rule.chord) fromTop();
    page.phrase(path(over, 0), home, r.art, 'p');
    if (page.seconds < ENOUGH) {
      if (rule.chord || !octaves) page.phrase(path(over, 0), home, r.art, 'mf');
      else fromTop();
    }
  }
  if (rule.step) page.hold();
  else {
    page.rule();
    ending(r, page, ladder(r.key, rule, plain(0, 2, 4), octave), rule.chord ? 3 : 0);
  }
  return page;
}

/** The chord of the key, broadening until its tonic */
function ending(r: Recipe, page: Page, triad: Ladder, from: number) {
  const run = (d: number, ...l: number[]): Run => l.map((i) => [triad.at(from + i), d]);
  const last: Run =
    r.span === '5' || from
      ? run(4, 0, 1, 2, 1)
      : page.group === 3
        ? run(2, 0, 1, 2, 3, 2, 1)
        : page.length === 12
          ? run(4, 0, 1, 2, 3, 2, 1)
          : page.length === 8
            ? [...run(2, 0, 1, 2, 3), ...run(4, 2, 1)]
            : r.span === '2'
              ? [...run(2, 0, 1, 2, 3, 4, 5, 6, 5), ...run(4, 4, 3, 2, 1)]
              : [...run(4, 0, 1, 2, 3), ...run(8, 2, 1)];
  page.phrase(
    last,
    triad.at(from),
    ['tongued', 'staccato', 'double'].includes(r.art) ? 'tongued' : 'legato',
    'mf',
  );
  page.hold();
}

/** Long tones: few notes, and time to listen to them */
function sound(r: Recipe, page: Page, notes: Ladder): Page {
  const n = r.span === '5' ? 4 : +r.span * notes.size,
    bar = (...l: Note[]) => page.bars.push({ notes: l }),
    rest = (d: number): Note => ({ p: null, d });
  if (r.kind === 'semitones') {
    // Down a semitone and back, so that nobody notices the change of finger; and then the same from the lower note
    for (let i = r.span === '5' ? 7 : 12; i > 0; i--) {
      const p = notes.at(i, false);
      bar({ p, d: 8, slur: 'start' }, { p: notes.at(i - 1, false), d: 8 });
      bar({ p, d: 12, slur: 'stop' }, rest(4));
    }
    bar({ p: notes.at(0), d: 16, tie: 'start' });
    bar({ p: notes.at(0), d: 16, tie: 'stop' });
  } else if (r.kind === 'octaves') {
    for (let i = n; i >= 0; i--) {
      const p = notes.at(i, false);
      bar({ p, d: 8, slur: 'start' }, { p: notes.at(i + notes.size, false), d: 8 });
      if (i) bar({ p, d: 12, slur: 'stop' }, rest(4));
      else bar({ p, d: 16, slur: 'stop' });
    }
  } else {
    // From the middle outwards, one step further each time, and home at last
    const mid = n === 4 ? 2 : n === 7 ? 4 : 7,
      far = (i: number) => (i ? Math.abs(i - mid) : 99);
    const order = seq(0, n).sort((a, b) => far(a) - far(b) || b - a);
    if (n === 4 && r.kind === 'long') order.push(...order); // five short ones are soon over
    for (const [k, i] of order.entries()) {
      const p = notes.at(i);
      if (r.kind === 'swell') {
        bar({ p, d: 16, tie: 'start', loud: 'p', wedge: 1 });
        if (i) bar({ p, d: 12, tie: 'stop', wedge: -1 }, rest(4));
        else bar({ p, d: 16, tie: 'stop', wedge: -1 });
      } else if (n === 4) {
        if (k < order.length - 1) bar({ p, d: 12, ...(k === 5 && { loud: 'p' }) }, rest(4));
        else bar({ p, d: 16 });
      } else {
        bar({ p, d: 16, tie: 'start' });
        if (i) bar({ p, d: 8, tie: 'stop' }, rest(8));
        else bar({ p, d: 16, tie: 'stop' });
      }
    }
  }
  page.bars[0].notes[0].loud ??= 'mf';
  return page;
}

/* ── Written down ────────────────────────────────────── */
const SIGNS: Record<string, string> = {
    '-2': 'flat-flat',
    '-1': 'flat',
    0: 'natural',
    1: 'sharp',
    2: 'double-sharp',
  },
  SHAPES: Record<number, [type: string, dots: number]> = {
    1: ['16th', 0],
    2: ['eighth', 0],
    3: ['eighth', 1],
    4: ['quarter', 0],
    6: ['quarter', 1],
    8: ['half', 0],
    12: ['half', 1],
    16: ['whole', 0],
  };

/** What a careful copyist writes: the accidentals that are needed, and a reminder where one has just been cancelled */
function accidentals(bars: Bar[], sharps: number): Map<Note, string> {
  const out = new Map<Note, string>();
  let before = new Map<number, number>();
  for (const b of bars) {
    const now = new Map<number, number>(); // staff position -> what it has in this bar
    for (const n of b.notes) {
      if (!n.p || n.tie === 'stop') continue;
      const { step, alter } = n.p,
        at = n.p.octave * 7 + step,
        key = signature(sharps, step),
        same = (m: Map<number, number>) => [...m].some(([k, a]) => k % 7 === step && a !== alter);
      if ((now.get(at) ?? key) !== alter || (!now.has(at) && (same(now) || same(before))))
        out.set(n, SIGNS[alter]);
      now.set(at, alter);
    }
    before = now;
  }
  return out;
}

/** Quavers joined in groups that show the pulse */
function beams(notes: Note[], window: number): Map<Note, string[]> {
  const out = new Map<Note, string[]>(),
    groups = new Map<number, Note[]>();
  let at = 0;
  for (const n of notes) {
    if (n.p && n.d < 4) {
      const k = Math.floor(at / window + 0.01);
      groups.set(k, [...(groups.get(k) ?? []), n]);
    }
    at += n.d;
  }
  for (const g of groups.values())
    if (g.length > 1)
      g.forEach((n, i) => {
        const how = i === 0 ? 'begin' : i === g.length - 1 ? 'end' : 'continue',
          // The second beam joins only semiquavers; one alone has a stump, towards the beat
          [was, is] = [g[i - 1]?.d === 1, g[i + 1]?.d === 1];
        out.set(
          n,
          n.d !== 1
            ? [how]
            : [
                how,
                was && is ? 'continue' : is ? 'begin' : was ? 'end' : i ? 'backward hook' : 'forward hook',
              ],
        );
      });
  return out;
}

/** Where each group of three begins and ends: those of a beat go together */
function tuplets(notes: Note[]): Map<Note, string> {
  const out = new Map<Note, string>();
  let from: Note | null = null,
    sum = 0;
  for (const n of notes) {
    if (n.d % 1 > 0.01) {
      from ??= n;
      if (from === n) out.set(n, 'start');
      sum += n.d;
      if (Math.abs(sum / 4 - Math.round(sum / 4)) < 0.01) {
        out.set(n, 'stop');
        from = null;
        sum = 0;
      }
    }
  }
  return out;
}

export function engrave(
  page: { bars: Bar[] },
  sharps: number,
  minor: boolean,
  [beats, value]: [number, number],
): string {
  const signs = accidentals(page.bars, sharps),
    /** three in the time of two: only where there are some, everything is counted in twelfths */ three = (
      n: Note,
    ) => n.d % 1 > 0.01,
    unit = page.bars.some((b) => b.notes.some(three)) ? 3 : 1,
    wedge = (type: string) =>
      `<direction placement="below"><direction-type><wedge type="${type}"/></direction-type></direction>`;
  const note = (n: Note, joined: Map<Note, string[]>, ends: Map<Note, string>) => {
    const [type, dots] = SHAPES[three(n) ? Math.round(n.d * 1.5) : n.d],
      long = Math.round(n.d * unit),
      time = three(n)
        ? '<time-modification><actual-notes>3</actual-notes><normal-notes>2</normal-notes></time-modification>'
        : '',
      group = ends.has(n) ? `<tuplet type="${ends.get(n)}" bracket="${joined.has(n) ? 'no' : 'yes'}"/>` : '';
    if (!n.p)
      return `<note><rest/><duration>${long}</duration><type>${type}</type>${'<dot/>'.repeat(dots)}${time}${group && `<notations>${group}</notations>`}</note>`;
    const marks = [
        n.tie ? `<tied type="${n.tie}"/>` : '',
        group,
        n.slur ? `<slur type="${n.slur}" number="1"/>` : '',
        n.dot || n.breath
          ? `<articulations>${n.dot ? '<staccato/>' : ''}${n.breath ? '<breath-mark/>' : ''}</articulations>`
          : '',
      ].join(''),
      before =
        (n.loud
          ? `<direction placement="below"><direction-type><dynamics><${n.loud}/></dynamics></direction-type></direction>`
          : '') + (n.wedge ? wedge(n.wedge > 0 ? 'crescendo' : 'diminuendo') : '');
    return `${before}<note><pitch><step>${'CDEFGAB'[n.p.step]}</step>${n.p.alter ? `<alter>${n.p.alter}</alter>` : ''}<octave>${n.p.octave}</octave></pitch><duration>${long}</duration>${n.tie ? `<tie type="${n.tie}"/>` : ''}<type>${type}</type>${'<dot/>'.repeat(dots)}${signs.has(n) ? `<accidental>${signs.get(n)}</accidental>` : ''}${time}${(joined.get(n) ?? []).map((b, i) => `<beam number="${i + 1}">${b}</beam>`).join('')}${marks ? `<notations>${marks}</notations>` : ''}${n.says ? `<lyric><syllabic>single</syllabic><text>${n.says}</text></lyric>` : ''}</note>${n.wedge ? wedge('stop') : ''}`;
  };
  const measures = page.bars.map((b, i) => {
    const joined = beams(b.notes, b.notes[0].group ?? 8),
      ends = tuplets(b.notes),
      end = i === page.bars.length - 1 ? 'light-heavy' : b.close ? 'light-light' : '';
    return `<measure number="${i + 1}">${
      i
        ? ''
        : `<attributes><divisions>${4 * unit}</divisions><key><fifths>${sharps}</fifths><mode>${minor ? 'minor' : 'major'}</mode></key><time><beats>${beats}</beats><beat-type>${value}</beat-type></time><clef><sign>G</sign><line>2</line></clef></attributes>`
    }${b.notes.map((n) => note(n, joined, ends)).join('')}${end ? `<barline location="right"><bar-style>${end}</bar-style></barline>` : ''}</measure>`;
  });
  return `<?xml version="1.0" encoding="UTF-8"?>\n<score-partwise version="4.0"><part-list><score-part id="P1"><part-name>Flute</part-name></score-part></part-list><part id="P1">${measures.join('\n')}</part></score-partwise>\n`;
}

/* ── The card ────────────────────────────────────────── */
type Sung = [q: number, d: number, midi: number, v: number];
const FORCE = { p: 0.5, mf: 0.72, f: 0.9 };
/** What is written, and what the guide does with it: short staccatos, joined slurs and time to breathe */
export function perform(page: { bars: Bar[] }): { solo: Sung[]; played: Sung[]; end: number } {
  const solo: Sung[] = [],
    played: Sung[] = [];
  let q = 0,
    v = FORCE.mf,
    slurred = false;
  for (const b of page.bars)
    for (const n of b.notes) {
      const d = n.d / 4;
      if (n.loud) v = FORCE[n.loud];
      if (n.slur) slurred = n.slur === 'start';
      if (n.p && n.tie === 'stop') for (const l of [solo, played]) l.at(-1)![1] += d;
      else if (n.p) {
        const short = n.dot ? d / 2 : n.breath ? d - Math.min(0.4, d / 3) : slurred || n.tie ? d : d * 0.92;
        solo.push([q, d, n.p.midi, v]);
        played.push([q, short, n.p.midi, v]);
      }
      q += d;
    }
  return { solo, played, end: q };
}

/** The same yardstick as tools/bt/level.py: how high and how low, how fast, how many signs and how many leaps */
function level(r: Recipe, solo: Sung[], sharps: number): number {
  const beat = 60 / tempo(r),
    n = solo.length,
    midis = solo.map((x) => x[2]),
    hi = Math.max(...midis),
    lo = Math.min(...midis),
    part = (s: number) => solo.filter((x) => x[1] * beat < s - 1e-6).length / n,
    last = solo[n - 1],
    dense = n / ((last[0] + last[1]) * beat),
    scale = new Set([0, 1, 2, 3, 4, 5, 6].map((s) => (WHITE[s] + signature(sharps, s) + 12) % 12)),
    share = (f: (x: Sung, i: number) => boolean) => solo.filter(f).length / n;
  const points =
    (hi <= 76 ? 0 : hi <= 79 ? 1 : hi <= 83 ? 2 : hi <= 88 ? 3 : 4) +
    (hi > 93 ? 2 : 0) + // the last three notes are another matter
    (lo >= 65 ? 0 : lo >= 62 ? 0.5 : 1) +
    1.5 * part(0.45) +
    2.5 * part(0.27) +
    3 * part(0.18) +
    (dense < 1.6 ? 0 : dense < 2.4 ? 0.5 : dense < 3.6 ? 1 : 2) +
    [0, 0, 0.5, 1, 1.5, 2, 2.5, 3][Math.abs(sharps)] +
    Math.min(1.5, share((x) => !scale.has(x[2] % 12)) * 10) +
    Math.min(1.5, share((x, i) => i > 0 && Math.abs(x[2] - solo[i - 1][2]) > 7) * 7) +
    (kindOf(r).extra ?? 0) +
    (modeOf(r).chord ? 1 : 0) +
    (r.art === 'double' ? 2 : r.art === 'all' ? 1.5 : r.art === 'off' ? 0.5 : 0);
  return points < 2 ? 1 : points < 4 ? 2 : points < 6 ? 3 : points < 9 ? 4 : 5;
}

/** Colours of each family: those of its covers */
const PAINT: Record<Family, [string, string, string]> = {
  sound: ['#12343b', '#2f7f86', '#bfe6d8'],
  scales: ['#1d2b53', '#4f6fb5', '#ffd59a'],
  arpeggios: ['#3a1f45', '#9a4f7c', '#ffc3a0'],
  patterns: ['#1f3d2b', '#5c9560', '#f4e3a1'],
  tongue: ['#4a1f1a', '#c2573a', '#ffd9a8'],
};
export const familyOf = (r: Recipe): Family => kindOf(r).family;
export const paint = (f: Family) => PAINT[f];
/** “F♯”, as musicians write it */
export const noteName = (key: string) => key[0] + (key[1] === 's' ? '♯' : key[1] === 'b' ? '♭' : '');
/** “F♯ minor”; nothing for what has no key */
export const keyName = (r: Pick<Recipe, 'key' | 'mode'>) => {
  const m: ModeRule = MODES[r.mode];
  return m.step ? '' : `${noteName(r.key)} ${m.minor ? 'minor' : 'major'}`;
};

const LEAD = 0.4,
  RING = 1.6; // seconds before the first note, and until the last one has died away
export interface Drill {
  xml: string;
  info: PieceInfo;
}
export function drill(
  r: Recipe,
  words: Partial<Pick<PieceInfo, 'title' | 'subtitle' | 'about'>> = {},
): Drill {
  const page = compose(r),
    rule = modeOf(r),
    sharps = rule.step ? 0 : fifths(r.key, rule.minor),
    meter = meterOf(r),
    { solo, played, end } = perform(page),
    bpm = tempo(r),
    midis = solo.map((n) => n[2]),
    long = (end * 60) / bpm;
  return {
    xml: engrave(page, sharps, !!rule.minor, meter),
    info: {
      id: write(r),
      title: write(r),
      subtitle: '',
      about: '',
      ...words,
      composer: '',
      collection: 'Exercises',
      made: true,
      alone: true,
      kids: false,
      level: level(r, solo, sharps),
      duration: LEAD + long + RING,
      bpm,
      beat: meter[1] === 8 ? 1.5 : 1,
      meter,
      swing: false,
      keyName: keyName(r),
      palette: PAINT[familyOf(r)],
      ambience: 'none',
      instrument: 'Flute',
      range: [Math.min(...midis), Math.max(...midis)],
      contour: midis.slice(0, 32),
      size: 0,
      rev: '1',
      bars: page.bars.length,
      end,
      map: { q: [0, end], t: [LEAD, LEAD + long] },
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
