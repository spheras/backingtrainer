import { bars, sung, type Heard } from './exam';
import { sounds, type Held } from './fingers';
import type { Beat, Rhythm } from './rhythm';
import { nameOf, parse, type Snippet } from './snippet';
import type { Line, Page, Position, Shape } from './teachers';

/** What is done in the pages of a lesson, without its drawing (ui/doing). Pure. See docs/design/lessons.md. */
export const DOING = [
  'show',
  'finger',
  'find',
  'tune',
  'blow',
  'clap',
  'both',
  'spot',
  'lines',
  'ask',
  'order',
  'check',
  'staff',
  'place',
  'drill',
  'tell',
  'mend',
  'score',
  'work',
  'versus',
  'sort',
  'write',
  'practise',
  'recap',
] as const;
export type Doing = (typeof DOING)[number];
export const doingOf = (p: Page): Doing | undefined => DOING.find((k) => p[k] !== undefined);

/** A line of music, ready to be drawn */
export const drawnLine = (l: Line): Snippet => ({
  bars: bars(l.music),
  fifths: l.key,
  meter: l.meter,
  clef: l.clef,
  groups: l.groups,
  bpm: l.bpm,
  upbeat: lacking(l) > 0,
  end: 'plain',
});

/* ── The lights of a bar ── */
/** What is counted in a bar: `n` lights, each of them `unit` quarters long, and `by` in each beat */
export interface Lights {
  n: number;
  unit: number;
  by: number;
  /** where each beat begins, if they are not all as long: 3 + 2 */ beats?: number[];
}
/** The beats of 5/8, 7/8 or 8/8, by how their quavers are joined; none, if they are all alike or the beams say nothing of it */
function uneven(n: number, of: number, groups?: number[]): number[] | undefined {
  if (of !== 8 || !groups || new Set(groups).size < 2) return;
  let at = 0;
  const l = groups.map((g) => (at += g * 2) - g * 2);
  return Math.abs(at - n) < 1e-6 ? l : undefined;
}
/** Whether the foot falls there */
export const falls = (x: Lights, i: number) => (x.beats ? x.beats.includes(i) : i % x.by === 0);
/** `fine`: there are notes shorter than a beat, and each half of it has its light */
export function lightsOf([n, of]: [number, number], fine = false, groups?: number[]): Lights {
  const unit = 4 / of,
    beats = uneven(n, of, groups);
  if (beats) return { n, unit, by: 1, beats };
  // 6/4 is two beats of three crotchets, as 6/8 is of three quavers; and 9/4, three
  if ((of === 8 && n % 3 === 0) || (of === 4 && n > 3 && n % 3 === 0)) return { n, unit, by: 3 };
  if (of === 8) return { n, unit, by: 1 };
  return fine ? { n: n * 2, unit: unit / 2, by: 2 } : { n, unit, by: 1 };
}
export const isFine = (l: Partial<Line>) =>
  !!l.music &&
  bars(l.music)
    .flat()
    .some((x) => x.d < 1 && !x.trip);
/** Which light it is, at so many quarters from a bar line */
export const lightAt = (x: Lights, q: number) => ((Math.floor(q / x.unit + 1e-6) % x.n) + x.n) % x.n;
/** What is said on it: “1 2 3 4 5 6”, or “1 · 2 · 3 ·” */
export const lightName = (x: Lights, i: number) =>
  x.by !== 2 ? String(i + 1) : i % 2 ? '·' : String(i / 2 + 1);
/** The lights of a whole line as they go by, with a bar of them before it: where each one falls, in quarters, and in which bar it is. Where the
 *  meter changes, they change. */
