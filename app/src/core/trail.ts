import type { Written } from '../audio/follow';
import type { TimeMap } from './time';
import type { Bar, PieceInfo } from './types';

/** Where the player was from a moment on, when the score follows them */
export interface Step {
  /** seconds */ t: number;
  /** when that note began */ on: number;
  /** the note that sounds, or the last that did */ i: number;
  /** they have said that they start with this note, and it has not been heard yet */ wait?: number;
  /** seconds of playing for each second of the recording */ pace: number;
  quiet: boolean;
}
export interface Lead extends Written {
  q: number;
}
/** The notes of the player, as `audio/follow.ts` wants them */
export function lead(solo: PieceInfo['solo'], map: TimeMap, bars: Bar[]): Lead[] {
  const l = solo
    .filter((n) => n[1] > 0)
    .map(([q, d, midi]) => ({ q, t0: map.sec(q), t1: map.sec(q + d), midi, bar: false }))
    .sort((a, b) => a.q - b.q);
  let k = 0;
  for (const b of bars) {
    while (k < l.length && l[k].q < b.q - 1e-3) k++;
    if (k < l.length && l[k].q < b.end - 1e-3) l[k].bar = true;
  }
  return l;
}
/** The notes from which the player went back to an earlier place: once may be a slip of the ear, and twice from the same bar, a bar that resists */
export function returns(steps: Pick<Step, 'i' | 'wait'>[]): number[] {
  const out: number[] = [];
  let top = -1;
  for (const s of steps) {
    const i = s.wait ?? s.i;
    if (top > 0 && i < top - 1) out.push(top);
    top = i;
  }
  return out;
}
/**
 * The moment of the score, in seconds of the recording. From each note it goes on at the pace of the player, slower and slower,
 * and never gets to the next one: that is for the player to do. It only goes into a rest when nothing sounds.
 */
export function along(steps: Step[], t: number, notes: Lead[]): number {
  let a = 0,
    z = steps.length - 1;
  while (a < z) {
    const m = (a + z + 1) >> 1;
    if (steps[m].t <= t) a = m;
    else z = m - 1;
  }
  const s = steps[a];
  if (s.wait !== undefined || s.i < 0) return notes[s.wait ?? 0].t0;
  const n = notes[s.i],
    end = notes[s.i + 1]?.t0 ?? n.t1,
    f = Math.max(0, (t - s.on) / s.pace / Math.max(0.03, end - n.t0)),
    x = n.t0 + (f < 0.6 ? f : 0.6 + 0.3 * (1 - Math.exp((0.6 - f) / 0.3))) * (end - n.t0);
  return s.quiet ? x : Math.min(x, n.t0 + (n.t1 - n.t0) * 0.95);
}
