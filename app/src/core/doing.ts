import { bars, type Heard } from './exam';
import { sounds, type Held } from './fingers';
import type { Beat, Rhythm } from './rhythm';
import { midiOf, nameOf, parse, type Snippet } from './snippet';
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
] as const;
export type Doing = (typeof DOING)[number];
export const doingOf = (p: Page): Doing | undefined => DOING.find((k) => p[k] !== undefined);

/** A line of music, ready to be drawn */
export const drawnLine = (l: Line): Snippet => ({
  bars: bars(l.music),
  fifths: l.key,
  meter: l.meter,
  end: 'plain',
});
/** The names of its notes, as they are written: an A♭ is not a G♯ */
export const lineNames = (l: Line): string[] =>
  bars(l.music)
    .flat()
    .flatMap((x) => (typeof x.n === 'string' ? [nameOf(parse(x.n))] : []));
/** And to be heard: `up`, semitones from what sounds to what is written */
export function soundLine(l: Line, up = 0): Heard {
  let q = 0;
  return {
    bpm: l.bpm ?? 80,
    notes: bars(l.music)
      .flat()
      .flatMap((x): [number, number, number][] => {
        const at = q;
        q += x.d;
        return typeof x.n === 'string' ? [[at, x.d, midiOf(parse(x.n)) - up]] : [];
      }),
  };
}
/** Only when it is played */
export function rhythmLine(l: Line): Rhythm {
  const meter = l.meter ?? [4, 4],
    [n, of] = meter;
  return {
    meter,
    beat: of === 8 ? (n % 3 ? 0.5 : 1.5) : 4 / of,
    bars: bars(l.music).map((b) => b.map((x): Beat => ({ d: x.d, ...(x.n === null && { rest: true }) }))),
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