export function lightsAlong(l: Line): { at: number; i: number; of: Lights }[] {
  const all = bars(l.music),
    fine = isFine(l),
    short = lacking(l);
  let of = lightsOf(l.meter ?? [4, 4], fine, l.groups),
    at = -short;
  const out = Array.from({ length: of.n }, (_, i) => ({ at: at + (i - of.n) * of.unit, i, of }));
  all.forEach((b, k) => {
    const m = k ? b.find((x) => x.meter)?.meter : undefined;
    if (m) of = lightsOf(m, fine, l.groups);
    const long = b.reduce((s, x) => s + x.d, 0) + (k ? 0 : short);
    for (let i = 0; i * of.unit < long - 1e-6; i++) out.push({ at: at + i * of.unit, i: i % of.n, of });
    at += long;
  });
  return out;
}
/** How much of its first bar is missing: it begins before the bar line */
export function lacking(l: Partial<Line>): number {
  const m = l.meter ?? [4, 4],
    all = (m[0] * 4) / m[1],
    b = l.music ? bars(l.music) : [],
    first = b[0]?.reduce((s, x) => s + x.d, 0) ?? all;
  return b.length > 1 ? Math.max(0, all - first) : 0;
}

/* ── Writing ── */
/** Why a figure cannot go there: there is no room, or it would hide where a beat begins. `at`, `d`: quarters from the bar line, and how long. */
export function refused(
  m: [number, number],
  at: number,
  d: number,
  /** syncopations are being written: a note may go over a beat */ across?: boolean,
): 'room' | 'beat' | null {
  const all = (m[0] * 4) / m[1],
    beat = m[1] === 8 && m[0] % 3 === 0 ? 1.5 : 4 / m[1],
    into = at % beat;
  if (at + d > all + 1e-6) return 'room';
  if (across) return null;
  // What is of three in a beat goes with what is of three
  if (beat === 1) {
    const thirds = (x: number) => Math.abs(x * 3 - Math.round(x * 3)) < 1e-6,
      free = into < 1e-6 || beat - into < 1e-6;
    if (free ? false : thirds(into) !== thirds(d)) return 'beat';
  }
  // Inside a beat one does not go out of it: the next one could not be seen
  if (into > 1e-6 && into + d > beat + 1e-6) return 'beat';
  // And what is longer than a beat is made of whole ones
  if (d > beat + 1e-6 && Math.abs(d / beat - Math.round(d / beat)) > 1e-6 && beat === 1.5) return 'beat';
  return null;
}
/** Figures, one after another, in the bars they fill */
export function barred(m: [number, number], l: number[]): number[][] {
  const all = (m[0] * 4) / m[1],
    out: number[][] = [[]];
  let at = 0;
  for (const d of l) {
    if (at > all - 1e-6) {
      out.push([]);
      at = 0;
    }
    out[out.length - 1].push(d);
    at += Math.abs(d);
  }
  return out;
}
/** One that lasts a third of a beat, or two, is written as a quaver or a crotchet of a triplet */
const third = (d: number) => Math.abs(d * 3 - Math.round(d * 3)) < 0.01 && Math.abs(d - Math.round(d)) > 0.01,
  long = (d: number) => (third(d) ? `${Math.round(d * 3) / 2}t` : d);
/** “0.3333”, as it was typed -> what it is */
export const exact = (d: number) => (third(d) ? Math.round(d * 3) / 3 : d);
/** What was written, as a line: `names`, for each figure that is not a rest */
export function lineOf(m: [number, number], l: number[], names: string[]): string {
  let i = 0;
  return barred(m, l)
    .map((b) => b.map((d) => `${d < 0 ? 'r' : names[i++]}:${long(Math.abs(d))}`).join(' '))
    .join(' | ');
}
/** A part of a page of music, as wide as there is room for */
export interface System {
  of: Snippet;
  /** its notes, among all of them */ from: number;
  to: number;
}
/** The music in rows of so many bars, with the clef and the signature in each one. A last bar is not left alone, if there is room for it. */
export function systems(of: Snippet, per: number): System[] {
  const l = of.bars,
    out: System[] = [];
  let fifths = of.fifths;
  let inside = of.meter;
  for (let i = 0, from = 0; i < l.length;) {
    const rest = l.slice(i, i + per + 1),
      next =
        l.length - i <= per + 1 && (rest.length <= per || rest.flat().length <= per * 4 + 1)
          ? l.length
          : i + per,
      bars = l.slice(i, next),
      to = from + bars.flat().filter((x) => x.n !== null).length;
    out.push({
      of: {
        ...of,
        bars,
        fifths,
        ...(i && { meter: undefined, upbeat: false, inside }),
        ...(next < l.length && { end: 'plain' }),
      },
      from,
      to,
    });
    for (const x of bars.flat()) {
      fifths = x.key ?? fifths;
      inside = x.meter ?? inside;
    }
    i = next;
    from = to;
  }
  return out;
}
/** The names of its notes, as they are written: an A♭ is not a G♯ */
export const lineNames = (l: Line): string[] =>
  bars(l.music)
    .flat()
    .flatMap((x) => (typeof x.n === 'string' ? [nameOf(parse(x.n))] : []));
