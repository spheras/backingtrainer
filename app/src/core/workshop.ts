import type { Drill } from './drills';
import { paint } from './drills';
import type { Dice } from './echo';
import { bars, performed } from './music';
import { RHYTHM, written } from './ladder';
import { drawnLine } from './doing';
import { engrave, LETTERS, midiOf, parse, signature, spell, type Name } from './snippet';
import { dealt } from './studies';
import type { Line } from './teachers';

/**
 * The workshop: exercises that a teacher makes on the spot, out of a few notes. Those of core/drills.ts go through a key; these, through what one
 * needs today: the two notes that do not join, the ones that were learnt this morning, the bar that resists. As with all of them, nothing is
 * stored, and the recipe is the id: `x.change.B4-C5.legato`, `x.figure.G4-A4-B4.4.217`. What an id plays never changes. Pure.
 * See docs/design/teaching.md.
 */
export const TOOLS = ['hold', 'change', 'leap', 'tongue', 'figure', 'tune', 'rhythms'] as const;
export type Tool = (typeof TOOLS)[number];
export const HOWS = {
  /** each note alone: four beats, eight, growing and dying away, or only dying away */ hold: [
    'short',
    'long',
    'swell',
    'fade',
  ],
  /** two or three notes, there and back, each time quicker */ change: ['legato', 'tongued'],
  /** two by two, joined with the air alone */ leap: ['legato', 'tongued'],
  /** the same note, with a figure of the tongue */ tongue: [
    'crotchets',
    'quavers',
    'mixed',
    'staccato',
    'triplets',
    'semiquavers',
  ],
  /** a passage, note by note in other rhythms: the way out of what the fingers do not do */ rhythms: [
    'all',
    'slow',
  ],
} as const;
export interface Order {
  tool: Tool;
  /** as they are written: “F#4” */ notes: string[];
  /** how it is played (HOWS); of `figure` and `tune`, the step of the training of rhythm that it is for */ how: string;
  seed: number;
}
/** Of how many notes it can be */
const MANY: Record<Tool, [number, number]> = {
  hold: [1, 8],
  change: [2, 3],
  leap: [2, 8],
  tongue: [1, 6],
  figure: [2, 10],
  tune: [3, 10],
  rhythms: [3, 16],
};
/** “F#4” is “Fs4” in an id, which goes in addresses */
const inId = (n: string) => n.replace('#', 's'),
  outOf = (n: string) => n.replace('s', '#');
export const orderId = (o: Order) =>
  ['x', o.tool, o.notes.map(inId).join('-'), o.how, ...(byRung(o.tool) ? [o.seed] : [])].join('.');
const byRung = (t: Tool) => t === 'figure' || t === 'tune';
export function orderIn(id: string): Order | null {
  const [x, tool, notes = '', how = '', seed, more] = id.split('.') as [string, Tool, ...string[]];
  if (x !== 'x' || !TOOLS.includes(tool) || more !== undefined) return null;
  const l = notes.split('-');
  if (!l.every((n) => /^[A-G][sb]?[2-7]$/.test(n))) return null;
  if (l.length < MANY[tool][0] || l.length > MANY[tool][1]) return null;
  const fits = byRung(tool)
    ? /^\d{1,2}$/.test(how) && +how >= 1 && +how <= RHYTHM.length && /^\d{1,6}$/.test(seed ?? '')
    : (HOWS[tool as keyof typeof HOWS] as readonly string[]).includes(how) && seed === undefined;
  return fits ? { tool, notes: l.map(outOf), how, seed: +(seed ?? 0) } : null;
}

/** The signature with the fewest signs in front of the notes; without one, if it is all the same */
export function keyOf(notes: string[]): number {
  const l = notes.map(parse),
    cost = (f: number) => l.filter((x) => signature(f, x.step) !== x.alter).length + Math.abs(f) * 0.01;
  return [0, 1, -1, 2, -2, 3, -3, 4, -4].reduce((a, b) => (cost(b) < cost(a) ? b : a));
}
const place = (x: Name) => x.octave * 7 + x.step,
  high = (n: string) => midiOf(parse(n));
