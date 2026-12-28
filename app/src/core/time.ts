import type { Bar } from './types';

/** Piecewise linear look-up: x must be sorted */
export function interp(x: number, X: ArrayLike<number>, Y: ArrayLike<number>): number {
  let a = 0,
    b = X.length - 1;
  if (b < 0) return 0;
  if (b === 0) return Y[0];
  if (x <= X[0]) b = 1;
  else if (x >= X[b]) a = b - 1;
  else
    while (b - a > 1) {
      const m = (a + b) >> 1;
      if (X[m] <= x) a = m;
      else b = m;
    }
  return Y[a] + ((x - X[a]) / (X[b] - X[a])) * (Y[b] - Y[a]);
}

/** Quarter notes <-> seconds of the recording. The only source of truth for cursor, metronome and loops. */
export class TimeMap {
  constructor(
    readonly q: number[],
    readonly t: number[],
  ) {
    if (q.length < 2 || q.length !== t.length) throw new Error('The time map is incomplete');
    for (let i = 1; i < q.length; i++)
      if (!(q[i] > q[i - 1]) || !(t[i] > t[i - 1])) throw new Error('The time map does not move forwards');
  }
  sec(q: number) {
    return interp(q, this.q, this.t);
  }
  pos(s: number) {
    return interp(s, this.t, this.q);
  }
  /** Map for a recording at a steady tempo */
  static steady(bpm: number, firstBeat: number, end: number) {
    return new TimeMap([0, end], [firstBeat, firstBeat + (end * 60) / bpm]);
  }
  /** Map from taps: some positions with the second at which they were heard. Extends the last tempos at both ends. */
  static taps(points: [number, number][], end: number) {
    const p = points.filter(([q, t], i) => i === 0 || (q > points[i - 1][0] && t > points[i - 1][1]));
    if (p.length < 2) throw new Error('At least two taps are needed');
    const q = p.map((x) => x[0]),
      t = p.map((x) => x[1]);
    if (q[0] > 0) {
      t.unshift(interp(0, q, t));
      q.unshift(0);
    }
    if (q[q.length - 1] < end) {
      t.push(interp(end, q, t));
      q.push(end);
    }
    return new TimeMap(q, t);
  }
}

/** Where the metronome ticks in a bar. A short first bar is a pick-up: its beats are counted from its end. */
export function beatsOf(q: number, end: number, beat: number, first = false): number[] {
  const out: number[] = [],
    n = (end - q) / beat,
    shift = first ? (n - Math.floor(n + 1e-6)) * beat : 0;
  for (let x = q + shift; x < end - 1e-6; x += beat) out.push(+x.toFixed(6));
  return out;
}

/** What the metronome can tick in a bar of so many quarters: the quavers, the beat, half a bar… In 6/8, six, three, two or one. */
export const clickable = (bar: number) =>
  [0.5, 1, 1.5, 2, 3, 4].filter((x) => Math.abs(bar / x - Math.round(bar / x)) < 1e-6 && bar / x <= 12);
/** The ticks of a bar that is felt in `beat` and clicked in `tick`: the ones in between are soft */
export function clicksOf(
  b: Pick<Bar, 'i' | 'q' | 'end' | 'beats'>,
  full: number,
  beat: number,
  tick: number,
): { q: number; soft: boolean }[] {
  const n = (b.end - b.q) / tick,
    split = Math.abs(beat / tick - Math.round(beat / tick)) < 1e-6,
    fits = b.end - b.q < full - 1e-6 || Math.abs(n - Math.round(n)) < 1e-6;
  return (fits ? beatsOf(b.q, b.end, tick, b.i === 0) : b.beats).map((q) => ({
    q,
    soft: fits && split && !b.beats.some((x) => Math.abs(x - q) < 1e-6),
  }));
}

export function barAt(bars: Bar[], q: number): Bar {
  let a = 0,
    b = bars.length - 1;
  while (a < b) {
    const m = (a + b + 1) >> 1;
    if (bars[m].q <= q + 1e-6) a = m;
    else b = m - 1;
  }
  return bars[a];
}

export interface CountBeat {
  at: number;
  n: number;
  of: number;
}
/** Count-in before `bar`: seconds from its start, at the speed of that bar. Pick-ups are counted as part of a full bar. */
export function countIn(
  map: TimeMap,
  bars: Bar[],
  from: Bar,
  measures: number,
  rate: number,
  fullBar: number,
  beat: number,
): { beats: CountBeat[]; length: number } {
  if (!measures) return { beats: [], length: 0 };
  const per = Math.max(1, Math.round(fullBar / beat)),
    next = bars[from.i + 1] ?? from;
  const ref = from.end - from.q >= fullBar - 1e-6 ? from : next;
  const dur = (((map.sec(ref.end) - map.sec(ref.q)) / Math.max(1e-6, ref.end - ref.q)) * beat) / rate;
  const missing = Math.max(0, Math.round((fullBar - (from.end - from.q)) / beat)) % per;
  const total = measures * per + (from.i === 0 ? missing : 0);
  return {
    beats: Array.from({ length: total }, (_, k) => ({ at: k * dur, n: (k % per) + 1, of: per })),
    length: total * dur,
  };
}

export const clamp = (x: number, a: number, b: number) => Math.min(b, Math.max(a, x));
export const mmss = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

/** What is averaged of the clock of the audio (s). With a wireless speaker it advances in steps of almost a tenth: with less, what moves on the screen trembles. */
const CALM = 0.6;
/** Follows a clock that advances in steps (audio) with another that is smooth (screen), so that the cursor glides. */
export class SmoothClock {
  private off: number | null = null;
  private since = 0;
  private last = 0;
  /** when it began to be far from what was believed */ private far: number | null = null;
  jumps = 0;
  reset() {
    this.off = this.far = null;
  }
  read(audio: number, screen: number) {
    const o = audio - screen;
    if (this.off === null) {
      this.off = o;
      this.since = this.last = screen;
    }
    const by = Math.abs(o - this.off);
    if (by > 0.12) {
      // One long step is not a jump, if the next one comes back
      this.far ??= screen;
      if (by > 0.4 || screen - this.far > 0.25) {
        this.off = o;
        this.far = null;
        this.since = screen;
        this.jumps++;
      }
    } else {
      this.far = null;
      // At first, the mean of all that has been seen
      const over = Math.min(CALM, Math.max(0.05, screen - this.since));
      this.off += (o - this.off) * (1 - Math.exp(-Math.max(0, screen - this.last) / over));
    }
    this.last = screen;
    return screen + this.off;
  }
}