/** How much silence is written after the last note */
export function silenceAfter(l: { d: number; rest?: boolean }[]): number {
  const last = l.findLastIndex((x) => !x.rest);
  return l.slice(last + 1).reduce((s, x) => s + x.d, 0);
}
/** And to be heard: `up`, semitones from what sounds to what is written */
export function soundLine(l: Line, up = 0): Heard {
  const all = bars(l.music),
    s = sung(all, l.bpm ?? 80),
    rest = silenceAfter(all.flat().map((x) => ({ d: x.d, rest: x.n === null })));
  return {
    ...s,
    ...(rest && { rest }),
    notes: s.notes.map(([q, d, m]) => [q, d, m - up]),
    ...(s.played && { played: s.played.map(([q, d, m, v, how]) => [q, d, m - up, v, how]) }),
  };
}
/** The same, with the metronome: a bar of it alone, and then under the tune. Without it, if the bars do not say where it goes. */
export function countedLine(l: Line, up = 0): Heard {
  const { meter, beat, bars } = rhythmLine(l),
    full = (meter[0] * 4) / meter[1],
    long = bars.map((b) => b.reduce((s, x) => s + x.d, 0)),
    // A first bar that is short is a pick-up: the ones that are missing are counted too
    lacks = long.length > 1 ? Math.max(0, full - long[0]) : 0,
    odd = (x: number, y: number) => Math.abs(x - y) > 1e-6;
  if (long.slice(lacks ? 1 : 0, -1).some((x) => odd(x, full)) || odd(lacks / beat, Math.round(lacks / beat)))
    return soundLine(l, up);
  const strong = lightsOf(meter, false, l.groups).beats;
  return { ...soundLine(l, up), ticks: beat, bar: full / beat, count: (full + lacks) / beat, strong };
}
/** Only when it is played */
export function rhythmLine(l: Line): Rhythm {
  const meter = l.meter ?? [4, 4],
    [n, of] = meter;
  return {
    meter,
    beat: of === 8 ? (n % 3 ? 0.5 : 1.5) : 4 / of,
    ...(uneven(n, of, l.groups) && { groups: l.groups }),
    bars: bars(l.music).map((b) =>
      b.map((x): Beat => ({
        d: x.d,
        ...(x.n === null && { rest: true }),
        ...(x.tie && { tie: true }),
        ...(x.trip && { trip: true }),
      })),
    ),
  };
}

/** The notes of a line, and which of them have a sharp or a flat */
export const namesOf = (l: Line) =>
  bars(l.music)
    .flat()
    .flatMap((x) => (typeof x.n === 'string' ? [parse(x.n)] : []));
