import { midiOf, parse, type Sign } from './snippet';

/**
 * Music as it is typed in a lesson: “G4 A4:0.5( B4:0.5) | r F#4:3~[f,fermata]”. Notes, or rests, with their quarters; `~`, tied to the next one;
 * `0.5t`, one of a triplet; `(` and `)`, where a slur begins and ends; and in brackets, all that is written round a note
 * (docs/design/lessons.md has the list). Pure.
 */
export type Mark =
  | (typeof PRINTED)[number]
  | (typeof LOUD)[number]
  | (typeof ROAD)[number]
  | '<'
  | '>'
  | '='
  | 'bpm'
  | 'court';
/** On the note itself */
export const PRINTED = [
    'staccato',
    'accent',
    'marcato',
    'tenuto',
    'fermata',
    'breath',
    'trill',
    'mordent',
    'lower',
    'turn',
    /** its stem goes that way, though it should not: a mistake to be found */ 'up',
    'down',
  ] as const,
  /** from the softest to the loudest, and those of one note */ LOUD = [
    'pp',
    'p',
    'mp',
    'mf',
    'f',
    'ff',
    'fp',
    'sfz',
  ] as const,
  /** of the way one goes through the page: they belong to the bar of the note */ ROAD = [
    'open',
    'back',
    '1st',
    '2nd',
    'double',
    'end',
    'segno',
    'coda',
    'tocoda',
    'fine',
    'dc',
    'ds',
  ] as const;
