import { bars, sung, type Heard } from './exam';
import { sounds, type Held } from './fingers';
import type { Beat, Rhythm } from './rhythm';
import { nameOf, parse, type Snippet } from './snippet';
import type { Line, Page, Position } from './teachers';

/** What is done in the pages of a lesson, without its drawing (ui/doing). Pure. See docs/design/lessons.md. */
export const DOING = [
  'show',
  'finger',
  'find',
  'tune',
  'blow',
  'clap',
  'ask',
  'order',
  'check',
  'staff',
  'place',
  'drill',
  'tell',
  'mend',
  'score',
] as const;
export type Doing = (typeof DOING)[number];
export const doingOf = (p: Page): Doing | undefined => DOING.find((k) => p[k] !== undefined);

/** A line of music, ready to be drawn */
export const drawnLine = (l: Line): Snippet => ({
  bars: bars(l.music),
  fifths: l.key,
  meter: l.meter,
  clef: l.clef,
  end: 'plain',
});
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
  for (let i = 0, from = 0; i < l.length;) {
    const rest = l.slice(i, i + per + 1),
      next =
        l.length - i <= per + 1 && (rest.length <= per || rest.flat().length <= per * 4 + 1)
          ? l.length
          : i + per,
      bars = l.slice(i, next),
      to = from + bars.flat().filter((x) => x.n !== null).length;
    out.push({
      of: { ...of, bars, ...(i && { meter: undefined }), ...(next < l.length && { end: 'plain' }) },
      from,
      to,
    });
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
/** And to be heard: `up`, semitones from what sounds to what is written */
export function soundLine(l: Line, up = 0): Heard {
  const s = sung(bars(l.music), l.bpm ?? 80);
  return { ...s, notes: s.notes.map(([q, d, m]) => [q, d, m - up]) };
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
  return { ...soundLine(l, up), ticks: beat, bar: full / beat, count: (full + lacks) / beat };
}
/** Only when it is played */
export function rhythmLine(l: Line): Rhythm {
  const meter = l.meter ?? [4, 4],
    [n, of] = meter;
  return {
    meter,
    beat: of === 8 ? (n % 3 ? 0.5 : 1.5) : 4 / of,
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