/** Which note is struck where each one is written: two joined by a tie are the same one */
export function headsOf(l: Line): number[] {
  let i = -1,
    tied = false;
  return bars(l.music)
    .flat()
    .flatMap((x) => {
      if (x.n === null) return [];
      if (!tied) i++;
      tied = !!x.tie;
      return [i];
    });
}
/** What has to be mended in a line: each one is a note, and the same ones after it in its bar, which a sharp or a flat reaches too */
export function wrongIn(l: Line, each = false): number[][] {
  let i = 0;
  return bars(l.music).flatMap((b) => {
    const now = new Map<string, number[]>(),
      out: number[][] = [];
    for (const x of b) {
      if (typeof x.n !== 'string') continue;
      const k = i++;
      if (!parse(x.n).alter) continue;
      const same = each ? undefined : now.get(x.n);
      if (same) same.push(k);
      else out.push([k]);
      now.set(x.n, out[out.length - 1]);
    }
    return out;
  });
}
/** The same line, in which only these notes have their sharp or their flat */
export function mended(l: Line, done: number[], fifths = l.key): Line {
  let i = 0;
  return {
    ...l,
    key: fifths,
    music: l.music.replace(/([A-G])([#b]+)?(\d)/g, (all, a: string, sign: string | undefined, o: string) =>
      done.includes(i++) || sign === undefined ? all : a + o,
    ),
  };
}

/** Something to be touched: a note, with its fingers, or a part that is not a note */
export interface Goal {
  midi?: number;
  parts: string[];
  half: string[];
}
/** What has been touched, and what is left. One at a time, or all of them in any order. */
export class Search {
  /** places in `goals` */ got: number[] = [];
  /** wrong ones since the last right one */ slips = 0;
  held: Held = { press: [], half: [] };
  constructor(
    readonly goals: Goal[],
    readonly any: boolean,
    /** one key, one note */ readonly keys: boolean,
    readonly positions: Position[],
  ) {}
  get left() {
    return this.goals.flatMap((_, i) => (this.got.includes(i) ? [] : [i]));
  }
  get done() {
    return this.got.length >= this.goals.length;
  }
  get now(): Goal | undefined {
    return this.goals[this.left[0]];
  }
  /** Where a finger goes now */
  get lit(): string[] {
    if (this.done) return [];
    if (this.any) return this.left.flatMap((i) => this.goals[i].parts);
    const g = this.now!;
    return [
      ...g.parts.filter((x) => !this.held.press.includes(x)),
      ...g.half.filter((x) => !this.held.half.includes(x)),
    ];
  }
  /** -> whether it was one of them; null, if there is something left to press. `sound`: what that touch sounds; `more`: that one is only
   *  half covered, which takes another touch */
  tap(part: string): { ok: boolean | null; sound?: number; more?: boolean } {
    if (this.done) return { ok: null };
    const g = this.now!;
    if (this.keys || g.midi === undefined) {
      const sound = this.positions.find((p) => p.press.length === 1 && p.press[0] === part)?.notes[0],
        i = (this.any ? this.left : this.left.slice(0, 1)).find((k) => this.goals[k].parts.includes(part));
      if (i === undefined) {
        // Again the one before is not a mistake
        if (this.any && this.got.some((k) => this.goals[k].parts.includes(part))) return { ok: null, sound };
        this.slips++;
        return { ok: false, sound };
      }
      this.got.push(i);
      this.slips = 0;
      return { ok: true, sound };
    }
    // A finger that is not of this note is not put, and one in its place stays there: nobody can get lost on the way
    if (!g.parts.includes(part) && !g.half.includes(part)) {
      this.slips++;
      return { ok: false };
    }
    const { press, half } = this.held,
      away = (l: string[]) => l.filter((x) => x !== part);
    this.held =
      g.half.includes(part) && (press.includes(part) || half.includes(part))
        ? { press: away(press), half: [...away(half), part] }
        : { press: [...away(press), part], half: away(half) };
    const out = sounds(this.positions, this.held).map((x) => x.midi);
    if (out.includes(g.midi)) {
      this.got.push(this.left[0]);
      this.slips = 0;
      return { ok: true, sound: g.midi };
    }
    return { ok: null, more: g.half.includes(part) && this.held.press.includes(part) };
  }
}
/** Air that holds, in ms. What is lost by a moment of silence is little; by a long one, all. */
export class Breath {
  had = 0;
  times = 0;
  private quiet = 0;
  constructor(
    readonly need: number,
    readonly of: number,
  ) {}
  get done() {
    return this.times >= this.of;
  }
  /** how far the boat is, 0 to 1 */ get far() {
    return Math.min(1, this.had / this.need);
  }
  /** -> whether it got there now */
  hear(blows: boolean, dt: number): boolean {
    if (this.done) return false;
    if (!blows) {
      if ((this.quiet += dt) > 220) this.had = 0;
      return false;
    }
    this.quiet = 0;
    this.had += dt;
    if (this.had < this.need) return false;
    this.had = 0;
    this.times++;
    return true;
  }
}

/* ── A held note that is seen: how loud it goes, or how well in tune ── */
/** What is asked of a note, from 0 to 1 at each moment of it (0 to 1) */
export const wanted = (s: Shape, x: number) =>
  s === 'even'
    ? 0.5
    : s === 'grow'
      ? 0.15 + 0.7 * x
      : s === 'fade'
        ? 0.85 - 0.7 * x
        : 0.85 - 1.4 * Math.abs(x - 0.5);
const mid = (v: number[]) => [...v].sort((a, b) => a - b)[v.length >> 1] ?? 0;
/** The note as it goes. Decibels if it has a shape; if not, cents above or below. The microphone of a telephone is not a measure: what counts is
 *  how it goes against its own beginning, and it is told, never forbidden. */
export class HeldNote {
  /** moment (0 to 1) and value of each instant */ points: [at: number, value: number][] = [];
  private last: number[] = [];
  constructor(readonly shape: Shape | null) {}
  add(at: number, value: number) {
    if (at < (this.points[this.points.length - 1]?.[0] ?? 0)) this.points = this.last = [];
    // An instant alone jumps: with the ones before
    this.last = [...this.last.slice(-4), value];
    this.points.push([Math.min(1, at), this.last.reduce((a, b) => a + b, 0) / this.last.length]);
  }
  private part(a: number, b: number) {
    return mid(this.points.filter(([x]) => x >= a && x <= b).map((p) => p[1]));
  }
  /** each one to be drawn, 0 to 1 */ get drawn(): [number, number][] {
    if (!this.shape) return this.points.map(([x, c]) => [x, Math.max(0, Math.min(1, 0.5 + c / 100))]);
    const s = this.shape,
      from = this.part(0.02, 0.12) || this.points[0]?.[1] || 0,
      base = wanted(s, 0);
    return this.points.map(([x, d]) => [x, Math.max(0.02, Math.min(0.98, base + (d - from) / 16))]);
  }
  /** What there is to say of it once it is over. The beginning and the end of a note are never steady: they do not count. */
  get told(): 'well' | 'low' | 'high' | 'waves' | 'falls' | 'rises' | 'flat' {
    const s = this.shape,
      a = this.part(0.06, 0.25),
      b = this.part(0.4, 0.6),
      c = this.part(0.75, 0.95);
    if (!s) {
      const m = this.part(0.1, 0.95);
      return Math.abs(m) <= 12 ? 'well' : m < 0 ? 'low' : 'high';
    }
    if (s === 'even') {
      if (c - a < -5) return 'falls';
      if (c - a > 5) return 'rises';
      const v = this.points.filter(([x]) => x > 0.1 && x < 0.92).map((p) => p[1]),
        off = v.map((x) => Math.abs(x - mid(v))).sort((x, y) => x - y);
      return (off[Math.floor(off.length * 0.85)] ?? 0) > 3.5 ? 'waves' : 'well';
    }
    const up = s === 'fade' ? a - c : s === 'grow' ? c - a : Math.min(b - a, b - c);
    return up >= 4 ? 'well' : 'flat';
  }
}

/* ── A page and what sounds, and bars without their lines ── */
/** The bars that are not as they sound, or that are badly written, from 0 */
export function differing(l: Line & { heard?: string; bars?: number[] }): number[] {
  if (l.heard === undefined) return (l.bars ?? []).map((b) => b - 1);
  const [a, b] = [l.music, l.heard].map((x) => x.split('|').map((y) => y.trim().replace(/\s+/g, ' ')));
  return a.flatMap((x, i) => (x === b[i] ? [] : [i]));
}
/** The same figures, in bars that begin at these */
export function barsOf<X>(all: X[], cuts: number[]): X[][] {
  return [0, ...cuts].map((from, i) => all.slice(from, cuts[i]));
}
/** 3.5 -> “3½” */
export function fraction(x: number): string {
  const whole = Math.floor(x + 1e-6),
    rest = ['', '¼', '½', '¾'][Math.round((x - whole) * 4) % 4];
  return whole || !rest ? whole + rest : rest;
}
/** Where the beats of a rhythm are, in quarters, also when it begins before the first one */
export function beatsOf(r: Rhythm): number[] {
  const long = r.bars.map((b) => b.reduce((a, x) => a + x.d, 0)),
    short = Math.max(0, (r.meter[0] * 4) / r.meter[1] - long[0]) % r.beat,
    end = long.reduce((a, x) => a + x, 0),
    out: number[] = [];
  for (let q = short > 1e-6 ? r.beat - short : 0; q < end - 1e-6; q += r.beat) out.push(q);
  return out;
}