const TOKEN = /^(r|[A-G][#b]*\d)(?::([\d.]+)(t?))?(~?)([()]{0,2})(?:\[([^\]]*)\])?$/;

export function bars(s: string): Sign[][] {
  return s.split('|').map((b) =>
    b
      .trim()
      .split(/\s+/)
      .map((x): Sign => {
        const m = TOKEN.exec(x);
        if (!m) throw new Error(`Not a note: ${x}`);
        const [, n, d = '1', trip, tie, slur, more] = m,
          out: Sign = { n: n === 'r' ? null : n, d: trip ? (+d * 2) / 3 : +d };
        if (tie) out.tie = true;
        if (trip) out.trip = true;
        if (slur) out.slur = slur;
        const marks: string[] = [];
        for (const y of more?.split(',') ?? []) {
          const [k, v] = y.split('=');
          if (v === undefined || y === '=') {
            if (/^key-?\d$/.test(y)) out.key = +y.slice(3);
            else if (/^\d+\/\d+$/.test(y)) out.meter = y.split('/').map(Number) as [number, number];
            else marks.push(y);
          } else if (k === 'w') out.words = v.replaceAll('_', ' ');
          else if (k === 'acci' || k === 'appo') out.grace = { kind: k, n: v };
        }
        if (marks.length) out.marks = marks;
        return out;
      }),
  );
}
export const has = (x: Sign, m: Mark) => !!x.marks?.includes(m);

/** The bars in the order in which they are played: with its repeats, its two endings, and back to the beginning or to the sign */
export function road(l: Sign[][]): number[] {
  const at = (i: number, m: Mark) => !!l[i]?.some((x) => has(x, m)),
    out: number[] = [];
  let from = 0,
    again = false,
    jumped = false,
    ending = 0;
  for (let i = 0; i < l.length && out.length < 400;) {
    if (at(i, 'open') && from !== i) {
      from = i;
      again = false;
    }
    if (at(i, '1st')) ending = 1;
    else if (at(i, '2nd')) ending = 2;
    // The first ending is only for the first time, and after a jump one does not repeat
    if (ending === 1 && (again || jumped)) {
      while (i < l.length && !at(i, '2nd')) i++;
      ending = 0;
      if (i < l.length) continue;
      break;
    }
    out.push(i);
    if (jumped && at(i, 'fine')) break;
    if (jumped && at(i, 'tocoda')) {
      const to = l.findIndex((_, k) => at(k, 'coda'));
      if (to > i) {
        i = to;
        continue;
      }
    }
    if (at(i, 'back') && !again && !jumped) {
      again = true;
      ending = 0;
      i = from;
      continue;
    }
    if (at(i, 'back')) {
      from = i + 1;
      again = false;
    }
    if (!jumped && (at(i, 'dc') || at(i, 'ds'))) {
      jumped = true;
      ending = 0;
      i = at(i, 'dc')
        ? 0
        : Math.max(
            0,
            l.findIndex((_, k) => at(k, 'segno')),
          );
      continue;
    }
    i++;
  }
  return out;
}

/** quarter, quarters, midi; how strongly, and how it is tongued (core/phrasing.ts) */
export type Struck = [q: number, d: number, midi: number, v: number, how: string];
export interface Performed {
  /** each written note, when it sounds */ notes: [q: number, d: number, midi: number][];
  /** which written note each one is, if there are repeats */ heads?: number[];
  /** what is played: only if there is something written round the notes */ played?: Struck[];
}
const FORCE: Record<string, number> = {
    pp: 0.3,
    p: 0.42,
    mp: 0.56,
    mf: 0.72,
    f: 0.92,
    ff: 1.12,
  },
  BOW = 0.25,
  neighbour = (l: Sign[], i: number, midi: number) => {
    // The note above it, with the signs that are written near; a tone, if it does not come out
    const n = l[i].n as string,
      p = parse(n),
      up = l.flatMap((x) => (typeof x.n === 'string' ? [parse(x.n)] : [])),
      step = (p.step + 1) % 7,
      same = up.find((x) => x.step === step);
    const m = midiOf({ step, alter: same?.alter ?? 0, octave: p.octave + (p.step === 6 ? 1 : 0) });
    return m - midi > 2 || m <= midi ? midi + 2 : m;
  },
  under = (l: Sign[], i: number, midi: number) => {
    const p = parse(l[i].n as string),
      step = (p.step + 6) % 7,
      same = l.flatMap((x) => (typeof x.n === 'string' ? [parse(x.n)] : [])).find((x) => x.step === step),
      m = midiOf({ step, alter: same?.alter ?? 0, octave: p.octave - (p.step === 0 ? 1 : 0) });
    return midi - m > 2 || m >= midi ? midi - 1 : m;
  };

/** How it sounds: two that are tied are one, and what is written round the notes is done */
export function performed(l: Sign[][]): Performed {
  const way = road(l),
    straight = way.length === l.length && way.every((x, i) => x === i),
    first: number[] = [];
  let k = 0,
    held = false;
  // Which written note, of those that are struck, each bar begins with
  for (const b of l) {
    first.push(k);
    for (const x of b) {
      if (typeof x.n === 'string' && !held) k++;
      held = !!x.tie && x.n !== null;
    }
  }
  const all = way.flatMap((b) => l[b].map((x, i) => ({ x, b, i }))),
    plain = !all.some(({ x }) => x.marks || x.slur || x.grace),
    notes: Performed['notes'] = [],
    heads: number[] = [],
    played: Struck[] = [];
  let q = 0,
    tied = false,
    force = FORCE.mf,
    slurred = false,
    /** a hairpin: where it began, from how much, and to which side */ pin: {
      from: number;
      q: number;
      to: number;
    } | null = null;
  let bar = -1,
    n = 0;
  all.forEach(({ x, b, i }, at) => {
    if (!i || b !== bar) {
      bar = b;
      n = first[b];
      // A bar that is come to in a jump has no tie behind it
      if (!i && at && !all[at - 1].x.tie) tied = false;
    }
    const loud = x.marks?.find((m) => m in FORCE);
    if (loud) {
      force = FORCE[loud];
      pin = null;
    }
    if (x.marks?.includes('<') || x.marks?.includes('>')) {
      // As far as the next sign says, or a good step if there is none
      let end = q + x.d,
        to: number | undefined;
      for (let j = at + 1; j < all.length; j++) {
        const y = all[j].x,
          m = y.marks?.find((z) => z in FORCE);
        if (m) {
          to = FORCE[m];
          break;
        }
        end += y.d;
        if (y.marks?.some((z) => z === '=' || z === '<' || z === '>')) {
          if (!y.marks.includes('=')) end -= y.d;
          break;
        }
      }
      const up = x.marks.includes('<');
      pin = { from: force, q, to: to ?? Math.max(0.3, Math.min(1.12, force + (up ? 0.36 : -0.32))) };
      Object.assign(pin, { end });
    }
    const swell = pin as (typeof pin & { end: number }) | null;
    let v = force;
    if (swell) {
      const u = Math.min(1, (q - swell.q) / Math.max(1e-6, swell.end - swell.q));
      v = swell.from + (swell.to - swell.from) * u;
      if (u >= 1) {
        force = swell.to;
        pin = null;
      }
    }
    if (typeof x.n === 'string') {
      const midi = midiOf(parse(x.n));
      if (tied && notes.length) {
        notes[notes.length - 1][1] += x.d;
        if (played.length) played[played.length - 1][1] += x.d;
      } else {
        notes.push([q, x.d, midi]);
        heads.push(n++);
        const m = (y: Mark) => has(x, y);
        let how = slurred ? (m('staccato') || m('tenuto') ? 'r' : 's') : '',
          from = q,
          d = x.d;
        if (m('accent')) v *= 1.25;
        if (m('marcato')) v *= 1.4;
        if (m('sfz')) v *= 1.5;
        if (m('fp')) v = FORCE.f;
        if (m('staccato')) how += '.';
        if (m('tenuto')) how += '-';
        if (m('accent') || m('sfz')) how += '>';
        if (m('marcato')) how += '^';
        if (m('breath')) how += ',';
        const beforeIt = (midis: number[], each: number) => {
          for (const y of midis) {
            played.push([from, each, y, v, how]);
            from += each;
            d -= each;
            how = 's';
          }
        };
        if (x.grace) {
          const y = midiOf(parse(x.grace.n));
          beforeIt(
            [y],
            x.grace.kind === 'acci' ? Math.min(0.12, d / 4) : d * (Math.abs(d % 1.5) < 1e-6 ? 2 / 3 : 0.5),
          );
        }
        const up = neighbour(l[b], i, midi),
          low = under(l[b], i, midi);
        if (m('trill')) {
          const each = 0.125,
            many = Math.max(2, Math.floor((d * 0.8) / each / 2) * 2);
          beforeIt(
            Array.from({ length: many }, (_, j) => (j % 2 ? midi : up)),
            Math.min(each, (d * 0.8) / many),
          );
        } else if (m('mordent') || m('lower'))
          beforeIt([midi, m('mordent') ? up : low], Math.min(0.125, d / 4));
        else if (m('turn')) beforeIt([up, midi, low], Math.min(BOW, d / 4));
        played.push([from, d, midi, v, how]);
        if (m('fp')) force = FORCE.p;
      }
    }
    if (x.slur?.includes('(')) slurred = true;
    else if (x.slur?.includes(')')) slurred = false;
    tied = !!x.tie;
    q += x.d;
  });
  return { notes, ...(!straight && { heads }), ...(!plain && { played }) };
}