/** A bar for each note, or two: with its breath after it */
function hold({ notes, how }: Order): string[] {
  if (how === 'short') return notes.flatMap((n) => [`${n}:3[breath]`, `r:3`]).slice(0, -1);
  return notes.flatMap((n) =>
    how === 'long'
      ? [`${n}:4~`, `${n}:4[breath]`]
      : how === 'swell'
        ? [`${n}:4~[p,<]`, `${n}:4[f,>,breath]`]
        : [`${n}:4~[f,>]`, `${n}:4[breath]`],
  );
}
/** There and back: minims, crotchets, quavers, and at the end it rests. Each line twice, with a breath between. */
function change({ notes, how }: Order): string[] {
  const round = notes.length === 3 ? [...notes, notes[1]] : [notes[0], notes[1], notes[0], notes[1]],
    tie = (l: string[]) =>
      how === 'legato' ? l.map((x, i) => x + (i === 0 ? '(' : i === l.length - 1 ? ')' : '')) : l,
    rest = `${notes[0]}:4[breath]`,
    row = (d: number) => {
      const all = Array.from({ length: 8 / d }, (_, i) => `${round[i % 4]}${d === 1 ? '' : `:${d}`}`),
        bar = 4 / d;
      return [tie(all.slice(0, bar)).join(' '), tie(all.slice(bar)).join(' ')];
    };
  return [...row(2), rest, ...row(1), rest, ...row(0.5), rest, ...row(0.5), rest];
}
/** From one to the other with the air, and back; then twice as fast */
function leap({ notes, how }: Order): string[] {
  const pairs = notes.slice(1).map((n, i) => [notes[i], n]),
    [a, z] = how === 'legato' ? ['(', ')'] : ['', ''];
  return pairs.flatMap(([x, y]) => [
    `${x}:2${a} ${y}:2${z}`,
    `${x}:4[breath]`,
    `${x}${a} ${y} ${x} ${y}${z}`,
    `${x}:4[breath]`,
  ]);
}
const FIGURES: Record<string, (n: string) => string[]> = {
  crotchets: (n) => [`${n} ${n} ${n} ${n}`],
  quavers: (n) => [`${n}:0.5 ${n}:0.5 ${n}:0.5 ${n}:0.5 ${n} ${n}`],
  mixed: (n) => [`${n} ${n}:0.5 ${n}:0.5 ${n} ${n}`, `${n}:0.5 ${n}:0.5 ${n} ${n}:0.5 ${n}:0.5 ${n}`],
  staccato: (n) => [`${n}[staccato] ${n}[staccato] ${n}:0.5[staccato] ${n}:0.5[staccato] ${n}[staccato]`],
  triplets: (n) => [`${n}:0.5t ${n}:0.5t ${n}:0.5t ${n} ${n}:0.5t ${n}:0.5t ${n}:0.5t ${n}`],
  semiquavers: (n) => [
    `${n}:0.25 ${n}:0.25 ${n}:0.25 ${n}:0.25 ${n} ${n}:0.25 ${n}:0.25 ${n}:0.25 ${n}:0.25 ${n}`,
  ],
};
/** Twice on each note, and a long one to listen to it */
const tongue = ({ notes, how }: Order): string[] =>
  notes.flatMap((n) => [...FIGURES[how](n), ...FIGURES[how](n), `${n}:4[breath]`]);
