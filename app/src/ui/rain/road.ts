import { colours, PAPERS } from '../../fx/looks';
import type { Gem, Run } from '../../core/hero';

/** The road down which the notes come (screens/Hero.vue): in the theatre (hall.ts), or drawn on a flat canvas (flat.ts) if there is no graphics card or nobody wants it. */
export interface Look {
  lanes: number;
  /** of the work */ palette: [string, string, string];
  /** the name of a note, or nothing if its figure is drawn */ name?: (g: Gem) => string;
  /** the letters of the keyboard, under the lanes */ keys?: string[];
  calm: boolean;
}
export interface Spot {
  x: number;
  y: number;
  r: number;
}
export interface Road {
  readonly el: HTMLCanvasElement;
  /** Gets everything ready, before the music and once it has its size. -> false if this device cannot do with it */
  warm(run: Run, beats: number[]): Promise<boolean>;
  /** In pixels of the page; `top`: what is covered from above, by the score and the points */
  size(w: number, h: number, top: number): void;
  /** Which lane is under a finger */ lane(x: number): number;
  /** Where a lane is tapped, and half of what its ring is wide */ spot(lane: number): Spot;
  /** What is free under the rings, in pixels */ under(): { top: number; left: number; wide: number };
  /** the first beat of each bar, in seconds */ lines(bars: number[]): void;
  press(lane: number): void;
  release(lane: number): void;
  /** A note is hit */ burst(lane: number, gem: Gem, exact: boolean): void;
  /** One that was long has been held to its end: what it was charged with goes away along the road */
  whole(lane: number, gem: Gem): void;
  /** Something to celebrate, with the whole road */ cheer(): void;
  /** `now`, in seconds of the recording; `dt`, since the last picture */
  draw(run: Run, now: number, beats: number[], dt: number): void;
  /** It is over: towards the stage, with as much light as stars there are */ bow(stars: number): void;
  /** From the beginning again, for another run of the same work: what it took to get it ready is not done twice */ rewind(): void;
  end(): void;
}
/** Seconds that are seen ahead */
export const AHEAD = 2.2;
const TINTS = colours(
    'names',
    PAPERS.find((p) => p.night)!,
  ),
  INKS = colours('names', PAPERS[0]),
  STEP = [0, 0, 1, 1, 2, 3, 3, 4, 4, 5, 5, 6],
  step = (midi: number) => STEP[((midi % 12) + 12) % 12];
/** The colour of a note on the road, and the same one as ink on paper */
export const tint = (midi: number) => TINTS[step(midi)];
/** The one of what comes: a beat is no note, and is a pearl among the enamels */
export const toned = (g: Gem) => (g.beat ? '#f4ead6' : tint(g.midi));
export const ink = (midi: number) => INKS[step(midi)];
/** The figure of a length, in quarters, and whether it has a dot; three in the time of two are written as the longer one */
export function written(d: number): [base: number, dot: boolean] {
  for (const b of [4, 2, 1, 0.5, 0.25, 0.125]) {
    if (d >= b * 1.45) return [b, true];
    if (d >= b * 0.97) return [b, false];
    if (d >= b * 0.6 && Math.abs(d - b * 0.75) > 0.02 * b) return [b, false];
  }
  return [0.125, false];
}