/** The notes of a passage, all alike, in bars of four beats: whatever is left over is the last one, that waits */
function filled(l: [string, number][]): string[] {
  const out: string[] = [];
  let bar: string[] = [],
    at = 0;
  l.forEach(([n, d], i) => {
    const last = i === l.length - 1;
    if (last) {
      // The last one fills its bar: with what there is a figure for
      let left = 4 - at;
      const l1: number[] = [];
      for (const f of [4, 3, 2, 1.5, 1, 0.75, 0.5, 0.25])
        while (left >= f - 1e-6) {
          l1.push(f);
          left -= f;
        }
      // The short ones first, so that the beats can be seen
      l1.reverse().forEach((f, k) => bar.push(`${n}:${f}${k < l1.length - 1 ? '~' : '[breath]'}`));
      out.push(bar.join(' '));
      return;
    }
    if (at + d > 4 + 1e-6) throw new Error('A figure goes over the bar line');
    bar.push(`${n}:${d}`);
    at += d;
    if (at > 4 - 1e-6) {
      out.push(bar.join(' '));
      bar = [];
      at = 0;
    }
  });
  return out;
}
function rhythms({ notes, how }: Order): string[] {
  const say = (d: number[]) => filled(notes.map((n, i) => [n, d[i % d.length]]));
  // An odd number of notes would leave the last bar as it falls, and so it is
  return how === 'slow'
    ? [...say([2]), ...say([1])]
    : [...say([1]), ...say([0.75, 0.25]), ...say([0.25, 0.75]), ...say([0.5])];
}
const pick = <X>(l: X[], dice: Dice) => l[Math.min(l.length - 1, Math.floor(dice() * l.length))];
/** A rhythm of the training on the notes that one has: it goes from each to those near it, and ends on the first one, which is home */
function sung(o: Order, long: number): Line {
  const dice = dealt(o.seed),
    pool = [...new Set(o.notes)].sort((a, b) => high(a) - high(b)),
    home = pool.indexOf(o.notes[0]),
    l = written('rhythm', +o.how, dice, long);
  let k = home,
    side = 1,
    tied = false;
  const walk = () => {
    const x = dice();
    if (x < 0.18) return;
    if (x > 0.72) side = -side;
    const by = x > 0.9 && pool.length > 4 ? 2 : 1;
    if (k + side * by < 0 || k + side * by >= pool.length) side = -side;
    k = Math.max(0, Math.min(pool.length - 1, k + side * by));
  };
  const rows = l.music.split(' | '),
    all = rows.flatMap((b, i) => b.split(' ').map((x, j) => ({ x, at: `${i}.${j}` })));
  // The last note, and those that are tied to it: home
  let n = all.length - 1;
  while (n > 0 && (!all[n].x.startsWith('B4') || all[n - 1].x.endsWith('~'))) n--;
  const end = new Set(all.slice(n).map((x) => x.at));
  let first: { text: string[]; k: number }[] = [];
  const out = rows.map((b, i) => {
    // A tune says twice what matters: the third line begins as the first one
    const half = long / 2;
    if (o.tool === 'tune' && i >= half && i < half + 2 && first[i - half]) {
      const again = first[i - half];
      k = again.k;
      tied = again.text[again.text.length - 1].endsWith('~');
      return again.text.join(' ');
    }
    const notes = b.split(' '),
      text = notes.map((x, j) => {
        if (!x.startsWith('B4')) return x;
        const middle = o.tool === 'tune' && i === half - 1 && j === notes.length - 1;
        if (end.has(`${i}.${j}`)) k = home;
        else if (middle && !tied) {
          // In the middle it stays up in the air
          const away = pool.map((_, y) => y).filter((y) => y !== home);
          k = away.reduce((a, y) => (Math.abs(y - k) < Math.abs(a - k) ? y : a), pick(away, dice));
        } else if (!tied && (i || j)) walk();
        // Nothing is tied to what comes again: it may be another note
        tied = x.endsWith('~') && !middle;
        const breath = j === notes.length - 1 && i % 2 === 1 && !tied ? '[breath]' : '';
        return pool[k] + (middle ? x.slice(2).replace('~', '') : x.slice(2)) + breath;
      });
    first = [...first, { text, k }];
    return text.join(' ');
  });
  return { music: out.join(' | '), meter: l.meter, bpm: 60 * (l.meter?.[1] === 8 ? 1.5 : 1) };
}
const PACE: Partial<Record<Tool, number>> = { hold: 60, change: 66, leap: 60, tongue: 72, rhythms: 60 };
export function lineFor(o: Order): Line {
  const key = keyOf(o.notes);
  if (o.tool === 'figure') return { ...sung(o, 16), key };
  if (o.tool === 'tune') return { ...sung(o, 8), key };
  const l =
    o.tool === 'hold'
      ? hold(o)
      : o.tool === 'change'
        ? change(o)
        : o.tool === 'leap'
          ? leap(o)
          : o.tool === 'tongue'
            ? tongue(o)
            : rhythms(o);
  return {
    music: l.join(' | '),
    key,
    meter: o.tool === 'hold' && o.how === 'short' ? [3, 4] : [4, 4],
    bpm: PACE[o.tool],
  };
}
/** As hard as its notes and its figures are */
function level(o: Order): number {
  const top = Math.max(...o.notes.map(high)),
    low = Math.min(...o.notes.map(high)),
    signs = o.notes.filter((n) => parse(n).alter).length;
  const points =
    (top <= 74 ? 0 : top <= 79 ? 1 : top <= 84 ? 2 : 3) +
    (low >= 65 ? 0 : 0.6) +
    Math.min(1, signs * 0.3) +
    (byRung(o.tool) ? (+o.how - 1) / 5 : o.how === 'semiquavers' || o.how === 'triplets' ? 1 : 0) +
    (o.tool === 'leap' && top - low > 9 ? 1 : 0);
  return Math.min(5, 1 + Math.floor(points / 1.3));
}
const LEAD = 0.4;
export function workshop(o: Order): Drill {
  const line = lineFor(o),
    [n, of] = line.meter!,
    bpm = line.bpm!,
    beat = of === 8 ? 1.5 : 1,
    l = bars(line.music),
    { notes } = performed(l),
    solo = notes.map((x): [number, number, number, number] => [...x, 0.72]),
    end = l.flat().reduce((a, x) => a + x.d, 0),
    long = (end * 60) / bpm,
    midis = solo.map((x) => x[2]),
    id = orderId(o);
  return {
    xml: engrave({ ...drawnLine(line), bpm: undefined, end: 'end' }),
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
      level: level(o),
      duration: LEAD + long + 1.6,
      bpm,
      beat,
      meter: [n, of],
      swing: false,
      keyName: '',
      palette: paint(
        o.tool === 'hold' ? 'sound' : byRung(o.tool) || o.tool === 'tongue' ? 'tongue' : 'patterns',
      ),
      ambience: 'none',
      instrument: 'Flute',
      range: [Math.min(...midis), Math.max(...midis)],
      contour: midis.slice(0, 32),
      size: 0,
      rev: '1',
      bars: l.length,
      end,
      map: { q: [0, end], t: [LEAD, LEAD + long] },
      solo,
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

/* ── What is asked for on the day ── */
/** In place of its notes, an exercise of a unit may say which ones: they are looked for when the class is made */
export const WANTED = ['new', 'known', 'hard'] as const;
export type Wanted = (typeof WANTED)[number];
/** What there is to choose from, as written: “F#4” */
export interface Has {
  /** learnt in the last lesson with notes, and the ones they have beside them */ new: string[];
  /** all of them, home first */ known: string[];
  /** those of the other days (`hasIn`, in teaching.ts) */ other?: string[];
  /** those of the place that resists, one after another; none, if nothing does */ hard: string[];
}
/** `x.change.new.legato` -> `x.change.B4-C5.legato`; the ones that are already whole, as they are; null, if there is nothing to make it with */
export function filledIn(id: string, has: Has, seed: number): string | null {
  const [x, tool, what, how] = id.split('.') as [string, Tool, Wanted, string];
  if (x !== 'x' || !WANTED.includes(what) || !TOOLS.includes(tool)) return id;
  const [least, most] = MANY[tool];
  let l = has[what];
  if (tool === 'change' && what === 'hard') l = awkward(l);
  else if (tool !== 'rhythms') l = [...new Set(l)];
  l = l.slice(0, tool === 'change' ? 2 : most);
  if (l.length < least) return null;
  const o = orderIn(['x', tool, l.map(inId).join('-'), how, ...(byRung(tool) ? [seed % 1e6] : [])].join('.'));
  return o && orderId(o);
}
/** Of the notes of a passage, the two that are furthest apart of those that follow each other */
export function awkward(l: string[], cost?: (a: string, b: string) => number): string[] {
  const far = cost ?? ((a, b) => Math.abs(place(parse(a)) - place(parse(b))));
  let best: string[] = [];
  l.slice(1).forEach((n, i) => {
    if (n !== l[i] && (!best.length || far(l[i], n) > far(best[0], best[1]))) best = [l[i], n];
  });
  return best;
}
/** The notes of some bars of a score, as they are written, out of its text */
export function notesIn(xml: string, [from, to]: [number, number]): string[] {
  const one = xml.slice(xml.indexOf('<part '), xml.indexOf('</part>') + 1 || undefined),
    get = (x: string, tag: string) => new RegExp(`<${tag}>\\s*([^<]*?)\\s*</${tag}>`).exec(x)?.[1] ?? '';
  return one
    .split(/<measure\b/)
    .slice(1)
    .slice(from, to + 1)
    .flatMap((m) =>
      [...m.matchAll(/<note\b[^>]*>([^]*?)<\/note>/g)].flatMap(([, x]) =>
        !x.includes('<pitch') ||
        /<(grace|chord|tie type="stop")/.test(x) ||
        (/<voice>/.test(x) && get(x, 'voice') !== '1')
          ? []
          : [
              spell({
                step: LETTERS.indexOf(get(x, 'step')),
                alter: Math.round(+get(x, 'alter') || 0),
                octave: +get(x, 'octave'),
              }),
            ],
      ),
    );
}
